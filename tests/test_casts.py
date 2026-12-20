"""Continuous, read-only physics queries and their beginner convenience methods."""

from pathlib import Path
from runpy import run_path
from typing import cast

import pytest

from plocks import (
    BodyType,
    Box,
    CastIgnore,
    CastTarget,
    Circle,
    Image,
    PhysicsError,
    Sprite,
    Stage,
    TileMap,
)
from plocks._runtime import advance, close


def test_thin_tile_sweep_first_path() -> None:
    """A clear destination cannot hide a thin tile crossed by the body."""
    stage = Stage(physics=True)
    actor = Sprite(Image.rectangle(10, 10))
    wall = TileMap(["#"], {"#": Image.rectangle(2, 40)}, tile_size=(2, 40), solid={"#"}, x=50, y=20)
    stage.add(actor)
    stage.add(wall)
    before = actor.position, actor.body.velocity, tuple(stage.objects)
    try:
        assert actor.body.can_fit_shape(Box(10, 10, center=(100, 0)))
        hit = actor.body.shape_cast(distance=100, direction=90)
        assert hit is not None and hit.target is wall and hit.cell == (0, 0)
        assert hit.distance == pytest.approx(45)
        assert hit.point == pytest.approx((50, 0))
        assert hit.normal == pytest.approx((-1, 0))
        assert not actor.body.can_travel(distance=100, direction=90)
        assert actor.body.can_travel(distance=40, direction=90)
        ray = stage.physics.raycast((0, 0), (100, 0), ignore=(actor,))
        assert ray is not None and ray.distance == pytest.approx(50)
        assert (actor.position, actor.body.velocity, tuple(stage.objects)) == before
    finally:
        close(stage)


@pytest.mark.parametrize("source", [Box(10, 10), Circle(5)])
def test_round_targets_and_misses(source: Box | Circle) -> None:
    """Box and circle sweeps use rounded target corners, not an expanded AABB."""
    stage = Stage(physics=True)
    target = Sprite(Image.rectangle(10, 10), x=50, body_type=BodyType.STATIC)
    stage.add(target)
    target.body.shape = Circle(5)
    try:
        hit = stage.physics.shape_cast(source, start=(0, 0), end=(100, 0))
        assert hit is not None and hit.distance == pytest.approx(40)
        assert hit.point == pytest.approx((45, 0)) and hit.cell is None
        assert stage.physics.shape_cast(source, start=(0, 30), end=(100, 30)) is None
        if isinstance(source, Box):
            corner = stage.physics.shape_cast(source, start=(0, 8), end=(100, 8))
            assert corner is not None and corner.distance == pytest.approx(41)
            assert corner.normal == pytest.approx((-0.8, 0.6))
            assert corner.point == pytest.approx((46, 3))
    finally:
        close(stage)


def test_orientation_scale_and_offset() -> None:
    """Collider orientation is independent of travel heading; centers scale too."""
    stage = Stage(physics=True)
    wall = Sprite(Image.rectangle(2, 100), x=51, body_type=BodyType.STATIC)
    stage.add(wall)
    try:
        rotated = stage.physics.shape_cast(
            Box(10, 20), start=(0, 0), end=(100, 0), direction=0, scale=2
        )
        assert rotated is not None and rotated.distance == pytest.approx(30)
        offset = stage.physics.shape_cast(Circle(5, center=(3, 0)), start=(0, 0), end=(100, 0))
        assert offset is not None and offset.distance == pytest.approx(42)
    finally:
        close(stage)


