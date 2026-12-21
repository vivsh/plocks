"""Default-world, contact-material, per-tile group and compatibility contracts."""

from dataclasses import fields
from pathlib import Path
from runpy import run_path
from typing import cast
from unittest.mock import patch

import pytest

from plocks import (
    BodyType,
    Box,
    Collision,
    Contact,
    Event,
    Image,
    PhysicsError,
    Sprite,
    Stage,
    TileMap,
)
from plocks._physics import _attach
from plocks._runtime import advance, close
from plocks.contacts import _resolve_contact
from plocks.physics import Physics, _native

IMAGE = Image.rectangle(12, 12)
TILE = Image.rectangle(32, 32)


def tick(stage: Stage, count: int) -> None:
    stage._state = "running"
    for _ in range(count):
        advance(stage, (stage._last_wall or 0) + 1 / stage.tick_rate)


def test_lazy_world_registration_and_failed_admission() -> None:
    stage = Stage()
    card = Sprite(IMAGE)
    floor = TileMap(["#"], {"#": TILE}, tile_size=(32, 32), solid={"#"}, x=-16)
    stage.add(card)
    stage.add(floor)
    assert stage._physics is None and card.body_type is BodyType.NONE
    hero = Sprite(IMAGE, y=50, body_type=BodyType.DYNAMIC)

    def fail(world: Physics, actor: Sprite) -> None:
        _attach(world, actor)
        raise OSError("attachment failed")

    try:
        with patch("plocks._physics._attach", side_effect=fail), pytest.raises(OSError):
            stage.add(hero)
        assert stage._physics is None and hero not in stage.objects
        stage.add(hero)
        tick(stage, 60)
        assert hero.body.grounded and card.position == (0, 0)
        assert len(stage.physics._bodies) == len(stage.physics._terrain) == 1
        assert next(iter(_native(hero.body).shapes)).friction == 0
    finally:
        close(stage)


def test_legacy_worlds_and_role_defaults_are_preserved() -> None:
    with pytest.warns(DeprecationWarning, match="physics"):
        legacy = Stage(physics=True)
    card = Sprite(IMAGE)
    legacy.add(card)
    assert card.body_type.name == "DYNAMIC"
    assert next(iter(_native(card.body).shapes)).friction == pytest.approx(0.7)
    legacy.remove(card)
    close(legacy)
    modern = Stage()
    modern.add(card)
    assert card.body_type is BodyType.NONE and modern._physics is None
    close(modern)
    with pytest.warns(DeprecationWarning, match="physics"):
        disabled = Stage(physics=False)
    disabled.add(Sprite(IMAGE, body_type=BodyType.DYNAMIC))
    with pytest.raises(PhysicsError):
        _ = disabled.physics
    close(disabled)


def test_contact_definitions_snapshot_validation_and_priority() -> None:
    assert {field.name for field in fields(Contact)} == {"friction", "bounce", "drag"}
    with pytest.raises(ValueError):
        Contact()
    with pytest.raises(ValueError):
        Contact(friction=-1)
    with pytest.raises(ValueError):
        Contact(bounce=2)
    with pytest.raises(ValueError):
        Contact(drag=(0, float("inf")))
    with pytest.raises(ValueError):
        Sprite(IMAGE, body_group="*")
    rules = {"ground": Contact(friction=0.4, bounce=0.8)}
    hero = Sprite(IMAGE, body_group="player", contact_with=rules)
    rules.clear()
    assert hero.contact_with["ground"].bounce == 0.8
    local = {"player": Contact(friction=0.2, bounce=0.3)}
    shared = {("*", "ground"): Contact(drag=(100, 0))}
    assert _resolve_contact(shared, "player", "ground", hero.contact_with, local) == (
        0.2,
        0.8,
        (100, 0),
    )
    shared[("ground", "player")] = Contact(friction=0, drag=(0, 0))
    assert _resolve_contact(shared, "ground", "player", local, hero.contact_with) == (
        0,
        0.8,
        (0, 0),
    )


