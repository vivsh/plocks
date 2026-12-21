"""Concrete Pymunk construction, fixed stepping and local contact queries."""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil, degrees, hypot, inf, isfinite, radians
from typing import TYPE_CHECKING

from .errors import PhysicsError
from .geometry import Point, _Placement, _point, _positive
from .physics import Body, BodyType, Box, Circle, Physics, _native
from .sprites import Sprite

if TYPE_CHECKING:
    import pymunk

    from ._collisions import _Impact
    from ._commands import Actor
    from ._operations import _Request
    from .imaging import Image
    from .queries import CastTarget
    from .rigging import Pose
    from .stage import Stage
    from .tiling import TileMap


_ONE_WAY = 1


@dataclass(slots=True)
class _TileBody:
    tilemap: TileMap
    native: pymunk.Body | None


def _space(world: Physics) -> pymunk.Space:
    if world._space is None:
        raise PhysicsError("This physics world is closed")
    return world._space


def _moment(shape: Box | Circle, scale: float, mass: float) -> float:
    import pymunk

    value = (
        pymunk.moment_for_box(mass, (shape.width * scale, shape.height * scale))
        if isinstance(shape, Box)
        else pymunk.moment_for_circle(mass, 0, shape.radius * scale)
    )
    return _positive(float(value), "scaled inertia")


def _one_way(actor: Actor) -> bool:
    """Borrow immutable platform configuration; Puppets remain ordinary colliders."""
    return isinstance(actor, Sprite) and actor.one_way


def _begin_one_way(arbiter: pymunk.Arbiter, space: pymunk.Space, data: object) -> bool:
    """Reject underside/side pairs until separation; let the solver handle relative velocity.

    Rejecting a separating top contact would latch an ignored pair when a lift
    starts descending, preventing the rider from catching up and landing again.
    """
    return bool(arbiter.normal.y > 0.5)


def _shape(
    native: pymunk.Body, definition: Box | Circle, scale: float, *, one_way: bool = False
) -> pymunk.Shape:
    import pymunk

    x, y = _point((definition.center[0] * scale, definition.center[1] * scale), "scaled center")
    if isinstance(definition, Circle):
        if one_way:
            raise PhysicsError("One-way platforms require a Box collision shape")
        return pymunk.Circle(native, _positive(definition.radius * scale, "scaled radius"), (x, y))
    w, h = (
        _positive(definition.width * scale, "scaled width") / 2,
        _positive(definition.height * scale, "scaled height") / 2,
    )
    if one_way:
        edge = pymunk.Segment(native, (x - w, y + h), (x + w, y + h), 0)
        edge.collision_type = _ONE_WAY
        return edge
    return pymunk.Poly(native, [(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)])


def _image_shape(image: Image) -> Box:
    """Derive local image geometry without altering the actor or asset."""
    ax, ay = image.anchor
    return Box(image.width, image.height, (image.width / 2 - ax, ay - image.height / 2))


def _sync_shape(actor: Actor) -> None:
    """Update an automatic attachment only when its local geometry actually changes."""
    body = actor._transform
    if isinstance(body, Body) and body._auto_shape:
        definition = _default_shape(actor)
        if definition != body._shape:
            _replace_shape(body, definition, actor.scale)


def _sync_shapes(stage: Stage) -> None:
    """Synchronize current simulation visuals with attached automatic colliders."""
    from .imaging import Image

    if stage._physics is None:
        return
    for body in tuple(stage._physics._bodies):
        if not body._auto_shape:
            continue
        actor = body._actor
        if type(actor) is Sprite and type(actor._visual) is Image:
            image = actor._visual
            w, h = image._pixels.get_size()
            ax, ay = image.anchor
            shape = body._shape
            # A still costume can be compared to the existing local box without
            # constructing and validating an identical Box at every sample.
            if (
                isinstance(shape, Box)
                and shape.width == w
                and shape.height == h
                and shape.center == (w / 2 - ax, ay - h / 2)
            ):
                continue
        _sync_shape(actor)


