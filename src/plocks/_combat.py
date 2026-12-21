"""Small combat helpers; all geometry and decisions are operation-local."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from math import sqrt
from typing import TYPE_CHECKING, cast

from ._containment import _BOUNDARY
from ._containment import _pair as boundary_pair
from .contacts import Contact, _resolve_contact
from .errors import PhysicsError, StageError
from .geometry import _number, _positive
from .physics import Body, _native
from .queries import CastIgnore, CastTarget
from .tiling import TileMap

if TYPE_CHECKING:
    import pymunk

    from ._commands import Actor
    from .actions import Action
    from .physics import Physics


def _walk(body: Body, speed: float, current: Action | None = None) -> None:
    """Set horizontal velocity without claiming the vertical motion channel."""
    from ._scripts import _conflicts
    from .physics import BodyType, _native

    speed = _number(speed, "speed")
    native = _native(body)
    if body.body_type is BodyType.STATIC:
        raise PhysicsError("Static bodies cannot walk")
    _conflicts(body._actor, True, False, current)
    native.velocity = (speed, native.velocity.y)
    native.activate()


def _jump(body: Body, height: float, current: Action | None = None) -> bool:
    """Launch a grounded dynamic body against strictly downward vertical gravity."""
    from ._scripts import _conflicts
    from .physics import _dynamic

    height = _positive(height, "height")
    native = _dynamic(body)
    gx, gy = body._world.gravity
    if gx != 0 or gy >= 0:
        raise PhysicsError("jump requires downward vertical gravity (0, negative)")
    speed = _number(sqrt(2 * -gy * height), "jump speed")
    if not body.grounded:
        return False
    _conflicts(body._actor, False, True, current)
    native.velocity = (native.velocity.x, speed)
    native.activate()
    return True


def _can_see(actor: Actor, other: Actor, distance: float | None, ignore: CastIgnore) -> bool:
    """Check range and opaque physics geometry between two attached actor anchors."""
    from ._casts import _filter
    from .puppets import Puppet
    from .sprites import Sprite
    from .stage import _attached

    if not isinstance(other, (Sprite, Puppet)):
        raise TypeError("can_see requires a Sprite or Puppet")
    limit = None if distance is None else _number(distance, "distance", minimum=0)
    skipped = _filter(ignore)
    stage = _attached(actor)
    if other._stage is not stage:
        raise StageError("Sight targets must belong to the same stage")
    world = stage.physics
    separation = actor.distance_to(other)
    if limit is not None and separation > limit:
        return False
    if not separation:
        return True

    def exclude(target: CastTarget) -> bool:
        return target is actor or skipped(target)

    hit = world.raycast(actor.position, other.position, ignore=exclude)
    return hit is None or hit.target is other


def _group(value: str) -> str:
    """Validate a named collision category before changing a body."""
    if not isinstance(value, str):
        raise TypeError("Collision group names must be strings")
    if not value.strip():
        raise ValueError("Collision group names must not be empty")
    return value


def _groups(value: Iterable[str] | None) -> frozenset[str] | None:
    if value is None:
        return None
    if isinstance(value, str):
        return frozenset((_group(value),))
    return frozenset(_group(name) for name in value)


def _wake(world: Physics) -> None:
    for body in world._bodies:
        _native(body).activate()


type _ContactConfig = tuple[str, frozenset[str] | None, Mapping[str, Contact]]


def _target_group(target: CastTarget, cell: tuple[int, int] | None) -> str:
    """Read the actual group of an actor or physical tile."""
    if isinstance(target, TileMap):
        key = None if cell is None else target._cells[cell[0]][cell[1]]
        return "terrain" if key is None else target.body_groups.get(key, "terrain")
    return target.body_group


def _contact_config(
    world: Physics,
    shape: pymunk.Shape,
    owners: Mapping[pymunk.Body, CastTarget] | None,
) -> _ContactConfig:
    """Borrow the group, eligibility and local rules of one registered shape."""
    native = shape.body
    assert native is not None
    target: CastTarget
    if owners is None:
        body = next((body for body in world._bodies if body._native is native), None)
        if body is not None:
            return body._body_group, body._collides_with, body._actor.contact_with
        target = next(t.tilemap for t in world._terrain if t.native is native)
    else:
        target = owners[native]
    if not isinstance(target, TileMap):
        body = target.body
        return body._body_group, body._collides_with, target.contact_with
    if not target.body_groups and not target.contact_with and not target.collides_with:
        return "terrain", None, {}
    from ._casts import _cell

    row, column = _cell(target, shape)
    key = target._cells[row][column]
    assert key is not None
    return (
        target.body_groups.get(key, "terrain"),
        target.collides_with.get(key),
        target.contact_with.get(key, {}),
    )


def _groups_allow(a: _ContactConfig, b: _ContactConfig) -> bool:
    """Both physical owners must admit the other's actual group."""
    ag, accepts_a, _ = a
    bg, accepts_b, _ = b
    return (accepts_a is None or bg in accepts_a) and (accepts_b is None or ag in accepts_b)