def test_rule_changes_on_an_existing_solver_contact() -> None:
    import pymunk

    stage = Stage()
    ball = Sprite(IMAGE, y=6, body_type=BodyType.DYNAMIC, body_group="ball")
    floor = Sprite(Image.rectangle(200, 12), y=-6, body_type=BodyType.STATIC, body_group="floor")
    stage.add(floor)
    stage.add(ball)

    def coefficients() -> tuple[float, float]:
        seen: list[tuple[float, float]] = []

        def collect(arbiter: pymunk.Arbiter) -> None:
            seen.append((arbiter.friction, arbiter.restitution))

        _native(ball.body).each_arbiter(collect)
        assert seen
        return seen[0]

    try:
        stage.physics.contact("floor", "*", friction=0.8)
        tick(stage, 4)
        assert coefficients() == pytest.approx((0.8, 0))
        stage.physics.contact("ball", "floor", friction=0.2, bounce=0.2)
        tick(stage, 2)
        assert coefficients() == pytest.approx((0.2, 0.2))
        stage.physics.clear_contact("floor", "ball")
        tick(stage, 2)
        assert coefficients() == pytest.approx((0.8, 0))
        stage.physics.clear_contact("*", "floor")
        tick(stage, 2)
        assert coefficients() == pytest.approx((0, 0))
    finally:
        close(stage)


def test_one_sided_trampoline_rule_bounces_without_base_elasticity() -> None:
    stage = Stage()
    floor = Sprite(
        Image.rectangle(100, 12),
        y=-6,
        body_type=BodyType.STATIC,
        contact_with={"*": Contact(bounce=0.9)},
    )
    hero = Sprite(IMAGE, y=50, body_type=BodyType.DYNAMIC)
    stage.add(floor)
    stage.add(hero)
    try:
        speeds = []
        for _ in range(40):
            tick(stage, 1)
            speeds.append(hero.body.velocity[1])
        assert max(speeds) > 100
    finally:
        close(stage)


def test_tile_rule_validation_join_and_edit() -> None:
    rules = {"m": {"*": Contact(drag=(100, 0))}}
    world = TileMap(
        ["m."],
        {"m": TILE},
        solid={"m"},
        tile_size=(32, 32),
        body_groups={"m": "mud"},
        contact_with=rules,
    )
    rules["m"].clear()
    assert world.contact_with["m"]["*"].drag == (100, 0)
    grown = world.extend([".m"])
    assert grown.body_groups == world.body_groups and grown.contact_with == world.contact_with
    incompatible = TileMap(
        ["m."], {"m": TILE}, solid={"m"}, tile_size=(32, 32), body_groups={"m": "ice"}
    )
    with pytest.raises(ValueError, match="contact"):
        world.join(incompatible, direction="down")
    with pytest.raises(KeyError):
        TileMap(["m"], {"m": TILE}, tile_size=(32, 32), body_groups={"m": "mud"})
    stage = Stage()
    stage.add(world)
    try:
        first = stage.physics.raycast((16, 20), (16, -50))
        assert first is not None and first.body_group == "mud"
        world.set_cell(row=0, column=0, tile=None)
        assert stage.physics.raycast((16, 20), (16, -50)) is None
        world.reset_tiles()
        assert stage.physics.raycast((16, 20), (16, -50)) is not None
        assert first.body_group == "mud"
    finally:
        close(stage)


