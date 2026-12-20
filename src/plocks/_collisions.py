"""Physical contact episodes; Stage owns only the previous accepted owner pairs."""

from __future__ import annotations

from collections.abc import Iterable
from itertools import groupby
from typing import TYPE_CHECKING

from .errors import StageError
from .events import Collision
from .geometry import Point
from .physics import Body, Physics, _native
from .queries import CastTarget

if TYPE_CHECKING:
    import pymunk

    from ._commands import Actor
    from ._scripts import WhenBusy, _Handler
    from .stage import Stage

_MAX_CONTACTS = 8192

type _Episode = tuple[Actor, CastTarget, str | None]
type _Impact = tuple[Actor, Collision, str | None, int]
type _Channels = tuple[bool, frozenset[str]]


def _channels(stage: Stage) -> dict[Actor, _Channels]:
    """Derive the generic and group-specific episodes needed by each receiver."""
    selections: dict[Actor, _Channels] = {}
    for handler, groups in stage._hit_handlers:
        if handler.actor is not None:
            generic, names = selections.get(handler.actor, (False, frozenset()))
            selections[handler.actor] = (
                generic or groups is None,
                names if groups is None else names | groups,
            )
    return selections


def _episode_keys(actor: Actor, collision: Collision, channels: _Channels) -> Iterable[_Episode]:
    generic, names = channels
    if generic:
        yield actor, collision.target, None
    if collision.body_group is not None and collision.body_group in names:
        yield actor, collision.target, collision.body_group


def _supported(platform: pymunk.Shape, actor: pymunk.Shape, slop: float) -> bool:
    """Query-only top eligibility for pairs without a native solver arbiter."""
    top, box = platform.cache_bb().top, actor.cache_bb()
    if platform.body is None or actor.body is None or box.bottom < top - 2 * slop:
        return False
    point = ((box.left + box.right) / 2, top)
    relative = actor.body.velocity_at_world_point(point) - platform.body.velocity_at_world_point(
        point
    )
    return float(relative.y) <= 1


def _allowed(
    world: Physics,
    mine: pymunk.Shape,
    other: pymunk.Shape,
    native: bool,
    owners: dict[pymunk.Body, CastTarget],
) -> bool:
    """Borrow current filters, linked-pair rules and one-way acceptance."""
    from ._combat import _pair
    from ._physics import _ONE_WAY, _space
    from .tiling import TileMap

    a, b = mine.body, other.body
    if a is None or b is None or a is b:
        return False
    source, target = owners.get(a), owners.get(b)
    # Private containment walls have no public collision target.
    if source is None or isinstance(source, TileMap) or target is None:
        return False
    if not _pair(world, mine, other, owners):
        return False
    if native:
        return True
    slop = float(_space(world).collision_slop)
    return (mine.collision_type != _ONE_WAY or _supported(mine, other, slop)) and (
        other.collision_type != _ONE_WAY or _supported(other, mine, slop)
    )


def _tangent(mine: pymunk.Shape, other: pymunk.Shape) -> tuple[Point, Point] | None:
    """Include exact rounded-shape tangency that native circle queries exclude."""
    from ._sweep import _core, _expanded, _witness
    from .geometry import _point

    assert mine.body is not None
    anchor = float(mine.body.position.x), float(mine.body.position.y)
    core, radius = _core(mine)
    offsets = tuple((x - anchor[0], y - anchor[1]) for x, y in core)
    expanded = _expanded(other, offsets, radius)
    try:
        info = expanded.point_query(anchor)
        if abs(float(info.distance)) > 1e-8:
            return None
        normal = _point((float(info.gradient.x), float(info.gradient.y)), "contact normal")
        return _witness(other, anchor, offsets, normal), normal
    finally:
        expanded.body = None