def _pair_config(
    world: Physics,
    first: pymunk.Shape,
    second: pymunk.Shape,
    owners: Mapping[pymunk.Body, CastTarget] | None = None,
) -> tuple[_ContactConfig | None, _ContactConfig | None] | None:
    """Check eligibility, then return the two configurations (None for private walls)."""
    a, b = first.body, second.body
    if a is None or b is None or a is b:
        return None
    if first.collision_type == _BOUNDARY or second.collision_type == _BOUNDARY:
        boundary = boundary_pair(world, a, b)
        return (None, None) if boundary else None
    for link in world._connections:
        bodies = tuple(
            end._transform._native
            for end in link._endpoints
            if not isinstance(end, tuple) and isinstance(end._transform, Body)
        )
        if not link.collide and a in bodies and b in bodies:
            return None
    mine = _contact_config(world, first, owners)
    other = _contact_config(world, second, owners)
    return (mine, other) if _groups_allow(mine, other) else None


def _pair(
    world: Physics,
    first: pymunk.Shape,
    second: pymunk.Shape,
    owners: Mapping[pymunk.Body, CastTarget] | None = None,
) -> bool:
    """Check the same shape-level eligibility used by the native solver."""
    return _pair_config(world, first, second, owners) is not None


def _contact_handlers(space: pymunk.Space) -> tuple[pymunk.CollisionHandler, ...]:
    """Borrow the existing solver callbacks that share pair/material rules."""
    from ._physics import _ONE_WAY

    return (
        space.add_default_collision_handler(),
        space.add_collision_handler(_ONE_WAY, 0),
        space.add_collision_handler(_BOUNDARY, 0),
        space.add_collision_handler(_BOUNDARY, _ONE_WAY),
    )


def _step_native(world: Physics, dt: float) -> None:
    """Keep callback failures in step-local scratch and raise outside Pymunk."""
    from ._physics import _space

    space = _space(world)
    failures: list[BaseException] = []
    handlers = _contact_handlers(space)
    for handler in handlers:
        handler.data["plocks_step_failures"] = failures
    try:
        space.step(dt)
    except BaseException as error:
        if failures:
            raise failures[0] from error
        raise
    finally:
        for handler in handlers:
            del handler.data["plocks_step_failures"]
    if failures:
        raise failures[0]


def _install_filter(world: Physics) -> None:
    """Install the shared pair/material test while preserving one-way begin."""
    from ._physics import _space

    def accept(arbiter: pymunk.Arbiter, space: pymunk.Space, data: dict[str, object]) -> bool:
        try:
            a, b = arbiter.shapes
            pair = _pair_config(world, a, b)
            if pair is None:
                return False
            mine, other = pair
            if mine is None or other is None:
                return True
            if not world._contact_rules and not mine[2] and not other[2]:
                # Native resets these properties at each contact update.
                return True
            friction, bounce, _ = _resolve_contact(
                world._contact_rules, mine[0], other[0], mine[2], other[2]
            )
            arbiter.friction = a.friction * b.friction if friction is None else friction
            arbiter.restitution = a.elasticity * b.elasticity if bounce is None else bounce
            return True
        except BaseException as error:
            del arbiter
            failures = cast(list[BaseException] | None, data.get("plocks_step_failures"))
            if failures is None:
                raise
            if failures:
                failures[0].add_note(f"Additional native contact failure: {error!r}")
            else:
                failures.append(error)
            return False

    for handler in _contact_handlers(_space(world)):
        handler.pre_solve = accept