def test_tile_filters_and_group_specific_episodes() -> None:
    stage = Stage()
    world = TileMap(
        ["gm"],
        {"g": TILE, "m": TILE},
        tile_size=(32, 32),
        solid={"g", "m"},
        body_groups={"g": "grass", "m": "mud"},
    )
    stage.add(world)
    actor = Sprite(IMAGE, x=16, y=6, body_type=BodyType.DYNAMIC)
    probe = Sprite(IMAGE, x=16, y=60, body_type=BodyType.DYNAMIC, collides_with={"mud"})
    stage.add(actor)
    stage.add(probe)
    generic: list[str | None] = []
    grouped: list[str | None] = []

    @actor.on_collision
    def any_floor(event: Event[Sprite, Collision]) -> None:
        generic.append(event.data.body_group)

    @actor.on_collision(groups={"grass", "mud"})
    def surface(event: Event[Sprite, Collision]) -> None:
        grouped.append(event.data.body_group)

    try:
        assert probe.body.shape_cast(distance=100, direction=180) is None
        probe.x = 48
        hit = probe.body.shape_cast(distance=100, direction=180)
        assert hit is not None and hit.body_group == "mud"
        assert probe.body.ground_ahead(distance=0, max_drop=100)
        assert not probe.body.can_fit_shape(Box(12, 130))
        probe.remove()
        tick(stage, 5)
        actor.x = 48
        tick(stage, 5)
        assert generic == ["grass"] and grouped == ["grass", "mud"]
    finally:
        close(stage)


@pytest.mark.parametrize("width", [16, 23])
def test_contact_drag_applies_once_even_on_tile_seams(width: int) -> None:
    stage = Stage()
    floor = TileMap(
        ["mmmm"],
        {"m": TILE},
        tile_size=(32, 32),
        solid={"m"},
        contact_with={"m": {"*": Contact(drag=(300, 0))}},
    )
    stage.add(floor)
    hero = Sprite(IMAGE, x=64, y=6, body_type=BodyType.DYNAMIC, shape=Box(width, 12))
    stage.add(hero)
    hero.body.rotation_locked = True
    try:
        tick(stage, 4)
        hero.body.velocity = (100, 0)
        tick(stage, 6)
        assert hero.body.velocity[0] == pytest.approx(70)
        hero.y = 150
        tick(stage, 6)
        assert hero.body.velocity[0] == pytest.approx(70)
    finally:
        close(stage)


def test_surface_lesson_runs_with_ordinary_stage() -> None:
    game = run_path(str(Path(__file__).parents[1] / "docs/activities/surfaces.py"))
    stage = cast(Stage, game["stage"])
    ball = cast(Sprite, game["ball"])
    try:
        tick(stage, 15)
        assert ball.body.grounded
        assert ball.body_group == "ball"
    finally:
        close(stage)


def test_native_contact_failure_is_observed_and_scratch_released() -> None:
    stage = Stage()
    floor = Sprite(
        Image.rectangle(100, 12),
        y=-6,
        body_type=BodyType.STATIC,
        contact_with={"*": Contact(friction=0)},
    )
    hero = Sprite(IMAGE, y=6, body_type=BodyType.DYNAMIC)
    stage.add(floor)
    stage.add(hero)
    from plocks._combat import _contact_handlers
    from plocks._physics import _space

    error = ArithmeticError("contact rule failed")
    try:
        with (
            patch("plocks._combat._resolve_contact", side_effect=error),
            pytest.raises(ArithmeticError) as failure,
        ):
            tick(stage, 4)
        assert failure.value is error
        assert all(
            "plocks_step_failures" not in handler.data
            for handler in _contact_handlers(_space(stage.physics))
        )
    finally:
        close(stage)


def test_group_and_generic_collision_delivery_keeps_substep_order() -> None:
    from plocks._collisions import _dispatch

    stage = Stage()
    hero = Sprite(IMAGE, body_type=BodyType.DYNAMIC)
    world = TileMap(
        ["gm"],
        {"g": TILE, "m": TILE},
        tile_size=(32, 32),
        solid={"g", "m"},
        body_groups={"g": "grass", "m": "mud"},
    )
    stage.add(hero)
    stage.add(world)
    events: list[str] = []

    @hero.on_collision(groups="mud")
    def mud(event: Event[Sprite, Collision]) -> None:
        events.append("mud")

    @hero.on_collision
    def any_contact(event: Event[Sprite, Collision]) -> None:
        events.append("generic")

    stage._state = "running"
    try:
        _dispatch(
            stage,
            (
                (hero, Collision(world, (0, 0), (0, 1), (0, 0), "grass"), None, 0),
                (hero, Collision(world, (32, 0), (0, 1), (0, 1), "mud"), "mud", 1),
            ),
        )
        assert events == ["generic", "mud"]
    finally:
        close(stage)