def _can_fit(body: Body, definition: Box | Circle) -> bool:
    """Query temporary native geometry; never attach it to the live world."""
    import pymunk

    from ._containment import _clip, _footprint

    native = _native(body)
    area = body._actor._movement_bounds
    if area is not None:
        try:
            position = _clip(
                area,
                _footprint(body._actor, position=(0, 0), definition=definition),
                body._actor.position,
            )
        except ValueError:
            return False
        if hypot(position[0] - body._actor.x, position[1] - body._actor.y) > 1e-6:
            return False
    probe = pymunk.Body(body_type=pymunk.Body.KINEMATIC)
    probe.position, probe.angle = native.position, native.angle
    candidate = _shape(probe, definition, body._actor.scale)
    candidate.cache_bb()
    current_bottom = min(shape.cache_bb().bottom for shape in native.shapes)
    try:
        for hit in _space(body._world).shape_query(candidate):
            other = hit.shape
            if other is None or other.body is native or other.sensor:
                continue
            from ._combat import _pair

            if other.body is None or not _pair(body._world, next(iter(native.shapes)), other):
                continue
            if other.collision_type == _ONE_WAY:
                top = other.cache_bb().top
                if current_bottom < top - 1e-6:
                    continue
                if candidate.bb.bottom < top - 1e-6 < candidate.bb.top:
                    return False
            elif any(point.distance < -1e-6 for point in hit.contact_point_set.points):
                # Resting solver contacts may retain a tiny penetration. A new
                # shape with the same supporting edge must still fit there.
                depth = min(point.distance for point in hit.contact_point_set.points)
                existing = [shape.shapes_collide(other) for shape in native.shapes]
                supported = any(
                    contact.normal.y < -0.5
                    and hit.contact_point_set.normal.y < -0.5
                    and any(point.distance <= depth + 1e-6 for point in contact.points)
                    for contact in existing
                )
                if not supported:
                    return False
        return True
    finally:
        candidate.body = None


def _default_shape(actor: Actor, *, pose: Pose | None = None) -> Box:
    from .geometry import _rotate
    from .rigging import _pivots

    points: list[Point] = []
    if isinstance(actor, Sprite):
        return _image_shape(actor.image)
    else:
        pivots = _pivots(actor.pose if pose is None else pose)
        for name, image in actor.parts.items():
            (px, py), angle = pivots[name]
            ax, ay = image.anchor
            for x in (0, image.width):
                for y in (0, image.height):
                    rx, ry = _rotate((x - ax, ay - y), 90 + angle)
                    points.append((px + rx, py + ry))
    left, right = min(x for x, _ in points), max(x for x, _ in points)
    bottom, top = min(y for _, y in points), max(y for _, y in points)
    return Box(right - left, top - bottom, ((left + right) / 2, (bottom + top) / 2))


def _attach(world: Physics, actor: Actor) -> None:
    import pymunk

    from .physics import _role_for

    role = _role_for(actor, world._stage)
    if role is BodyType.NONE:
        return
    initial_shape = actor._initial_shape
    definition = _default_shape(actor) if initial_shape is None else initial_shape
    native_type = {
        BodyType.DYNAMIC: pymunk.Body.DYNAMIC,
        BodyType.STATIC: pymunk.Body.STATIC,
        BodyType.KINEMATIC: pymunk.Body.KINEMATIC,
    }[role]
    native = pymunk.Body(1, _moment(definition, actor.scale, 1), body_type=native_type)
    native.position = actor.position
    native.angle = radians(90 - actor.direction)
    native.center_of_gravity = (
        definition.center[0] * actor.scale,
        definition.center[1] * actor.scale,
    )
    shape = _shape(native, definition, actor.scale, one_way=_one_way(actor))
    shape.sensor = actor._projectile
    shape.friction, shape.elasticity = (0.7 if world._stage._legacy_physics else 0), 0
    _space(world).add(native, shape)
    body = object.__new__(Body)
    body._actor, body._world, body._native, body._shape = actor, world, native, definition
    body._boundary_native = None
    body._auto_shape = initial_shape is None
    body._drag = (0, 0)
    body._body_group = actor._body_group
    body._collides_with = actor._collides_with
    body._projectile = actor._projectile
    world._bodies.append(body)
    actor._transform = body
    try:
        from ._containment import _configure

        _configure(actor, actor._movement_bounds)
    except BaseException:
        _retire(body)
        raise


