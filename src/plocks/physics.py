"""Optional rigid bodies in logical pixels, seconds, and game mass units."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from enum import Enum
from math import degrees, inf, radians
from typing import TYPE_CHECKING, Self
from warnings import warn

from .actions import Action
from .contacts import Contact, _contact_key
from .errors import PhysicsError
from .geometry import Point, _number, _point, _positive
from .queries import CastHit, CastIgnore

if TYPE_CHECKING:
    import pymunk

    from ._commands import Actor
    from ._physics import _TileBody
    from .connections import Connection, Hinge, Rope, Spring
    from .imaging import ImageSource
    from .puppets import Puppet
    from .rigging import Pose
    from .sprites import Sprite
    from .stage import Stage
    from .tiling import TileMap


class BodyType(Enum):
    """Dynamic bodies respond to forces; kinematic bodies move platforms; static bodies stay put."""

    DYNAMIC = "dynamic"
    STATIC = "static"
    KINEMATIC = "kinematic"
    NONE = "none"


def _body_role(body_type: BodyType | None, projectile: bool) -> BodyType | None:
    if not isinstance(projectile, bool):
        raise TypeError("projectile must be bool")
    if body_type is None:
        return BodyType.KINEMATIC if projectile else None
    if not isinstance(body_type, BodyType):
        raise TypeError("Use a BodyType value")
    if projectile and body_type is not BodyType.KINEMATIC:
        raise PhysicsError("Projectile mode requires a kinematic body")
    return body_type


def _role_for(actor: Actor, stage: Stage | None) -> BodyType:
    """Resolve an omitted role for the current authoring mode."""
    if actor._requested_body_type is not None:
        return actor._requested_body_type
    if stage is not None and stage._legacy_physics is not None:
        return BodyType.DYNAMIC
    return BodyType.NONE


@dataclass(frozen=True, slots=True)
class Box:
    """Fixed actor-local collision box, in unscaled pixels, centered at center."""

    width: float
    height: float
    center: Point = (0, 0)

    def __post_init__(self) -> None:
        _positive(self.width, "width")
        _positive(self.height, "height")
        object.__setattr__(self, "center", _point(self.center, "center"))


@dataclass(frozen=True, slots=True)
class Circle:
    """Fixed actor-local collision circle; image transparency is irrelevant."""

    radius: float
    center: Point = (0, 0)

    def __post_init__(self) -> None:
        _positive(self.radius, "radius")
        object.__setattr__(self, "center", _point(self.center, "center"))


def _check_projectile_spin(shape: Box | Circle) -> None:
    if not isinstance(shape, Circle) or shape.center != (0, 0):
        raise PhysicsError("A spinning projectile requires a centered Circle collider")


class Physics:
    """The lazily acquired native world belonging to one Stage. Access through stage.physics.

    Worlds with solid tiles, one-way platforms, connections or containment adapt
    native precision to motion and collider size without changing simulation time.
    PhysicsError stops execution if the estimated safe stepping would require more
    than 1024 native substeps per tick. Reduce speed/force, enlarge very small
    colliders or tiles, or increase the stage's tick_rate for that workload. This
    bounded sampling does not guarantee continuous collision detection.
    """

    __slots__ = ("_bodies", "_connections", "_contact_rules", "_space", "_stage", "_terrain")

    def __init__(self, stage: Stage) -> None:
        try:
            import pymunk
        except ImportError as error:
            raise PhysicsError(
                "Pymunk is missing: reinstall plocks with its dependencies"
            ) from error
        self._stage = stage
        self._space: pymunk.Space | None = pymunk.Space(threaded=False)
        self._bodies: list[Body] = []
        self._connections: list[Connection] = []
        self._contact_rules: dict[tuple[str, str], Contact] = {}
        self._terrain: list[_TileBody] = []
        self._space.gravity = (0, -900)
        self._space.collision_bias = 0
        from ._physics import _ONE_WAY, _begin_one_way

        self._space.add_collision_handler(_ONE_WAY, 0).begin = _begin_one_way
        from ._combat import _install_filter

        _install_filter(self)

    def contact(
        self,
        first: str,
        second: str,
        *,
        friction: float | None = None,
        bounce: float | None = None,
        drag: Point | None = None,
    ) -> None:
        """Replace a shared symmetric contact rule; '*' matches any group."""
        from ._combat import _wake
        from ._physics import _space

        key = _contact_key(first, second)
        rule = Contact(friction, bounce, drag)
        _space(self)
        self._contact_rules[key] = rule
        _wake(self)

    def clear_contact(self, first: str, second: str) -> None:
        """Remove a shared rule, allowing less-specific properties to apply again."""
        from ._combat import _wake
        from ._physics import _space

        key = _contact_key(first, second)
        _space(self)
        if self._contact_rules.pop(key, None) is not None:
            _wake(self)

    def raycast(self, start: Point, end: Point, *, ignore: CastIgnore = None) -> CastHit | None:
        """Nearest thin-line hit in world coordinates, or None; sensors are skipped.

        ignore accepts objects or a pure predicate (True skips). Filters affect
        this query only. A ray starting inside hits at distance zero. Ties follow
        stage insertion/cell order. No physics step or game mutation is performed.
        """
        from ._casts import _cast

        return _cast(self, None, start, end, 90, 1, ignore)

    def shape_cast(
        self,
        shape: Box | Circle,
        *,
        start: Point,
        end: Point,
        direction: float = 90,
        scale: float = 1,
        ignore: CastIgnore = None,
    ) -> CastHit | None:
        """Sweep a local Box/Circle at fixed orientation over the entire world path.

        direction rotates the shape, not the path; scale is positive. Returns
        the first blocking hit or None. Sensors are skipped; one-way surfaces
        block downward crossing from above. Ignore predicates must not mutate
        the world. Geometry and results are query-local; nothing is moved.
        """
        from ._casts import _cast

        if not isinstance(shape, (Box, Circle)):
            raise TypeError("Use a Box or Circle")
        return _cast(self, shape, start, end, direction, scale, ignore)

    def rope(
        self,
        a: Actor | Point,
        b: Actor | Point,
        *,
        length: float | None = None,
        anchor_a: Point = (0, 0),
        anchor_b: Point = (0, 0),
        collide: bool = False,
    ) -> Rope:
        """Attach a maximum-distance rope; endpoints are actors or fixed world points.

        Actor anchors are unscaled local pixels. Omitted length captures current
        separation. At least one actor must be dynamic in this world. The returned
        rope is already connected; disconnect() releases it. Do not stage.add it.
        """
        from ._connections import _rope

        return _rope(
            self, a, b, length=length, anchor_a=anchor_a, anchor_b=anchor_b, collide=collide
        )

    def hinge(
        self,
        a: Actor | Point,
        b: Actor | Point,
        *,
        anchor_a: Point = (0, 0),
        anchor_b: Point = (0, 0),
        limits: tuple[float, float] | None = None,
        collide: bool = False,
    ) -> Hinge:
        """Connect local pivots; optional clockwise degree limits are relative to now.

        Limits include zero. Actor anchors are unscaled local pixels; Points are
        fixed world anchors. Attach actors first, aligning pivots before stepping.
        Removing an endpoint releases its connections. Call hinge.motor to drive.
        """
        from ._connections import _hinge

        return _hinge(
            self, a, b, anchor_a=anchor_a, anchor_b=anchor_b, limits=limits, collide=collide
        )

    def spring(
        self,
        a: Actor | Point,
        b: Actor | Point,
        *,
        rest_length: float | None = None,
        stiffness: float = 100,
        damping: float = 10,
        anchor_a: Point = (0, 0),
        anchor_b: Point = (0, 0),
        collide: bool = False,
    ) -> Spring:
        """Attach a damped spring; omitted rest_length captures current separation.

        Length is world pixels, stiffness positive mass/second squared, damping
        nonnegative mass/second. Large stiffness may exceed bounded stepping and
        raise PhysicsError. Use disconnect() to release; do not stage.add it.
        """
        from ._connections import _spring

        return _spring(
            self,
            a,
            b,
            rest_length=rest_length,
            stiffness=stiffness,
            damping=damping,
            anchor_a=anchor_a,
            anchor_b=anchor_b,
            collide=collide,
        )

    @property
    def gravity(self) -> Point:
        """World acceleration in pixels/second squared; default (0, -900)."""
        from ._physics import _space

        value = _space(self).gravity
        return float(value.x), float(value.y)

    @gravity.setter
    def gravity(self, value: Point) -> None:
        from ._physics import _space

        _space(self).gravity = _point(value, "gravity")


class Body:
    """One physical attachment, obtained through actor.body. Removal invalidates it.

    Re-adding the actor creates a new body with default velocity, shape and material.
    Dynamic movement uses velocity, impulses and forces. Kinematic movement may glide.
    """

    __slots__ = (
        "_actor",
        "_auto_shape",
        "_body_group",
        "_boundary_native",
        "_collides_with",
        "_drag",
        "_native",
        "_projectile",
        "_shape",
        "_world",
    )
    _actor: Sprite | Puppet
    _world: Physics
    _native: pymunk.Body | None
    _shape: Box | Circle
    _boundary_native: pymunk.Body | None
    _auto_shape: bool
    _drag: Point
    _body_group: str
    _collides_with: frozenset[str] | None
    _projectile: bool

    def __new__(cls) -> Self:
        """Bodies are created by stage membership; use actor.body."""
        raise TypeError("Bodies are created by a physics-enabled stage; use actor.body")

    @property
    def body_type(self) -> BodyType:
        """Attachment role; change actor.body_type only while detached."""
        native = _native(self)
        return {0: BodyType.DYNAMIC, 1: BodyType.KINEMATIC, 2: BodyType.STATIC}[native.body_type]

    @property
    def drag(self) -> Point:
        """Per-axis deceleration in pixels/second²; defaults to (0, 0).

        Drag continuously slows dynamic bodies, including in the air. Values must
        be finite and nonnegative. Removing the actor invalidates this body.
        """
        _native(self)
        return self._drag

    @drag.setter
    def drag(self, value: Point) -> None:
        x, y = _point(value, "drag")
        if x < 0 or y < 0:
            raise ValueError("Drag must be nonnegative")
        _native(self)
        self._drag = (x, y)

    @property
    def velocity(self) -> Point:
        """World pixels per second. Static bodies reject velocity assignment."""
        v = _native(self).velocity
        return float(v.x), float(v.y)

    @velocity.setter
    def velocity(self, value: Point) -> None:
        value = _point(value, "velocity")
        native = _native(self)
        if self.body_type is BodyType.STATIC:
            raise PhysicsError("Static bodies cannot have velocity")
        from ._scripts import _conflicts

        _conflicts(self._actor, True, True)
        native.velocity = value
        native.activate()

    def travel_along(self, *, speed: float, direction: float | None = None) -> None:
        """Set world velocity from pixels/second and clockwise degrees from up.

        Defaults to the actor's current direction. Speed is finite/nonnegative;
        zero stops linear motion. Sets both velocity components once; later turns
        do not steer it. Static/detached bodies reject the change. Use velocity
        directly when a platformer must preserve its vertical falling speed.
        """
        from .geometry import _rotate

        _native(self)
        speed = _number(speed, "speed", minimum=0)
        heading = self._actor.direction if direction is None else _number(direction, "direction")
        self.velocity = _rotate((speed, 0), heading)

    def walk(self, *, speed: float) -> None:
        """Set signed horizontal pixels/second now, preserving jumping/falling speed.

        Zero stops sideways motion. Cancels x writers only; does not turn the
        actor. Static or removed bodies raise PhysicsError.
        """
        from ._combat import _walk

        _walk(self, speed)

    def jump(self, *, height: float) -> bool:
        """Launch upward if grounded; return whether a jump started.

        Height is positive ballistic rise in pixels under unchanged downward
        vertical gravity. Drag, moving ground and contacts affect actual rise.
        Preserves horizontal speed; dynamic bodies only. No double jump.
        """
        from ._combat import _jump

        return _jump(self, height)

    def shape_cast(
        self,
        *,
        distance: float,
        direction: float | None = None,
        ignore: CastIgnore = None,
    ) -> CastHit | None:
        """Sweep this body's current shape ahead without moving; self is ignored.

        Distance is nonnegative world pixels. Direction defaults to actor facing,
        independently of velocity. The collider keeps its current orientation.
        Returns the nearest hit or None. Sensors are skipped; filtering is query-only.
        """
        from ._casts import _body_cast

        return _body_cast(self, distance, direction, ignore)

    def can_travel(
        self,
        *,
        distance: float,
        direction: float | None = None,
        ignore: CastIgnore = None,
    ) -> bool:
        """Whether a full forward shape sweep is clear; does not check ground ahead.

        Uses shape_cast's rules. This is a snapshot, not a movement reservation.
        Existing velocity/collision rules remain unchanged by the check.
        """
        return self.shape_cast(distance=distance, direction=direction, ignore=ignore) is None

    def ground_ahead(
        self,
        *,
        distance: float,
        max_drop: float = 4,
        direction: float | None = None,
    ) -> bool:
        """Check for a supporting surface just ahead of this body's collider.

        Look distance world pixels beyond its leading edge and up to max_drop
        pixels below its feet. The horizontal component of direction chooses
        the side; by default use the actor's facing. Vertical headings return
        False. The probe looks straight down in world coordinates.

        Solid surfaces and one-way platforms from above can count. Sensors and
        excluded collision groups are skipped. This checks one spot without
        moving anything. Distances must be finite and nonnegative.
        """
        from ._casts import _ground_ahead

        return _ground_ahead(self, distance, max_drop, direction)

    @property
    def body_group(self) -> str:
        """Current physical group; configure body_group in the actor constructor."""
        _native(self)
        return self._body_group

    @property
    def collision_group(self) -> str:
        """Deprecated alias for body_group."""
        warn("collision_group is deprecated; use body_group", DeprecationWarning, stacklevel=2)
        return self.body_group

    @collision_group.setter
    def collision_group(self, value: str) -> None:
        warn(
            "collision_group is deprecated; set body_group in the Sprite or Puppet constructor",
            DeprecationWarning,
            stacklevel=2,
        )
        from ._combat import _group, _wake

        value = _group(value)
        _native(self)
        self._body_group = value
        _wake(self._world)

    @property
    def collides_with(self) -> frozenset[str] | None:
        """Accepted group names; None accepts all. Both bodies must accept the pair.

        Set collides_with in the actor constructor. This affects physical contacts,
        body casts and projectile hits; visual touching/on_touch are unchanged.
        """
        _native(self)
        return self._collides_with

    @collides_with.setter
    def collides_with(self, value: Iterable[str] | None) -> None:
        warn(
            "Set collides_with in the Sprite or Puppet constructor",
            DeprecationWarning,
            stacklevel=2,
        )
        from ._combat import _group, _wake

        if isinstance(value, str):
            raise TypeError("collides_with needs a collection of names, not one string")
        groups = None if value is None else frozenset(_group(name) for name in value)
        _native(self)
        self._collides_with = groups
        _wake(self._world)

    @property
    def projectile(self) -> bool:
        """Whether this body uses swept hits. Set projectile=True in the actor constructor.

        Enabling also enables sensor mode. A blocking impact stops the bullet;
        sensor crossings notify without stopping. Both use on_collision. Your callback
        chooses damage/removal. Disabling leaves sensor mode enabled. Only a centered
        Circle collider can spin. Projectile bodies cannot have physical links.
        """
        _native(self)
        return self._projectile

    @projectile.setter
    def projectile(self, value: bool) -> None:
        warn("Set projectile in the Sprite or Puppet constructor", DeprecationWarning, stacklevel=2)
        if not isinstance(value, bool):
            raise TypeError("projectile must be bool")
        _native(self)
        if value:
            if self.body_type is not BodyType.KINEMATIC:
                raise PhysicsError("Projectile mode requires a kinematic body")
            if self.angular_velocity:
                _check_projectile_spin(self._shape)
            if any(
                self._actor is end for link in self._world._connections for end in link._endpoints
            ):
                raise PhysicsError("Projectile bodies cannot have physical connections")
            self.sensor = True
        self._projectile = value

    @property
    def angular_velocity(self) -> float:
        """Clockwise degrees per second; independent of visual rotation_style."""
        return -degrees(_native(self).angular_velocity)

    @angular_velocity.setter
    def angular_velocity(self, value: float) -> None:
        value = _number(value, "angular_velocity")
        native = _native(self)
        if self._projectile and value:
            _check_projectile_spin(self._shape)
        if self.body_type is BodyType.STATIC or self.rotation_locked:
            raise PhysicsError("Angular velocity requires an unlocked moving body")
        from ._physics import _one_way

        if value and _one_way(self._actor):
            raise PhysicsError("One-way platforms must stay horizontal")
        native.angular_velocity = -radians(value)
        native.activate()

    @property
    def mass(self) -> float:
        """Positive game mass units on a dynamic body; default 1."""
        return float(_native(self).mass)

    @mass.setter
    def mass(self, value: float) -> None:
        value = _positive(value, "mass")
        native = _dynamic(self)
        from ._physics import _moment

        moment = inf if self.rotation_locked else _moment(self._shape, self._actor.scale, value)
        native.mass = value
        native.moment = moment
        native.activate()

    @property
    def sensor(self) -> bool:
        """Detect overlap without blocking. Gravity still applies; default False.

        Sensors cannot support grounded actors. Configure a static/kinematic role
        for stationary pickups. Removing/re-adding creates a default body.
        """
        return bool(next(iter(_native(self).shapes)).sensor)

    @sensor.setter
    def sensor(self, value: bool) -> None:
        if not isinstance(value, bool):
            raise TypeError("sensor must be bool")
        from ._physics import _one_way

        native = _native(self)
        if not value and self._projectile:
            raise PhysicsError("Projectile bodies must remain sensors")
        if value and _one_way(self._actor):
            raise PhysicsError("A one-way platform cannot be a sensor")
        for shape in native.shapes:
            shape.sensor = value
        native.activate()

    @property
    def friction(self) -> float:
        """Deprecated base friction coefficient; use Contact(friction=...)."""
        warn(
            "body.friction is deprecated; use Contact(friction=...)",
            DeprecationWarning,
            stacklevel=2,
        )
        return float(next(iter(_native(self).shapes)).friction)

    @friction.setter
    def friction(self, value: float) -> None:
        warn(
            "body.friction is deprecated; use Contact(friction=...)",
            DeprecationWarning,
            stacklevel=2,
        )
        value = _number(value, "friction", minimum=0)
        for shape in _native(self).shapes:
            shape.friction = value

    @property
    def bounce(self) -> float:
        """Deprecated base elasticity; use Contact(bounce=...)."""
        warn("body.bounce is deprecated; use Contact(bounce=...)", DeprecationWarning, stacklevel=2)
        return float(next(iter(_native(self).shapes)).elasticity)

    @bounce.setter
    def bounce(self, value: float) -> None:
        warn("body.bounce is deprecated; use Contact(bounce=...)", DeprecationWarning, stacklevel=2)
        value = _number(value, "bounce", minimum=0)
        if value > 1:
            raise ValueError("bounce must be at most 1")
        for shape in _native(self).shapes:
            shape.elasticity = value

    @property
    def rotation_locked(self) -> bool:
        """Whether dynamic rotation is constrained using infinite native inertia."""
        return _native(self).moment == inf and self.body_type is BodyType.DYNAMIC

    @rotation_locked.setter
    def rotation_locked(self, value: bool) -> None:
        if not isinstance(value, bool):
            raise TypeError("rotation_locked must be bool")
        native = _dynamic(self)
        from ._connections import _check_rotation
        from ._physics import _moment

        _check_rotation(self, value)
        native.moment = inf if value else _moment(self._shape, self._actor.scale, native.mass)
        if value:
            native.angular_velocity = 0
        native.activate()

    @property
    def shape(self) -> Box | Circle:
        """Currently applied unscaled collider. Assigning selects a fixed shape.

        One-way platforms require Box and collide along its top edge only.
        """
        _native(self)
        return self._shape

    @shape.setter
    def shape(self, value: Box | Circle) -> None:
        if not isinstance(value, (Box, Circle)):
            raise TypeError("Use a Box or Circle")
        from ._physics import _replace_shape

        _replace_shape(self, value, self._actor.scale)
        self._auto_shape = False

    @property
    def auto_shape(self) -> bool:
        """Whether this body follows its actor's current image or assembled pose."""
        _native(self)
        return self._auto_shape

    def use_actor_shape(self) -> None:
        """Immediately fit the actor and resume automatic sizing; preserve physics settings."""
        from ._physics import _default_shape, _replace_shape

        _replace_shape(self, _default_shape(self._actor), self._actor.scale)
        self._auto_shape = True

    def can_fit_shape(self, shape: Box | Circle) -> bool:
        """Test a local shape here without mutation; sensors/self and edge contact are ignored.

        Uses current position, physical direction and scale. This is a snapshot,
        not a reservation. Detached bodies raise PhysicsError.
        """
        from ._physics import _can_fit

        if not isinstance(shape, (Box, Circle)):
            raise TypeError("Use a Box or Circle")
        return _can_fit(self, shape)

    def can_fit_image(self, image: ImageSource) -> bool:
        """Check room for a Sprite image, including padding and anchor; do not display it."""
        from ._physics import _image_shape
        from .imaging import _image
        from .sprites import Sprite

        _native(self)
        if not isinstance(self._actor, Sprite):
            raise PhysicsError("can_fit_image requires a Sprite body; use can_fit_pose")
        return self.can_fit_shape(_image_shape(_image(image)))

    def can_fit_pose(self, pose: Pose) -> bool:
        """Check room for a Puppet pose using its current parts and exact skeleton."""
        from ._physics import _default_shape
        from .puppets import Puppet

        _native(self)
        if not isinstance(self._actor, Puppet):
            raise PhysicsError("can_fit_pose requires a Puppet body; use can_fit_image")
        if pose.skeleton is not self._actor.skeleton:
            raise ValueError("Pose belongs to another skeleton")
        return self.can_fit_shape(_default_shape(self._actor, pose=pose))

    @property
    def grounded(self) -> bool:
        """Current supporting contact against gravity, excluding separating/stale contacts."""
        from ._physics import _grounded

        return _grounded(self)

    def touching(self, other: Body | TileMap) -> bool:
        """Test current solver contacts; sensors/non-solver pairs are excluded.

        actor.touching checks visual overlap. on_collision also reports exact sensor
        and kinematic/static contact, which may have no solver response.
        """
        from ._physics import _touching

        return _touching(self, other)

    def impulse(
        self, *, x: float = 0, y: float = 0, at: Point | None = None, after: Action | None = None
    ) -> Action:
        """Schedule a one-time world impulse in mass*pixels/second; at is a world point."""
        from ._commands import _Impulse, _schedule

        _dynamic(self)
        return _schedule(self._actor, _Impulse(self, x, y, at), after=after)

    def force(
        self,
        *,
        x: float = 0,
        y: float = 0,
        seconds: float | None = None,
        at: Point | None = None,
        after: Action | None = None,
    ) -> Action:
        """Apply world force over simulated seconds; omit seconds for one fixed step."""
        from ._commands import _Force, _schedule

        _dynamic(self)
        return _schedule(self._actor, _Force(self, x, y, seconds, at), after=after)

    def torque(
        self, amount: float, *, seconds: float | None = None, after: Action | None = None
    ) -> Action:
        """Apply clockwise torque in mass*pixels²/second², for one step or a duration."""
        from ._commands import _schedule, _Torque

        _dynamic(self)
        return _schedule(self._actor, _Torque(self, amount, seconds), after=after)


def _native(body: Body) -> pymunk.Body:
    if body._native is None or body._world._space is None:
        raise PhysicsError("This body was removed; use the actor's current body after re-adding")
    return body._native


def _dynamic(body: Body) -> pymunk.Body:
    native = _native(body)
    if body.body_type is not BodyType.DYNAMIC:
        raise PhysicsError("Impulses, forces and mass require a dynamic body")
    return native