def test_puppet_clone_preserves_immutable_contact_configuration() -> None:
    from plocks import Puppet

    stage = Stage()
    preset = Puppet.stick_figure()
    person = Puppet(
        preset.skeleton,
        parts=preset.parts,
        body_type=BodyType.KINEMATIC,
        body_group="person",
        contact_with={"*": Contact(friction=0)},
    )
    stage.add(person)
    try:
        clone = person.clone()
        assert clone.contact_with == person.contact_with
        assert clone.body_group == "person"
        assert clone.body is not person.body
        assert clone.body_type is BodyType.KINEMATIC
        assert {"_requested_body_type", "_contact_with", "_body_group"} <= set(Puppet.__slots__)
    finally:
        close(stage)


def test_projectile_sweep_uses_actual_tile_group() -> None:
    stage = Stage()
    floor = TileMap(
        ["gm"],
        {"g": TILE, "m": TILE},
        tile_size=(32, 32),
        solid={"g", "m"},
        body_groups={"g": "grass", "m": "mud"},
    )
    stage.add(floor)
    bullet = Sprite(Image.circle(2), x=-20, y=-16, projectile=True, collides_with={"mud"})
    stage.add(bullet)
    hits: list[Collision] = []

    @bullet.on_collision(groups="mud")
    def impact(event: Event[Sprite, Collision]) -> None:
        hits.append(event.data)

    try:
        bullet.body.velocity = (3000, 0)
        tick(stage, 5)
        assert len(hits) == 1 and hits[0].body_group == "mud" and hits[0].cell == (0, 1)
        assert bullet.x == pytest.approx(30, abs=0.2)
    finally:
        close(stage)


def test_contact_drag_during_held_motion_and_sensor_passage() -> None:
    stage = Stage()
    floor = TileMap(
        ["mmmmmm"],
        {"m": TILE},
        tile_size=(32, 32),
        solid={"m"},
        contact_with={"m": {"*": Contact(drag=(600, 0))}},
    )
    stage.add(floor)
    hero = Sprite(IMAGE, x=40, y=6, body_type=BodyType.DYNAMIC)
    stage.add(hero)
    hero.body.rotation_locked = True
    try:
        tick(stage, 3)
        for _ in range(15):
            hero.body.walk(speed=100)
            tick(stage, 1)
        assert hero.body.velocity[0] == pytest.approx(90)
        assert 40 < hero.x < 65
        hero.body.sensor = True
        hero.position = (40, 6)
        hero.body.velocity = (100, 0)
        tick(stage, 6)
        assert hero.body.velocity[0] == pytest.approx(100)
    finally:
        close(stage)


def test_one_way_underside_does_not_apply_contact_drag() -> None:
    stage = Stage()
    stage.physics.gravity = (0, 0)
    world = TileMap(
        ["pppp"],
        {"p": TILE},
        tile_size=(32, 32),
        one_way={"p"},
        contact_with={"p": {"*": Contact(drag=(600, 0))}},
    )
    hero = Sprite(IMAGE, x=32, y=-20, body_type=BodyType.DYNAMIC)
    stage.add(world)
    stage.add(hero)
    try:
        hero.body.velocity = (80, 200)
        tick(stage, 10)
        assert hero.y > 0 and hero.body.velocity[0] == pytest.approx(80)
    finally:
        close(stage)