def _replace_shape(body: Body, definition: Box | Circle, scale: float) -> None:
    from .physics import _check_projectile_spin

    if body._projectile and body.angular_velocity:
        _check_projectile_spin(definition)
    from ._containment import _changed

    native = _native(body)
    position = _changed(body._actor, definition=definition, scale=scale)
    moment = (
        inf
        if body.rotation_locked or body.body_type is not BodyType.DYNAMIC
        else _moment(definition, scale, native.mass)
    )
    from ._connections import _anchor_changes, _apply_anchors

    changes = _anchor_changes(body, scale)
    original = next(iter(native.shapes))
    friction, bounce, sensor = original.friction, original.elasticity, original.sensor
    replacement = _shape(native, definition, scale, one_way=_one_way(body._actor))
    replacement.friction, replacement.elasticity = friction, bounce
    replacement.sensor = sensor
    space = _space(body._world)
    previous = tuple(native.shapes)
    previous = tuple(
        shape for shape in previous if shape is not replacement and shape.space is space
    )
    space.add(replacement)
    try:
        _apply_anchors(changes)
        space.remove(*previous)
    except BaseException as error:
        try:
            _apply_anchors(changes, restore=True)
        except BaseException as cleanup:  # noqa: BLE001 -- restore geometry without masking failure
            error.add_note(f"Anchor rollback also failed: {cleanup!r}")
        try:
            if replacement.space is space:
                space.remove(replacement)
            replacement.body = None
            for shape in previous:
                if shape.space is None:
                    space.add(shape)
        except BaseException as cleanup:  # noqa: BLE001 -- retain primary replacement failure
            error.add_note(f"Shape rollback also failed: {cleanup!r}")
        raise
    for shape in previous:
        shape.body = None
    native.center_of_gravity = (definition.center[0] * scale, definition.center[1] * scale)
    native.moment = moment
    body._shape = definition
    native.position = position
    space.reindex_shapes_for_body(native)
    native.activate()


def _retire(body: Body) -> None:
    if body._native is None:
        return
    native = body._native
    actor = body._actor
    from ._connections import _remove_actor
    from ._containment import _release

    _release(body)
    _remove_actor(body._world, actor)
    placement = _Placement(
        (float(native.position.x), float(native.position.y)),
        (90 - degrees(native.angle)) % 360,
    )
    space = _space(body._world)
    shapes = tuple(shape for shape in native.shapes if shape.space is space)
    space.remove(*shapes, native)
    for shape in tuple(native.shapes):
        shape.body = None
    body._native = None
    body._world._bodies.remove(body)
    if actor._transform is body:
        actor._transform = placement


def _close(world: Physics) -> None:
    if world._space is None:
        return
    for link in tuple(world._connections):
        link.disconnect()
    for body in tuple(world._bodies):
        _retire(body)
    for terrain in tuple(world._terrain):
        _remove_terrain(world, terrain.tilemap)
    world._contact_rules.clear()
    world._space = None


def _contacts(
    body: Body, owners: dict[pymunk.Body, CastTarget] | None = None
) -> list[tuple[pymunk.Shape, Point, Point]]:
    """Return fresh solver contact geometry without retaining native arbiters."""
    from ._combat import _pair

    native = _native(body)
    contacts: list[tuple[pymunk.Shape, Point, Point]] = []
    pairs: list[tuple[pymunk.Shape, pymunk.Shape]] = []

    def collect(arbiter: pymunk.Arbiter) -> None:
        a, b = arbiter.shapes
        pairs.append((a, b) if a.body is native else (b, a))

    native.each_arbiter(collect)
    for mine, other in pairs:
        if mine.sensor or other.sensor or not _pair(body._world, mine, other, owners):
            continue
        if other.collision_type == _ONE_WAY and mine.cache_bb().bottom < other.cache_bb().top - 0.2:
            continue
        if mine.collision_type == _ONE_WAY and other.cache_bb().bottom < mine.cache_bb().top - 0.2:
            continue
        fresh = mine.shapes_collide(other)
        if not fresh.points:
            continue
        normal = fresh.normal
        # Pymunk 6.11 shapes_collide can flip Segment/Poly normals without
        # flipping distance. Derive signed separation from the fresh geometry.
        if min((p.point_b - p.point_a).dot(normal) for p in fresh.points) > 0.2:
            continue
        support = (-float(normal.x), -float(normal.y))
        point = fresh.points[0].point_a
        contacts.append((other, support, (float(point.x), float(point.y))))
    return contacts