def test_ignore_objects_predicate_sensors_and_ties() -> None:
    """Filtering is per owner, stable under ties, and never changes actual collisions."""
    stage = Stage(physics=True)
    sensor = Sprite(Image.rectangle(10, 10), x=20, body_type=BodyType.STATIC)
    first = Sprite(sensor.image, x=50, body_type=BodyType.STATIC)
    second = Sprite(sensor.image, x=50, body_type=BodyType.STATIC)
    for actor in (sensor, first, second):
        stage.add(actor)
    sensor.body.sensor = True
    calls: list[CastTarget] = []

    def ignore(target: CastTarget) -> bool:
        calls.append(target)
        return target is first

    try:
        hit = stage.physics.raycast((0, 0), (100, 0))
        assert hit is not None and hit.target is first
        hit = stage.physics.raycast((0, 0), (100, 0), ignore=(first,))
        assert hit is not None and hit.target is second
        hit = stage.physics.raycast((0, 0), (100, 0), ignore=ignore)
        assert hit is not None and hit.target is second and calls == [first, second]
        assert stage.physics.raycast((0, 0), (100, 0), ignore=(first, second)) is None
        assert not first.body.sensor and sensor.body.sensor
    finally:
        close(stage)


def test_initial_overlap_zero_length_and_contact_directions() -> None:
    """Inside rays report zero; touching movement can separate or slide along a wall."""
    stage = Stage(physics=True)
    wall = Sprite(Image.rectangle(10, 100), x=15, body_type=BodyType.STATIC)
    stage.add(wall)
    try:
        inside = stage.physics.raycast((15, 0), (15, 0))
        assert inside is not None and inside.distance == 0 and inside.normal == (0, 0)
        assert stage.physics.raycast((0, 0), (0, 0)) is None
        assert stage.physics.shape_cast(Box(10, 10), start=(5, 0), end=(0, 0)) is None
        assert stage.physics.shape_cast(Box(10, 10), start=(5, 0), end=(5, 20)) is None
        into = stage.physics.shape_cast(Box(10, 10), start=(5, 0), end=(8, 0))
        assert into is not None and into.distance == 0
        overlap = stage.physics.shape_cast(Box(10, 10), start=(15, 0), end=(15, 0))
        assert overlap is not None and overlap.distance == 0
    finally:
        close(stage)


def test_one_way_direction_and_hit_snapshot() -> None:
    """Movement passes upward through one-way cells; ray hits remain geometric snapshots."""
    stage = Stage(physics=True)
    grid = TileMap(
        ["P"], {"P": Image.rectangle(40, 10)}, tile_size=(40, 10), one_way={"P"}, x=-20, y=0
    )
    stage.add(grid)
    try:
        assert stage.physics.shape_cast(Box(10, 10), start=(0, -20), end=(0, 20)) is None
        down = stage.physics.shape_cast(Box(10, 10), start=(0, 20), end=(0, -20))
        assert down is not None and down.distance == pytest.approx(15) and down.cell == (0, 0)
        assert down.normal == pytest.approx((0, 1))
        up = stage.physics.raycast((0, -20), (0, 20))
        assert up is not None and up.cell == (0, 0)
        grid.set_tile(row=0, column=0, tile=None)
        assert down.point == pytest.approx((0, 0)) and down.target is grid
        assert stage.physics.raycast((0, -20), (0, 20)) is None
    finally:
        close(stage)


def test_ground_ahead_checks_the_platform_beyond_the_leading_edge() -> None:
    """The forward path stays clear over a ledge while ground ahead disappears."""
    stage = Stage(physics=True)
    actor = Sprite(Image.rectangle(20, 20), x=50, y=10)
    floor = TileMap(
        ["##."], {"#": Image.rectangle(32, 32)}, tile_size=(32, 32), solid={"#"}, x=0, y=0
    )
    stage.add(floor)
    stage.add(actor)
    try:
        before = actor.position, actor.direction, actor.body.velocity, tuple(stage.objects)
        assert actor.body.ground_ahead(distance=3, max_drop=0)
        assert not actor.body.ground_ahead(distance=5)
        assert actor.body.can_travel(distance=5)
        assert (
            actor.position,
            actor.direction,
            actor.body.velocity,
            tuple(stage.objects),
        ) == before
        actor.x = 17
        assert actor.body.ground_ahead(distance=5, max_drop=0)  # Exactly on the tile seam.
    finally:
        close(stage)


