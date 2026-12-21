"""Reusable tile settings and live terrain replacement."""

from typing import cast

import pymunk
import pytest

from plocks import BodyType, Contact, Image, PhysicsError, Sprite, Stage, TileMap
from plocks._runtime import advance, close
from plocks.physics import _native
from plocks.tiling import _TileCollision

TILE = Image.rectangle(32, 32)
ACTOR = Image.rectangle(12, 12)


def ticks(stage: Stage, count: int) -> None:
    stage._state = "running"
    for _ in range(count):
        advance(stage, (stage._last_wall or 0.0) + 1 / stage.tick_rate)


def test_definition_updates_preserve_cells_and_snapshot_rules() -> None:
    world = TileMap(["aa.b", "baaa"], {"a": TILE, "b": TILE}, tile_size=(32, 32))
    cells = world.cells
    rules = {"player": Contact(friction=0.2)}
    allowed = ["player", "enemy"]
    world.update_tile(
        "a", collision="solid", body_group="ice", contact_with=rules, collides_with=allowed
    )
    rules.clear()
    allowed.clear()
    assert world.cells == cells and world.solid == {"a"}
    assert world.body_groups == {"a": "ice"}
    assert world.contact_with == {"a": {"player": Contact(friction=0.2)}}
    assert world.collides_with == {"a": {"player", "enemy"}}
    world.update_tile("a", collision="one_way")
    assert world.cells == cells and not world.solid and world.one_way == {"a"}
    assert world.body_groups == {"a": "ice"}
    world.update_tile("a", collides_with=(), contact_with=None, body_group=None)
    assert not world.body_groups and not world.contact_with
    assert world.collides_with == {"a": frozenset()}
    world.update_tile("a", collision="passable")
    assert not world.solid and not world.one_way and not world.collides_with
    world.set_cell(row=0, column=0, tile="b")
    assert world.get_tile(row=0, column=0) == "b"
    assert not hasattr(world, "set_tile")


def test_reject_invalid_definition_changes_without_mutation() -> None:
    world = TileMap(["ab"], {"a": TILE, "b": TILE}, tile_size=(32, 32), solid={"a"})
    original = (
        world.solid,
        world.one_way,
        world.body_groups,
        world.contact_with,
        world.collides_with,
    )
    with pytest.raises(KeyError):
        world.update_tile("missing", collision="solid")
    with pytest.raises(ValueError, match="collision"):
        world.update_tile("a", collision=cast(_TileCollision, "ice"))
    with pytest.raises(ValueError, match="require"):
        world.update_tile("b", body_group="mud")
    with pytest.raises(ValueError, match="require"):
        world.update_tile("a", collision="passable", contact_with={"*": Contact(bounce=1)})
    with pytest.raises(ValueError, match="reserved"):
        world.update_tile("a", body_group="*")
    assert original == (
        world.solid,
        world.one_way,
        world.body_groups,
        world.contact_with,
        world.collides_with,
    )
    backdrop = TileMap(["a"], {"a": TILE}, tile_size=(32, 32), parallax=(0.5, 1))
    with pytest.raises(ValueError, match="parallax"):
        backdrop.update_tile("a", collision="one_way")
    assert not backdrop.one_way
    with pytest.raises(KeyError, match="Collision filters"):
        TileMap(["a"], {"a": TILE}, tile_size=(32, 32), collides_with={"a": "player"})


def test_live_collision_material_filter_and_one_way() -> None:
    world = TileMap(["##"], {"#": TILE}, tile_size=(32, 32), solid={"#"}, x=-32)
    stage = Stage()
    hero = Sprite(ACTOR, y=6, body_type=BodyType.DYNAMIC, body_group="player")
    stage.add(world, hero)
    try:
        ticks(stage, 8)
        assert hero.body.grounded
        native_floor = stage.physics._terrain[0].native
        world.update_tile(
            "#",
            body_group="floor",
            contact_with={"player": Contact(friction=0.42)},
            collides_with={"player"},
        )
        assert stage.physics._terrain[0].native is native_floor
        ticks(stage, 8)
        seen: list[float] = []

        def measure(arbiter: pymunk.Arbiter) -> None:
            seen.append(arbiter.friction)

        _native(hero.body).each_arbiter(measure)
        assert hero.body.grounded and seen and all(value == pytest.approx(0.42) for value in seen)
        world.update_tile("#", collides_with={"enemy"})
        assert stage.physics._terrain[0].native is native_floor
        ticks(stage, 20)
        assert not hero.body.grounded and hero.y < 0
        world.update_tile("#", collision="passable")
        assert stage.physics._terrain[0].native is not native_floor
        assert not world.solid and not world.body_groups and not world.contact_with
        assert not world.collides_with
        world.update_tile("#", collision="one_way", collides_with="player")
        hero.position = (0, -35)
        hero.body.velocity = (0, 300)
        stage.physics.gravity = (0, -400)
        ticks(stage, 100)
        assert hero.body.grounded and hero.y == pytest.approx(6, abs=0.5)
        world.update_tile("#", collides_with=None)
        assert not world.collides_with and world.one_way == {"#"}
    finally:
        close(stage)


def test_live_terrain_limit_preserves_old_definition_and_native() -> None:
    world = TileMap(
        ["s" + "p" * 4096],
        {"s": TILE, "p": TILE},
        tile_size=(32, 32),
        solid={"s"},
    )
    stage = Stage()
    stage.add(world)
    stage.add(Sprite(ACTOR, body_type=BodyType.DYNAMIC, y=40))
    try:
        native = stage.physics._terrain[0].native
        assert native is not None and len(native.shapes) == 1
        with pytest.raises(PhysicsError, match="4096"):
            world.update_tile("p", collision="one_way", body_group="platform")
        assert world.solid == {"s"} and not world.one_way and not world.body_groups
        assert stage.physics._terrain[0].native is native and len(native.shapes) == 1
    finally:
        close(stage)


def test_join_and_extend_keep_collision_filters_and_independent_settings() -> None:
    left = TileMap(
        ["a"],
        {"a": TILE},
        tile_size=(32, 32),
        solid={"a"},
        collides_with={"a": "player"},
    )
    right = TileMap(["a"], {"a": TILE}, tile_size=(32, 32), solid={"a"})
    with pytest.raises(ValueError, match="Conflicting collision filters"):
        left.join(right, direction="right")
    right.update_tile("a", collides_with="player")
    combined = left.join(right, direction="right")
    extended = combined.extend(["aa"])
    assert extended.collides_with == {"a": {"player"}}
    extended.update_tile("a", collides_with=None)
    assert not extended.collides_with
    assert combined.collides_with == left.collides_with == right.collides_with == {"a": {"player"}}


def test_body_cast_respects_live_tile_filter() -> None:
    wall = TileMap(["w"], {"w": TILE}, tile_size=(32, 32), solid={"w"}, x=20, y=16)
    stage = Stage()
    hero = Sprite(ACTOR, body_type=BodyType.DYNAMIC, body_group="player")
    stage.add(wall, hero)
    try:
        assert not hero.body.can_travel(distance=50, direction=90)
        wall.update_tile("w", collides_with="enemy")
        assert hero.body.can_travel(distance=50, direction=90)
        hit = stage.physics.raycast((0, 0), (50, 0), ignore=[hero])
        assert hit is not None and hit.target is wall
        wall.update_tile("w", collides_with=None)
        assert not hero.body.can_travel(distance=50, direction=90)
    finally:
        close(stage)