def _actor_contacts(
    world: Physics,
    actor: Actor,
    owners: dict[pymunk.Body, CastTarget],
    result: dict[_Episode, Collision],
    channels: _Channels,
) -> None:
    """Collect one receiver synchronously; never leak a native callback exception."""
    import pymunk

    from ._casts import _cell
    from ._combat import _target_group
    from ._physics import _ONE_WAY, _space
    from .tiling import TileMap

    body = _native(actor.body)
    failures: list[BaseException] = []
    raw: list[tuple[pymunk.Shape, pymunk.Shape, Point, Point]] = []

    def record(
        other: pymunk.Shape, point: tuple[float, float], normal: tuple[float, float]
    ) -> None:
        target = owners.get(other.body) if other.body is not None else None
        if target is None or target is actor:
            return
        cell = _cell(target, other) if isinstance(target, TileMap) else None
        collision = Collision(target, point, normal, cell, _target_group(target, cell))
        for key in _episode_keys(actor, collision, channels):
            old = result.get(key)
            if old is None or (cell or (-1, -1)) < (old.cell or (-1, -1)):
                result[key] = collision
        if len(result) > _MAX_CONTACTS:
            raise StageError("Physical contacts exceeded the 8192-pair limit")

    def collect(arbiter: pymunk.Arbiter) -> None:
        if failures:
            return
        try:
            a, b = arbiter.shapes
            mine, other = (a, b) if a.body is body else (b, a)
            points = arbiter.contact_point_set.points
            if not points:
                return
            point = points[0].point_b if mine is a else points[0].point_a
            sign = -1 if mine is a else 1
            normal = arbiter.normal
            raw.append(
                (
                    mine,
                    other,
                    (float(point.x), float(point.y)),
                    (sign * float(normal.x), sign * float(normal.y)),
                )
            )
        except BaseException as error:  # noqa: BLE001 -- raise outside the native callback boundary
            failures.append(error)
        finally:
            # Native arbiters must never escape their callback, even in a traceback.
            del arbiter

    body.each_arbiter(collect)
    if failures:
        raise failures[0]
    # Different tiles share a body, so track exact shape pairs within this sample.
    confirmed: set[tuple[pymunk.Shape, pymunk.Shape]] = set()
    for native_mine, native_other, contact_point, contact_normal in raw:
        if _allowed(world, native_mine, native_other, True, owners):
            record(native_other, contact_point, contact_normal)
            confirmed.add((native_mine, native_other))
    for mine in body.shapes:
        mine.cache_bb()
        for hit in _space(world).shape_query(mine):
            other = hit.shape
            if other is None or not _allowed(world, mine, other, False, owners):
                continue
            contact = hit.contact_point_set
            if not contact.points:
                continue
            point = contact.points[0].point_b
            normal = (-float(contact.normal.x), -float(contact.normal.y))
            if other.collision_type == _ONE_WAY:
                normal = (0.0, 1.0)
            elif mine.collision_type == _ONE_WAY:
                normal = (0.0, -1.0)
            record(other, (float(point.x), float(point.y)), normal)
            confirmed.add((mine, other))
        # Chipmunk excludes zero-depth circle tangency from shape_query. Use the
        # existing configuration-space geometry only for these rounded pairs.
        for candidate in _space(world).bb_query(mine.cache_bb(), mine.filter):
            if not isinstance(mine, pymunk.Circle) and not isinstance(candidate, pymunk.Circle):
                continue
            if (mine, candidate) in confirmed:
                continue
            if not _allowed(world, mine, candidate, False, owners):
                continue
            tangent = _tangent(mine, candidate)
            if tangent is not None:
                tangent_point, tangent_normal = tangent
                record(candidate, tangent_point, tangent_normal)


def _contacts(stage: Stage, channels: dict[Actor, _Channels]) -> dict[_Episode, Collision]:
    """Combine accepted solver evidence with exact non-solver/sensor geometry."""
    world = stage._physics
    if world is None or not stage._hit_handlers:
        return {}
    owners: dict[pymunk.Body, CastTarget] = {
        body._native: body._actor for body in world._bodies if body._native is not None
    }
    owners.update(
        {
            terrain.native: terrain.tilemap
            for terrain in world._terrain
            if terrain.native is not None
        }
    )
    result: dict[_Episode, Collision] = {}
    for actor, selected in channels.items():
        if actor._stage is stage and isinstance(actor._transform, Body):
            _actor_contacts(world, actor, owners, result, selected)
    return result