@pytest.mark.parametrize("shape", [Box(8, 8, center=(3, 0)), Circle(4, center=(3, 0))])
def test_ground_ahead_uses_scaled_offset_collider_and_requested_heading(
    shape: Box | Circle,
) -> None:
    """A larger image does not move the probe, and checking left keeps the actor facing right."""
    stage = Stage(physics=True)
    actor = Sprite(Image.rectangle(60, 60), shape=shape, x=12, y=8, scale=2)
    floor = Sprite(Image.rectangle(32, 8), x=16, y=-4, body_type=BodyType.STATIC)
    stage.add(floor)
    stage.add(actor)
    try:
        assert actor.body.ground_ahead(distance=5)
        assert not actor.body.ground_ahead(distance=7)
        assert not actor.body.ground_ahead(distance=7, direction=45)
        assert actor.body.ground_ahead(distance=7, direction=-45)
        assert actor.body.ground_ahead(distance=7, direction=270)
        assert not actor.body.ground_ahead(distance=7, direction=180)
        assert not actor.body.ground_ahead(distance=7, direction=360)
        assert actor.direction == 90
    finally:
        close(stage)


def test_ground_ahead_uses_rotated_collider_bounds() -> None:
    """Rotating a narrow box changes its feet and leading edge in world coordinates."""
    stage = Stage(physics=True)
    actor = Sprite(Image.rectangle(4, 20), x=20, y=2, direction=0, shape=Box(4, 20))
    floor = Sprite(Image.rectangle(32, 8), x=16, y=-4, body_type=BodyType.STATIC)
    stage.add(floor)
    stage.add(actor)
    try:
        assert actor.body.ground_ahead(distance=1, direction=90, max_drop=0)
        assert not actor.body.ground_ahead(distance=3, direction=90)
        actor.direction = 90
        actor.y = 10
        assert actor.body.ground_ahead(distance=3, max_drop=0)
        actor.direction = 0
        assert not actor.body.ground_ahead(distance=1, direction=90)
    finally:
        close(stage)


@pytest.mark.parametrize("moving", [False, True])
def test_ground_ahead_respects_one_way_platforms_and_drop_limit(moving: bool) -> None:
    """One-way tiles and kinematic platforms count from above, including exact-height hits."""
    stage = Stage(physics=True)
    actor = Sprite(Image.rectangle(10, 10), y=11)
    platform: TileMap | Sprite
    if moving:
        platform = Sprite(
            Image.rectangle(32, 4), x=24, y=-2, body_type=BodyType.KINEMATIC, one_way=True
        )
    else:
        platform = TileMap(
            ["P"], {"P": Image.rectangle(32, 16)}, tile_size=(32, 16), one_way={"P"}, x=8, y=0
        )
    stage.add(platform)
    stage.add(actor)
    try:
        assert not actor.body.ground_ahead(distance=10)
        assert actor.body.ground_ahead(distance=10, max_drop=6)
        actor.y = 5
        assert actor.body.ground_ahead(distance=10, max_drop=0)
        actor.y = 4.95
        assert actor.body.ground_ahead(distance=10, max_drop=0)
        actor.y = 4
        assert not actor.body.ground_ahead(distance=10, max_drop=0)
        if isinstance(platform, Sprite):
            platform.x += 50
            actor.y = 5
            assert not actor.body.ground_ahead(distance=10)
            assert actor.body.ground_ahead(distance=60)
    finally:
        close(stage)


def test_ground_ahead_ignores_sensors_and_surfaces_excluded_by_either_body() -> None:
    """Only surfaces that can support this body count, regardless of their visibility."""
    stage = Stage(physics=True)
    actor = Sprite(Image.rectangle(10, 10), y=5, collision_group="hero", collides_with={"floor"})
    sensor = Sprite(
        Image.rectangle(12, 8), x=15, y=-4, body_type=BodyType.STATIC, collision_group="floor"
    )
    excluded = Sprite(
        sensor.image,
        x=15,
        y=-4,
        body_type=BodyType.STATIC,
        collision_group="floor",
        collides_with={"enemy"},
    )
    terrain = TileMap(
        ["#"], {"#": Image.rectangle(32, 32)}, tile_size=(32, 32), solid={"#"}, x=8, y=0
    )
    for obj in (actor, sensor, excluded, terrain):
        stage.add(obj)
    sensor.body.sensor = True
    try:
        assert not actor.body.ground_ahead(distance=10)
        sensor.visible = False
        sensor.body.sensor = False
        assert actor.body.ground_ahead(distance=10)
        actor.body.sensor = True
        assert not actor.body.ground_ahead(distance=10)
    finally:
        close(stage)