def _grounded(body: Body) -> bool:
    native = _native(body)
    gx, gy = body._world.gravity
    magnitude = hypot(gx, gy)
    if not magnitude:
        return False
    for other, (nx, ny), point in _contacts(body):
        assert other.body is not None
        relative = native.velocity_at_world_point(point) - other.body.velocity_at_world_point(point)
        if (
            nx * (-gx / magnitude) + ny * (-gy / magnitude) > 0.5
            and relative.x * nx + relative.y * ny <= 1
        ):
            return True
    return False


def _touching(body: Body, other: Body | TileMap) -> bool:
    target = (
        _native(other)
        if isinstance(other, Body)
        else next((t.native for t in body._world._terrain if t.tilemap is other), None)
    )
    return target is not None and any(shape.body is target for shape, _, _ in _contacts(body))


def _remove_terrain(world: Physics, tilemap: TileMap) -> None:
    for terrain in tuple(world._terrain):
        if terrain.tilemap is tilemap:
            if terrain.native is not None:
                shapes = tuple(terrain.native.shapes)
                _space(world).remove(*shapes, terrain.native)
                for shape in shapes:
                    shape.body = None
                terrain.native = None
            world._terrain.remove(terrain)


def _terrain(
    world: Physics,
    tilemap: TileMap,
    *,
    cells: list[list[str | None]] | None = None,
    position: Point | None = None,
    solid: frozenset[str] | None = None,
    one_way: frozenset[str] | None = None,
) -> None:
    import pymunk

    rows = tilemap._cells if cells is None else cells
    solid_keys = tilemap.solid if solid is None else solid
    one_way_keys = tilemap.one_way if one_way is None else one_way
    collidable = solid_keys | one_way_keys
    count = sum(key in collidable for row in rows for key in row)
    count += sum(
        len(t.native.shapes)
        for t in world._terrain
        if t.tilemap is not tilemap and t.native is not None
    )
    if count > 4096:
        raise PhysicsError("A stage supports at most 4096 collidable tile cells")
    native = pymunk.Body(body_type=pymunk.Body.STATIC)
    native.position = (tilemap.x, tilemap.y) if position is None else position
    w, h = tilemap.tile_size
    shapes: list[pymunk.Shape] = []
    for row, line in enumerate(rows):
        for col, key in enumerate(line):
            if key not in collidable:
                continue
            shape: pymunk.Shape
            if key in one_way_keys:
                shape = pymunk.Segment(native, (col * w, -row * h), ((col + 1) * w, -row * h), 0)
                shape.collision_type = _ONE_WAY
                # Only actual neighbors suppress an internal seam; gaps keep their edges.
                before = col - 1 if col and line[col - 1] in one_way_keys else col
                after = (
                    col + 2 if col + 1 < len(line) and line[col + 1] in one_way_keys else col + 1
                )
                shape.set_neighbors((before * w, -row * h), (after * w, -row * h))
            else:
                shape = pymunk.Poly(
                    native,
                    [
                        (col * w, -row * h),
                        ((col + 1) * w, -row * h),
                        ((col + 1) * w, -(row + 1) * h),
                        (col * w, -(row + 1) * h),
                    ],
                )
            shape.friction = 0.7 if world._stage._legacy_physics else 0
            shapes.append(shape)
    _space(world).add(native, *shapes)
    _remove_terrain(world, tilemap)
    world._terrain.append(_TileBody(tilemap, native))