def _sample(
    stage: Stage,
    swept: tuple[tuple[Body, Collision], ...],
    seen: set[_Episode],
    substep: int,
) -> tuple[_Impact, ...]:
    """Advance owner and group episodes, once per channel per tick."""
    from .puppets import Puppet
    from .sprites import Sprite

    previous = stage._hit_contacts
    channels = _channels(stage)
    current = _contacts(stage, channels)
    events = {key: collision for key, collision in current.items() if key not in previous}
    for body, collision in swept:
        actor, target = body._actor, collision.target
        blocking = not isinstance(target, (Sprite, Puppet)) or not target.body.sensor
        for key in _episode_keys(actor, collision, channels.get(actor, (False, frozenset()))):
            if blocking or key not in previous:
                events[key] = collision
        if isinstance(target, (Sprite, Puppet)):
            nx, ny = collision.normal
            reverse = Collision(actor, collision.point, (-nx, -ny), None, actor.body_group)
            for key in _episode_keys(target, reverse, channels.get(target, (False, frozenset()))):
                if blocking or key not in previous:
                    events[key] = reverse
    order = {obj: index for index, obj in enumerate(stage._members)} if events else {}
    ordered = sorted(
        events, key=lambda key: (order[key[0]], order[key[1]], key[2] is not None, key[2] or "")
    )
    output = tuple((key[0], events[key], key[2], substep) for key in ordered if key not in seen)
    seen.update((actor, collision.target, channel) for actor, collision, channel, _ in output)
    if len(current) > _MAX_CONTACTS or len(seen) > _MAX_CONTACTS:
        raise StageError("Physical contacts exceeded the 8192-pair/event limit")
    stage._hit_contacts = set(current)
    return output


def _dispatch(stage: Stage, impacts: tuple[_Impact, ...]) -> None:
    """Deliver captured episodes in registration order for each receiver/owner."""
    from ._scripts import _trigger
    from .tiling import TileMap

    if not impacts:
        return
    handlers: dict[Actor, list[tuple[_Handler, frozenset[str] | None]]] = {}
    for handler, groups in stage._hit_handlers:
        if handler.actor is not None:
            handlers.setdefault(handler.actor, []).append((handler, groups))
    for (_, actor, target), items in groupby(
        impacts, key=lambda impact: (impact[3], impact[0], impact[1].target)
    ):
        batch = tuple(items)
        for handler, groups in handlers.get(actor, ()):
            for _, collision, channel, _ in batch:
                if not stage.running or stage.paused:
                    return
                if (
                    actor._stage is stage
                    and target._stage is stage
                    and (isinstance(target, TileMap) or isinstance(target._transform, Body))
                    and (channel is None if groups is None else channel in groups)
                ):
                    _trigger(stage, handler, collision)


def _prune(stage: Stage, owner: CastTarget) -> None:
    stage._hit_contacts = {
        pair for pair in stage._hit_contacts if pair[0] is not owner and pair[1] is not owner
    }


def _bind(actor: Actor, work: object, busy: WhenBusy, groups: Iterable[str] | None) -> object:
    from ._combat import _groups
    from .scripts import Script
    from .stage import _attached, _work_handler

    _attached(actor)
    selected = _groups(groups)

    def register(work: object) -> object:
        stage = _attached(actor)
        if len(stage._hit_handlers) >= 1024:
            raise StageError("A stage supports at most 1024 hit handlers")
        handler = _work_handler(stage, actor, work, busy)
        stage._hit_handlers.append((handler, selected))
        return None if isinstance(work, Script) else work

    return register if work is None else register(work)