def test_ground_ahead_validates_inputs_and_requires_an_attached_body() -> None:
    """Invalid geometry fails even for a vertical heading and stale handles are rejected."""
    stage = Stage(physics=True)
    actor = Sprite(Image.rectangle(10, 10))
    stage.add(actor)
    try:
        body = actor.body
        assert not body.ground_ahead(distance=0)
        with pytest.raises(ValueError, match="distance"):
            body.ground_ahead(distance=-1, direction=0)
        with pytest.raises(ValueError, match="max_drop"):
            body.ground_ahead(distance=1, max_drop=float("inf"))
        with pytest.raises(ValueError, match="direction"):
            body.ground_ahead(distance=1, direction=float("nan"))
        stage.remove(actor)
        with pytest.raises(PhysicsError, match="removed"):
            body.ground_ahead(distance=1)
    finally:
        close(stage)


def test_look_ahead_activity_patrols_from_ledge_to_wall() -> None:
    """The lesson turns before both obstacles and keeps the enemy on its upper platform."""
    source = Path(__file__).parents[1] / "docs/activities/look_ahead.py"
    game = run_path(str(source))
    stage = cast(Stage, game["stage"])
    hero = cast(Sprite, game["hero"])
    enemy = cast(Sprite, game["enemy"])
    # Keep the hero on the lower floor so the patrol meets the wall itself.
    hero.position = (175, -112)
    stage._state = "running"
    turns: list[tuple[float, float]] = []
    try:
        for tick in range(401):
            heading = enemy.direction
            advance(stage, tick / stage.tick_rate)
            if enemy.direction != heading:
                turns.append((enemy.x, enemy.direction))
            assert enemy.y == pytest.approx(-16, abs=0.5)

        assert len(turns) == 2
        ledge_x, after_ledge = turns[0]
        wall_x, after_wall = turns[1]
        assert 124 < ledge_x < 134 and after_ledge == 270
        assert -198 < wall_x < -188 and after_wall == 90
    finally:
        close(stage)


@pytest.mark.parametrize("penetration", [0.0, 0.1])
@pytest.mark.parametrize("direction", [90, 270])
@pytest.mark.parametrize("seam_gap", [0, 6])
@pytest.mark.parametrize("shape", [Box(20, 32), Circle(10)])
def test_floor_tile_seams_allow_tangential_travel(
    penetration: float, direction: float, seam_gap: int, shape: Box | Circle
) -> None:
    """Decorative tiles and adjacent solid floor cells allow horizontal travel."""
    stage = Stage()
    tile = Image.rectangle(32, 32)
    world = TileMap(
        ["dddddd", "######"],
        {"d": tile, "#": tile},
        tile_size=(32, 32),
        solid={"#"},
        x=0,
        y=32,
    )
    x = 22 - seam_gap if direction == 90 else 170 + seam_gap
    height = shape.height / 2 if isinstance(shape, Box) else shape.radius
    actor = Sprite(
        Image.rectangle(20, 32),
        x=x,
        y=height - penetration,
        body_type=BodyType.DYNAMIC,
        shape=shape,
    )
    stage.add(world)
    stage.add(actor)
    try:
        assert actor.body.can_travel(distance=100, direction=direction)
        end_x = x + (100 if direction == 90 else -100)
        assert (
            stage.physics.shape_cast(
                shape, start=actor.position, end=(end_x, actor.y), ignore=(actor,)
            )
            is None
        )
        assert not actor.body.can_travel(distance=4, direction=180)
    finally:
        close(stage)