def _travel_speed(body: Body, dt: float, requests: tuple[_Request | None, ...]) -> float:
    """Conservatively include linear/angular travel and currently applied acceleration."""
    from ._operations import _ForceRun, _TorqueRun

    native = _native(body)
    definition = body.shape
    radius = (
        hypot(definition.width, definition.height) / 2
        if isinstance(definition, Box)
        else definition.radius
    ) * body._actor.scale
    speed = hypot(*native.velocity)
    # A rotating projectile is a centered circle, so spin adds no swept reach.
    if not body._projectile:
        speed += abs(float(native.angular_velocity)) * radius
    if body.body_type is not BodyType.DYNAMIC:
        return speed
    force = hypot(*native.force)
    torque = abs(float(native.torque))
    for request in requests:
        if isinstance(request, _ForceRun) and request.body is body:
            magnitude = hypot(*request.vector)
            force += magnitude
            if request.point is not None:
                center = native.local_to_world(native.center_of_gravity)
                torque += magnitude * (
                    hypot(request.point[0] - center.x, request.point[1] - center.y) + speed * dt
                )
        elif isinstance(request, _TorqueRun) and request.body is body:
            torque += abs(request.amount)
    acceleration = hypot(*body._world.gravity) + force / float(native.mass)
    acceleration += torque / float(native.moment) * radius
    return speed + acceleration * dt


def _substeps(world: Physics, dt: float, requests: tuple[_Request | None, ...]) -> int:
    """Keep relative travel below a quarter of the smallest moving collider dimension.

    Derive the count locally for solid terrain, one-way platforms and connections.
    Reject unsafe counts rather than silently capping them or stepping unboundedly.
    """
    from ._connections import _steps as connection_steps

    base = connection_steps(world, dt)
    other_constraints = (
        bool(world._connections)
        or any(t.tilemap.one_way for t in world._terrain)
        or any(_one_way(body._actor) or body._boundary_native is not None for body in world._bodies)
    )
    solid_sizes = [
        min(t.tilemap.tile_size)
        for t in world._terrain
        if t.native is not None
        and t.tilemap.solid
        and any(shape.collision_type != _ONE_WAY for shape in t.native.shapes)
    ]
    if not other_constraints and not solid_sizes:
        return 4
    extent, speed = inf, 0.0
    for body in world._bodies:
        if body.body_type is BodyType.STATIC:
            continue
        if body._projectile and not other_constraints:
            continue
        speed = max(speed, _travel_speed(body, dt, requests))
        if body.body_type is BodyType.DYNAMIC:
            shape = body.shape
            size = min(shape.width, shape.height) if isinstance(shape, Box) else 2 * shape.radius
            extent = min(extent, size * body._actor.scale)
    if extent == inf:
        return base
    if solid_sizes:
        extent = min(extent, min(solid_sizes))
    required = dt * (2 * speed) / (extent / 4)
    if not isfinite(required) or required > 1024:
        raise PhysicsError(
            "Physical motion requires more than 1024 physics substeps; "
            "reduce speed/force, enlarge the collider, or increase Stage(tick_rate=...)."
        )
    return max(base, ceil(required))


def _decay(body: Body, drag: Point, dt: float) -> None:
    native = _native(body)
    vx, vy = native.velocity
    dx, dy = drag
    native.velocity = (
        max(0, vx - dx * dt) if vx > 0 else min(0, vx + dx * dt),
        max(0, vy - dy * dt) if vy > 0 else min(0, vy + dy * dt),
    )


def _has_contact_drag(world: Physics) -> bool:
    """Derive whether this integration needs an extra solver-contact traversal."""
    if any(rule.drag not in (None, (0, 0)) for rule in world._contact_rules.values()):
        return True
    if any(
        rule.drag not in (None, (0, 0))
        for body in world._bodies
        for rule in body._actor.contact_with.values()
    ):
        return True
    return any(
        rule.drag not in (None, (0, 0))
        for terrain in world._terrain
        for rules in terrain.tilemap.contact_with.values()
        for rule in rules.values()
    )