@pytest.mark.parametrize("penetration", [0.0, 0.1])
def test_floor_seams_do_not_hide_a_real_wall(penetration: float) -> None:
    """A raised cell still blocks the actor after several passable floor seams."""
    stage = Stage()
    tile = Image.rectangle(32, 32)
    world = TileMap(
        ["dddwdd", "######"],
        {"d": tile, "w": tile, "#": tile},
        tile_size=(32, 32),
        solid={"w", "#"},
        body_groups={"w": "wall"},
        x=0,
        y=32,
    )
    actor = Sprite(Image.rectangle(20, 32), x=16, y=16 - penetration, body_type=BodyType.DYNAMIC)
    stage.add(world)
    stage.add(actor)
    try:
        hit = actor.body.shape_cast(distance=100, direction=90)
        assert hit is not None
        assert hit.target is world and hit.cell == (0, 3) and hit.body_group == "wall"
        assert hit.distance == pytest.approx(70)
        assert hit.normal == pytest.approx((-1, 0))
        assert actor.body.can_travel(distance=69, direction=90)
        assert not actor.body.can_travel(distance=71, direction=90)
        actor.y = 15  # Deep overlap still blocks rather than treating it as support.
        assert not actor.body.can_travel(distance=8, direction=90)
    finally:
        close(stage)


def test_wall_tile_seams_allow_vertical_sliding() -> None:
    """The same contact rule works beside a tiled wall."""
    stage = Stage()
    tile = Image.rectangle(32, 32)
    world = TileMap(["#"] * 6, {"#": tile}, tile_size=(32, 32), solid={"#"}, x=0, y=192)
    actor = Sprite(Image.rectangle(20, 20), x=-10, y=176, body_type=BodyType.DYNAMIC)
    stage.add(world)
    stage.add(actor)
    try:
        assert actor.body.can_travel(distance=100, direction=180)
        assert not actor.body.can_travel(distance=4, direction=90)
    finally:
        close(stage)


def test_resting_body_can_travel_horizontally() -> None:
    """Solver-floor penetration must not make an enemy see a wall in front of itself."""
    from plocks._physics import _integrate

    stage = Stage(physics=True)
    actor = Sprite(Image.rectangle(10, 10), y=10)
    floor = Sprite(Image.rectangle(300, 10), y=-5, body_type=BodyType.STATIC)
    stage.add(actor)
    stage.add(floor)
    actor.body.rotation_locked = True
    try:
        for _ in range(90):
            _integrate(stage, 1 / 60)
        assert actor.body.grounded
        assert actor.body.can_travel(distance=20, direction=90)
        assert not actor.body.can_travel(distance=20, direction=180)
    finally:
        close(stage)


def test_filters_fail_without_mutation_and_slots_match_approval() -> None:
    """Callback errors are observed; results add no owners or mutable lifecycle facts."""
    from dataclasses import FrozenInstanceError, fields
    from typing import cast

    stage = Stage(physics=True)
    target = Sprite(Image.rectangle(10, 10), x=50, body_type=BodyType.STATIC)
    stage.add(target)
    before = target.position, target.body.velocity, tuple(stage.objects)

    def fail(owner: CastTarget) -> bool:
        raise ArithmeticError("ignore failure")

    def wrong(owner: CastTarget) -> str:
        return "yes"

    async def asynchronous(owner: CastTarget) -> bool:
        return True

    try:
        with pytest.raises(ArithmeticError, match="ignore failure"):
            stage.physics.raycast((0, 0), (100, 0), ignore=fail)
        with pytest.raises(TypeError, match="bool"):
            stage.physics.raycast((0, 0), (100, 0), ignore=cast(CastIgnore, wrong))
        with pytest.raises(TypeError, match="synchronous"):
            stage.physics.raycast((0, 0), (100, 0), ignore=cast(CastIgnore, asynchronous))
        hit = stage.physics.raycast((0, 0), (100, 0))
        assert hit is not None
        assert {f.name for f in fields(hit)} == {
            "target",
            "point",
            "normal",
            "distance",
            "cell",
            "body_group",
        }
        with pytest.raises(FrozenInstanceError):
            field_name = "distance"
            setattr(hit, field_name, 1)
        assert before == (target.position, target.body.velocity, tuple(stage.objects))
        with pytest.raises(ValueError):
            target.body.can_travel(distance=-1)
        with pytest.raises(ValueError):
            stage.physics.raycast((0, 0), (float("inf"), 0))
        with pytest.raises(ValueError):
            stage.physics.shape_cast(Box(1, 1), start=(0, 0), end=(1, 0), scale=0)
        saved = target.body
        target.remove()
        with pytest.raises(PhysicsError):
            saved.can_travel(distance=1)
    finally:
        close(stage)


def test_tile_filter_once_visibility_and_cell_edits() -> None:
    """One map is one filter owner even when a sweep crosses several physical cells."""
    stage = Stage(physics=True)
    grid = TileMap(
        ["###"], {"#": Image.rectangle(10, 20)}, tile_size=(10, 20), solid={"#"}, x=50, y=10
    )
    grid.visible = False
    stage.add(grid)
    calls: list[CastTarget] = []

    def keep(target: CastTarget) -> bool:
        calls.append(target)
        return False

    try:
        hit = stage.physics.shape_cast(Circle(2), start=(0, 0), end=(100, 0), ignore=keep)
        assert hit is not None and hit.cell == (0, 0)
        assert calls == [grid]
        assert stage.physics.raycast((0, 0), (100, 0), ignore=(grid,)) is None
        grid.set_tile(row=0, column=0, tile=None)
        next_hit = stage.physics.raycast((0, 0), (100, 0))
        assert next_hit is not None and next_hit.cell == (0, 1) and next_hit.distance == 60
        assert hit.cell == (0, 0) and hit.distance == 48
        stage._state = "running"
        stage.pause()
        assert stage.physics.raycast((0, 0), (100, 0)) is not None
    finally:
        close(stage)
    with pytest.raises(PhysicsError):
        stage.physics.raycast((0, 0), (100, 0))


def test_body_cast_borrows_actual_one_way_collider() -> None:
    """A one-way actor casts its physical top edge, not its visual enclosing box."""
    stage = Stage(physics=True)
    platform = Sprite(Image.rectangle(40, 20), body_type=BodyType.KINEMATIC, one_way=True)
    obstacle = Sprite(Image.rectangle(10, 10), x=60, y=-5, body_type=BodyType.STATIC)
    stage.add(platform)
    stage.add(obstacle)
    try:
        assert platform.body.can_travel(distance=100, direction=90)
        obstacle.y = 10
        hit = platform.body.shape_cast(distance=100, direction=90)
        assert hit is not None and hit.target is obstacle and hit.distance == pytest.approx(35)
    finally:
        close(stage)


def test_one_way_cell_identity_with_fractional_world_origin() -> None:
    """Cell coordinates do not drift to an adjacent row at a one-way top edge."""
    stage = Stage(physics=True)
    grid = TileMap(
        [".", "P"], {"P": Image.rectangle(32, 32)}, tile_size=(32, 32), one_way={"P"}, x=0.1, y=0.3
    )
    stage.add(grid)
    try:
        hit = stage.physics.raycast((16.1, 10), (16.1, -100))
        assert hit is not None and hit.cell == (1, 0)
    finally:
        close(stage)


def test_box_face_hits_rotated_target_at_its_vertex() -> None:
    """The hit point lies on the contact feature, not a nearby non-contact face."""
    from math import sqrt

    stage = Stage(physics=True)
    target = Sprite(Image.rectangle(20, 20), x=50, body_type=BodyType.STATIC)
    target.direction = 135
    stage.add(target)
    try:
        hit = stage.physics.shape_cast(Box(10, 20), start=(0, 8), end=(100, 8))
        assert hit is not None
        assert hit.distance == pytest.approx(45 - 10 * sqrt(2))
        assert hit.point == pytest.approx((50 - 10 * sqrt(2), 0), abs=1e-7)
    finally:
        close(stage)