def _apply_contact_drag(world: Physics, dt: float, owners: dict[pymunk.Body, CastTarget]) -> None:
    """Apply the largest per-axis rate across accepted current solver contacts."""
    from ._collisions import _MAX_CONTACTS
    from ._combat import _contact_config
    from ._containment import _BOUNDARY
    from .contacts import _resolve_contact

    count = 0
    for body in world._bodies:
        if body.body_type is not BodyType.DYNAMIC or body.sensor:
            continue
        shape = next(iter(_native(body).shapes))
        mine = _contact_config(world, shape, owners)
        dx, dy = 0.0, 0.0
        for other, _, _ in _contacts(body, owners):
            count += 1
            if count > _MAX_CONTACTS:
                raise PhysicsError("Contact drag exceeded the 8192-contact limit")
            if other.collision_type == _BOUNDARY:
                continue
            theirs = _contact_config(world, other, owners)
            _, _, drag = _resolve_contact(
                world._contact_rules, mine[0], theirs[0], mine[2], theirs[2]
            )
            if drag is not None:
                dx, dy = max(dx, drag[0]), max(dy, drag[1])
        if dx or dy:
            _decay(body, (dx, dy), dt)


def _integrate(stage: Stage, dt: float) -> tuple[_Impact, ...]:
    from ._combat import _step_native
    from ._operations import _ForceRun, _Glide, _TorqueRun
    from ._scripts import _fibers
    from .motion import _ease

    world = stage._physics
    if world is None:
        return ()
    _sync_shapes(stage)
    requests = tuple(f.waiting for root in tuple(stage._actions) for f in _fibers(root))
    for request in requests:
        if not isinstance(request, _Glide) or not isinstance(request.actor._transform, Body):
            continue
        native = _native(request.actor._transform)
        t = (
            1
            if not request.seconds
            else min(1, max(0, (stage.time + dt - request.started) / request.seconds))
        )
        t = _ease(t, request.easing)
        vx, vy = native.velocity
        if request.x is not None:
            start, end = request.x
            vx = ((1 - t) * start + t * end - request.actor.x) / dt
        if request.y is not None:
            start, end = request.y
            vy = ((1 - t) * start + t * end - request.actor.y) / dt
        native.velocity = (vx, vy)
    # Adapt native precision without changing the simulation clock or action deadlines.
    count = _substeps(world, dt, requests)
    substep = dt / count
    from ._collisions import _Episode

    impacts: list[_Impact] = []
    seen: set[_Episode] = set()
    projectiles = any(body._projectile for body in world._bodies)
    projectile_geometry: dict[Body, tuple[tuple[Point, ...], float]] = {}
    # Physics substeps run without user callbacks. These settings can change
    # between ticks, so select the affected bodies for this integration only.
    dragged = [
        body
        for body in world._bodies
        if body._drag != (0, 0) and body.body_type is BodyType.DYNAMIC
    ]
    bounded = [body for body in world._bodies if body._actor._movement_bounds is not None]
    from ._casts import _owners

    drag_owners = _owners(world) if _has_contact_drag(world) else None
    for index in range(count):
        starts = {body: body._actor.position for body in world._bodies} if projectiles else {}
        start = stage.time + index * substep
        for request in requests:
            if not isinstance(request, (_ForceRun, _TorqueRun)):
                continue
            weight = (
                max(
                    0,
                    min(start + substep, request.started + request.seconds)
                    - max(start, request.started),
                )
                / substep
            )
            if not weight:
                continue
            native = _native(request.body)
            if isinstance(request, _ForceRun):
                point = (
                    native.local_to_world(native.center_of_gravity)
                    if request.point is None
                    else request.point
                )
                native.apply_force_at_world_point(
                    (request.vector[0] * weight, request.vector[1] * weight), point
                )
            else:
                native.torque -= request.amount * weight
        for body in dragged:
            _decay(body, body._drag, substep)
        _step_native(world, substep)
        if drag_owners is not None:
            _apply_contact_drag(world, substep, drag_owners)
        from ._containment import _enforce

        for body in bounded:
            _enforce(body._actor, stepping=True)
        from ._collisions import _sample as sample_contacts
        from ._projectiles import _hits

        swept = _hits(world, starts, projectile_geometry) if starts else ()
        impacts.extend(sample_contacts(stage, swept, seen, index))
        if world._connections:
            for body in world._bodies:
                native = _native(body)
                if not all(
                    isfinite(v)
                    for v in (
                        *native.position,
                        *native.velocity,
                        native.angle,
                        native.angular_velocity,
                    )
                ):
                    raise PhysicsError(
                        "Physical connection motion became nonfinite; reduce the workload"
                    )

    return tuple(impacts)
