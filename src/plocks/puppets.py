"""Articulated image actors with immutable skeletons and one current pose."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from types import MappingProxyType
from typing import TYPE_CHECKING, Generic, Self, TypeVar, cast, overload

from ._operations import _PoseRun, _sample_pose
from ._scripts import WhenBusy, _conflicts
from .actions import Action
from .audio import Sound
from .contacts import Contact, _actor_group, _contact_map
from .effects import Effect
from .events import Click, Collision, Event, GamepadPress, GamepadRelease
from .gamepads import Gamepad, GamepadButton
from .geometry import (
    Bounds,
    Color,
    Edge,
    Point,
    _integer,
    _number,
    _Placement,
    _point,
    _positive,
    _rotate,
)
from .imaging import Image, ImageSource, _image
from .messages import Message
from .motion import (
    Ease,
    RotationStyle,
    _body_direction,
    _body_position,
    _mirrored,
    _visual_direction,
)
from .physics import Body, BodyType, Box, Circle, _body_role, _role_for
from .queries import CastIgnore
from .rigging import HumanJoint, Pose, Skeleton, _pivots
from .state import _new_state, _State_co

if TYPE_CHECKING:
    from ._commands import Actor, _Say, _Think
    from ._operations import _BubbleRun, _EffectRun
    from .scripts import Script
    from .sprites import Sprite
    from .stage import Stage
    from .tiling import TileMap


_D = TypeVar("_D")
_Other = TypeVar("_Other", bound="Sprite | Puppet | TileMap")
_R = TypeVar("_R", bound="None | Action | Script[Puppet] | Script[Actor]")


class Puppet(Generic[_State_co]):  # noqa: UP046 -- default state type supports Python 3.12
    """An articulated image actor. Construct it, then add it with stage.add(puppet).

    Positions use logical pixels and the image anchor. Commands schedule Actions;
    property assignments apply immediately. Direction 90 faces right.

    Args:
        skeleton: The joints that connect the puppet's parts.
        parts: Images attached to joints, keyed by joint name.
        pose: Starting joint positions; omit to use the skeleton's rest pose.
        shape: Fixed Box or Circle in unscaled local pixels. Omit to fit the assembled parts and pose.
        projectile: Sweep for impacts during motion. Selects a kinematic body by default.
        body_group: Named physical group; defaults to 'default'.
        contact_with: Contact properties by other body group; '*' matches any group.
        collision_group: Deprecated alias for body_group.
        collides_with: One group name or a collection of names. Omit to allow all.
        body_type: Physical role; defaults to NONE for ordinary puppets.
        state: A dataclass type for this puppet's state, if needed.
    """

    __slots__ = (
        "_body_group",
        "_bubble",
        "_clone_source",
        "_collides_with",
        "_contact_with",
        "_effects",
        "_initial_shape",
        "_layer",
        "_movement_bounds",
        "_parts",
        "_pose",
        "_projectile",
        "_requested_body_type",
        "_rotation_style",
        "_scale",
        "_skeleton",
        "_stage",
        "_state",
        "_transform",
        "_visible",
    )

    @overload
    def __init__(
        self: Puppet[None],
        skeleton: Skeleton,
        *,
        parts: Mapping[str, ImageSource],
        pose: Pose | None = None,
        body_type: BodyType | None = None,
        shape: Box | Circle | None = None,
        projectile: bool = False,
        body_group: str | None = None,
        contact_with: Mapping[str, Contact] | None = None,
        collision_group: str | None = None,
        collides_with: str | Iterable[str] | None = None,
        state: None = None,
    ) -> None: ...
    @overload
    def __init__(
        self,
        skeleton: Skeleton,
        *,
        parts: Mapping[str, ImageSource],
        pose: Pose | None = None,
        body_type: BodyType | None = None,
        shape: Box | Circle | None = None,
        projectile: bool = False,
        body_group: str | None = None,
        contact_with: Mapping[str, Contact] | None = None,
        collision_group: str | None = None,
        collides_with: str | Iterable[str] | None = None,
        state: type[_State_co],
    ) -> None: ...
    def __init__(
        self,
        skeleton: Skeleton,
        *,
        parts: Mapping[str, ImageSource],
        pose: Pose | None = None,
        body_type: BodyType | None = None,
        shape: Box | Circle | None = None,
        projectile: bool = False,
        body_group: str | None = None,
        contact_with: Mapping[str, Contact] | None = None,
        collision_group: str | None = None,
        collides_with: str | Iterable[str] | None = None,
        state: type[object] | None = None,
    ) -> None:
        from ._combat import _groups

        body_type = _body_role(body_type, projectile)
        self._requested_body_type = body_type
        if shape is not None and not isinstance(shape, (Box, Circle)):
            raise TypeError("shape must be a Box, Circle, or None")
        self._initial_shape = shape
        self._projectile = projectile
        self._body_group = _actor_group(body_group, collision_group)
        self._contact_with = _contact_map(contact_with)
        self._collides_with = _groups(collides_with)
        self._state: _State_co = cast(_State_co, _new_state(state))
        if not parts or any(name not in skeleton.joints for name in parts):
            raise ValueError("Supply at least one image part on existing joints")
        self._skeleton = skeleton
        self._parts = {name: _image(source) for name, source in parts.items()}
        initial = skeleton.rest_pose() if pose is None else pose
        if initial.skeleton is not skeleton:
            raise ValueError("Pose belongs to another skeleton")
        self._pose: Pose | _PoseRun = initial
        self._transform: _Placement | Body = _Placement((0, 0), 90)
        self._scale = 1.0
        self._visible = True
        self._layer = 0
        self._movement_bounds: Bounds | None = None
        self._stage: Stage | None = None
        self._rotation_style = RotationStyle.ALL_AROUND
        self._clone_source: Sprite | Puppet | None = None
        self._bubble: _Say | _Think | _BubbleRun | None = None
        self._effects: dict[Effect, float | _EffectRun] = {}

    def remove(self) -> None:
        """Remove this actor from its stage; already detached actors do nothing.

        Cancels actions, clears bubbles and retires the physical body/connections.
        Clone registrations are removed too. Ordinary actor registrations retain
        the existing Stage.remove behavior. This works inside inherited handlers:
        use event.target.remove() to remove the receiving clone.
        """
        if self._stage is not None:
            self._stage.remove(self)

    @property
    def is_clone(self) -> bool:
        """Whether this actor was created by clone(); removal does not change it."""
        return self._clone_source is not None

    @property
    def clone_count(self) -> int:
        """Number of attached copies made directly from this actor; detached returns 0.

        Copies of a copy belong to that copy's count. Counts are derived from
        current stage membership, so removing a clone updates them immediately.
        """
        if self._stage is None:
            return 0
        from ._cloning import _count_clones

        return _count_clones(self._stage, self)

    def clone(self) -> Puppet[_State_co]:
        """Add an independent copy to the same stage and queue its clone-start event.

        The returned actor is already added: do not call stage.add(copy).
        Set copy.position or other properties directly after clone().

        Copy current transforms and appearance, shallow-copy dataclass state, and
        inherit actor-bound controls and handlers. Nested state values and immutable
        assets are shared. Running actions, bubbles and voices are not copied.
        Physics configuration is copied into a new body with zero initial velocity.
        Clone-start handlers run later, allowing position changes before they start.

        Raises StageError when detached, closed, or the stage's clone limit is reached.
        Custom actor subclasses must implement their own factory. State-copy failures
        retain their original exception. Removing a clone retires its registrations.
        """
        from ._cloning import _clone

        return cast("Puppet[_State_co]", _clone(self))

    @overload
    def on_clone_start(
        self, work: Callable[[Event[Self, None]], _R]
    ) -> Callable[[Event[Self, None]], _R]: ...
    @overload
    def on_clone_start(self, work: Script[Puppet] | Script[Actor]) -> None: ...
    def on_clone_start(self, work: object) -> object:
        """Run on a new clone at its next script phase.

        event.source is its prototype; event.target is the newly attached clone.
        """
        from .stage import _attached

        return _attached(self)._on_actor_clone(self, work)

    def on_clone_end(
        self, callback: Callable[[Event[Self, None]], None]
    ) -> Callable[[Event[Self, None]], None]:
        """Run synchronously after an inherited clone has been removed.

        event.source is its prototype and event.target is the detached clone.
        Counts already reflect removal. Return None; no Script/Action on the
        detached receiver. Stage closure emits no end callbacks.
        """
        from ._cloning import _register_end

        _register_end(self, callback)
        return callback

    @property
    def state(self) -> _State_co:
        """This owner's dataclass instance, or None when state was not supplied.

        The association is read-only; its fields follow ordinary Python behavior.
        Constructors create an instance; clone() shallow-copies its current values.
        Values survive removal and closure.
        """
        return self._state

    @property
    def skeleton(self) -> Skeleton:
        """Immutable topology; poses must reference this exact instance."""
        return self._skeleton

    @property
    def parts(self) -> Mapping[str, Image]:
        """Read-only image attachments in painting order; keys remain fixed."""
        return MappingProxyType(self._parts)

    @staticmethod
    def stick_figure(*, color: Color = "white", stroke_width: float = 4.0) -> Puppet[None]:
        """Create a human Puppet using generated capsule/disc images; no files needed."""
        return _stick_figure(color, stroke_width)

    @property
    def body(self) -> Body:
        """Current physical attachment; raises PhysicsError when nonphysical, detached, or disabled."""
        from .errors import PhysicsError

        if not isinstance(self._transform, Body):
            raise PhysicsError(
                "Choose a physical body_type and add this actor to a stage with physics available"
            )
        return self._transform

    @property
    def body_group(self) -> str:
        """Physical group name, including any legacy live-body override."""
        return self._transform.body_group if isinstance(self._transform, Body) else self._body_group

    @property
    def contact_with(self) -> Mapping[str, Contact]:
        """Immutable constructor contact rules addressed to other groups."""
        return self._contact_with

    @property
    def body_type(self) -> BodyType:
        """Configured role, always readable; change only while detached."""
        return (
            self._transform.body_type
            if isinstance(self._transform, Body)
            else _role_for(self, self._stage)
        )

    @body_type.setter
    def body_type(self, value: BodyType) -> None:
        from .errors import PhysicsError

        if not isinstance(value, BodyType):
            raise TypeError("Use a BodyType value")
        if self._stage is not None:
            raise PhysicsError("Change body_type only while detached")
        _body_role(value, self._projectile)
        self._requested_body_type = value

    @property
    def x(self) -> float:
        """Anchor x in world pixels; increasing x moves right."""
        return self.position[0]

    @x.setter
    def x(self, value: float) -> None:
        value = _number(value, "x")
        _conflicts(self, True, False)
        from .motion import _set_position

        _set_position(self, (value, self.y))

    @property
    def y(self) -> float:
        """Anchor y in world pixels; increasing y moves upward."""
        return self.position[1]

    @y.setter
    def y(self, value: float) -> None:
        value = _number(value, "y")
        _conflicts(self, False, True)
        from .motion import _set_position

        _set_position(self, (self.x, value))

    @property
    def position(self) -> Point:
        """The same coordinates as (x, y), measured at the image anchor."""
        return (
            self._transform.position
            if isinstance(self._transform, _Placement)
            else _body_position(self._transform)
        )

    @position.setter
    def position(self, value: Point) -> None:
        point = _point(value)
        _conflicts(self, True, True)
        from .motion import _set_position

        _set_position(self, point)

    @property
    def direction(self) -> float:
        """Clockwise degrees from up: 0 up, 90 right, 180 down, 270 left."""
        return (
            self._transform.direction
            if isinstance(self._transform, _Placement)
            else _body_direction(self._transform)
        )

    @direction.setter
    def direction(self, value: float) -> None:
        from .motion import _set_direction

        _set_direction(self, _number(value, "direction") % 360)

    @property
    def scale(self) -> float:
        """Positive uniform size multiplier; 1.0 is the source size."""
        return self._scale

    @scale.setter
    def scale(self, value: float) -> None:
        from .motion import _set_scale

        _set_scale(self, value, cancel=True)

    @property
    def visible(self) -> bool:
        """Whether the sprite is drawn; collision queries still include it."""
        return self._visible

    @visible.setter
    def visible(self, value: bool) -> None:
        self._visible = value

    @property
    def layer(self) -> int:
        """Drawing layer; higher numbers appear above lower numbers."""
        return self._layer

    @layer.setter
    def layer(self, value: int) -> None:
        self._layer = _integer(value, "layer")

    @property
    def pose(self) -> Pose:
        """Current complete pose; assigning a pose cancels its active pose writer."""
        if isinstance(self._pose, _PoseRun):
            assert self._stage is not None
            return _sample_pose(self._pose, self._stage.time)
        return self._pose

    @pose.setter
    def pose(self, value: Pose) -> None:
        if value.skeleton is not self.skeleton:
            raise ValueError("Pose belongs to another skeleton")
        from ._containment import _changed, _enforce
        from ._physics import _default_shape

        if isinstance(self._transform, Body):
            if self.body._auto_shape:
                _changed(self, definition=_default_shape(self, pose=value))
        else:
            _changed(self, pose=value)
        _conflicts(self, False, False, visual=True)
        previous = self._pose
        self._pose = value
        try:
            from ._physics import _sync_shape

            _sync_shape(self)
            _enforce(self)
        except BaseException:
            self._pose = previous
            raise

    @property
    def bounds(self) -> Bounds:
        """World AABB of all image corners, including transparent padding."""
        return _bounds(self, self.direction)

    def distance_to(self, other: Point | Sprite | Puppet) -> float:
        """Straight-line distance to a point or another actor's anchor, in pixels.

        This measures positions, not image-edge or physical-collider distance.
        It works without stage membership and does not move either actor.
        """
        from .geometry import distance
        from .puppets import Puppet
        from .sprites import Sprite

        return distance(
            self.position, other.position if isinstance(other, (Sprite, Puppet)) else other
        )

    def direction_to(self, other: Point | Sprite | Puppet) -> float:
        """Heading to a world point or actor anchor, in degrees clockwise from up.

        Returns 0 up, 90 right, 180 down, or 270 left, in the range [0, 360).
        Coincident anchors return this actor's current direction. Neither actor
        is changed; no stage membership is needed. Coordinates must be finite.
        Example: hero.body.travel_along(speed=120, direction=hero.direction_to(enemy)).
        """
        from .motion import _direction_to

        return _direction_to(self, other)

    def can_see(
        self,
        other: Sprite | Puppet,
        *,
        distance: float | None = None,
        ignore: CastIgnore = None,
    ) -> bool:
        """Whether the target anchor is in range with no intervening physics wall.

        Both actors must belong to the same open physics stage. Self is ignored;
        sensors are transparent. Hidden actors still count. No field of view,
        turning or movement. Omit distance for unlimited range, in world pixels.
        """
        from ._combat import _can_see

        return _can_see(self, other, distance, ignore)

    def touching(self, other: Sprite | Puppet | TileMap) -> bool:
        """Test AABB overlap, or solid tile overlap. Visibility does not affect it."""
        from .tiling import TileMap

        if isinstance(other, TileMap):
            return bool(other.tiles_touching(self.bounds, solid_only=True))
        return self.bounds.intersects(other.bounds)

    def keep_inside(self, bounds: Bounds | None) -> None:
        """Keep this actor inside fixed world bounds until disabled with None.

        Works with held controls, actions and physics without a drawing/update
        callback. Physics contains the collider; otherwise the transformed image
        bounds are used. Outward speed stops, while sliding and jumping continue.
        The rule survives removal and is copied by clone(). Camera movement does
        not move it. Raises ValueError if the actor cannot fit, or PhysicsError
        if initial correction would displace a connection or enter solid geometry.
        Example: hero.keep_inside(world.bounds).
        """
        from ._containment import _configure

        _configure(self, bounds)

    def touching_edge(self, bounds: Bounds | None = None) -> bool:
        """Whether this actor reaches or crosses a rectangle's sides; changes nothing.

        Omit bounds for the current camera-relative viewport (requires attachment).
        Explicit world Bounds also work detached. Uses the transformed image AABB,
        including padding; hidden actors count. Entirely outside actors still count.
        A corner or oversized actor can reach multiple sides. No physics response.
        """
        from ._edges import _which

        return bool(_which(self, bounds))

    @overload
    def on_edge(
        self,
        bounds: Bounds | None = None,
        *,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> Callable[
        [Callable[[Event[Self, frozenset[Edge]]], _R]],
        Callable[[Event[Self, frozenset[Edge]]], _R],
    ]: ...
    @overload
    def on_edge(
        self,
        bounds: Bounds | None,
        script: Script[Puppet] | Script[Actor],
        *,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> None: ...
    @overload
    def on_edge(
        self,
        bounds: Bounds | None = None,
        *,
        script: Script[Puppet] | Script[Actor],
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> None: ...
    def on_edge(
        self,
        bounds: Bounds | None = None,
        script: Script[Puppet] | Script[Actor] | None = None,
        *,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> object:
        """Bind a callback or Script when at least one new rectangle side is reached.

        event.data is frozenset[Edge], containing ALL currently reached sides, not
        just the new ones. source is Stage; target is this actor. Omitted bounds
        follow the viewport after camera updates; explicit Bounds stay fixed.
        Staying at an edge does not repeat. Leaving and returning can notify again.
        Requires stage membership. Pause freezes sampling; crossings completed
        between samples may be missed. No clamping, bounce or physical collision.
        """
        from ._edges import _bind

        return _bind(self, bounds, script, when_busy)

    @overload
    def on_collision(
        self,
        work: Callable[[Event[Self, Collision]], _R],
        *,
        groups: str | Iterable[str] | None = None,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> Callable[[Event[Self, Collision]], _R]: ...
    @overload
    def on_collision(
        self,
        work: Script[Puppet] | Script[Actor],
        *,
        groups: str | Iterable[str] | None = None,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> None: ...
    @overload
    def on_collision(
        self, *, groups: str | Iterable[str] | None = None, when_busy: WhenBusy = WhenBusy.IGNORE
    ) -> Callable[
        [Callable[[Event[Self, Collision]], _R]], Callable[[Event[Self, Collision]], _R]
    ]: ...
    def on_collision(
        self,
        work: object = None,
        *,
        groups: str | Iterable[str] | None = None,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> object:
        """Handle the beginning of physical shape contact; event.data is Collision.

        groups selects the other body or tile's actual named group. Pass one name
        or an iterable. Omit to receive all eligible contacts, including sensors;
        persistent contact does not repeat until separation. Physics controls the
        response. Projectile mode adds swept detection. on_touch stays visual.
        """
        from ._collisions import _bind

        return _bind(self, work, when_busy, groups)

    @overload
    def on_touch(
        self, other: _Other, *, when_busy: WhenBusy = WhenBusy.IGNORE
    ) -> Callable[[Callable[[Event[Self, _Other]], _R]], Callable[[Event[Self, _Other]], _R]]: ...
    @overload
    def on_touch(
        self,
        other: Sprite | Puppet | TileMap,
        script: Script[Puppet] | Script[Actor],
        *,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> None: ...
    def on_touch(
        self,
        other: Sprite | Puppet | TileMap,
        script: Script[Puppet] | Script[Actor] | None = None,
        *,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> object:
        """Bind a Script or callback(event) when AABB overlap begins.

        event.data is the other object; event.target is this receiver. Samples
        follow simulation steps, including hidden actors. Removal is not a leave
        event. Pause freezes sampling; fast between-tick crossings may be missed.
        """
        from ._touches import _bind

        return _bind(self, other, script, False, when_busy)

    @overload
    def on_touch_end(
        self, other: _Other, *, when_busy: WhenBusy = WhenBusy.IGNORE
    ) -> Callable[[Callable[[Event[Self, _Other]], _R]], Callable[[Event[Self, _Other]], _R]]: ...
    @overload
    def on_touch_end(
        self,
        other: Sprite | Puppet | TileMap,
        script: Script[Puppet] | Script[Actor],
        *,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> None: ...
    def on_touch_end(
        self,
        other: Sprite | Puppet | TileMap,
        script: Script[Puppet] | Script[Actor] | None = None,
        *,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> object:
        """Bind a Script or callback(event) when AABB overlap ends.

        event.data is the other object; event.target is this receiver. Samples
        follow simulation steps, including hidden actors. Removal is not a leave
        event. Pause freezes sampling; fast between-tick crossings may be missed.
        """
        from ._touches import _bind

        return _bind(self, other, script, True, when_busy)

    def every(
        self, *, seconds: float, when_busy: WhenBusy = WhenBusy.IGNORE
    ) -> Callable[[Callable[[Event[Self, float]], _R]], Callable[[Event[Self, float]], _R]]:
        """Call a function every positive simulated interval, starting after one interval.

        Add this actor first. event.target is the actor, event.source is its stage,
        and event.data is the configured interval in seconds. Pause freezes timing.
        Return an Action or compatible Script to use busy ignore/restart behavior.
        Clones inherit independent timers; removal stops them and re-adding starts
        fresh. stop() cancels current behavior but keeps future periodic calls.
        Raises StageError on detachment/closure or registration/execution limits.
        """
        from ._timers import _interval, _register
        from .errors import StageError
        from .stage import _attached, _callback_handler

        stage = _attached(self)
        seconds = _interval(seconds, when_busy)

        def decorate(
            callback: Callable[[Event[Self, float]], _R],
        ) -> Callable[[Event[Self, float]], _R]:
            if _attached(self) is not stage:
                raise StageError("The actor changed stages before periodic registration")
            _register(stage, _callback_handler(callback, self, when_busy), seconds)
            return callback

        return decorate

    def on_update(
        self, callback: Callable[[Event[Self, float]], None]
    ) -> Callable[[Event[Self, float]], None]:
        """Register synchronous callback(event) in fixed simulation seconds.

        Runs while attached, including when hidden; pause stops updates.
        Must return None. Use a Script for timed reusable behavior.
        """
        from .stage import _attached

        _attached(self)._on_actor_update(self, callback)
        return callback

    @overload
    def on_start(
        self, work: Callable[[Event[Self, None]], _R]
    ) -> Callable[[Event[Self, None]], _R]: ...
    @overload
    def on_start(self, work: Script[Puppet] | Script[Actor]) -> None: ...
    def on_start(self, work: object) -> object:
        """Bind startup Script or callback(event); attach before registering."""
        from .stage import _attached

        return _attached(self)._on_actor_start(self, work)

    @overload
    def on_click(
        self, work: Callable[[Event[Self, Click]], _R], *, when_busy: WhenBusy = WhenBusy.IGNORE
    ) -> Callable[[Event[Self, Click]], _R]: ...
    @overload
    def on_click(
        self, work: Script[Puppet] | Script[Actor], *, when_busy: WhenBusy = WhenBusy.IGNORE
    ) -> None: ...
    def on_click(self, work: object, *, when_busy: WhenBusy = WhenBusy.IGNORE) -> object:
        """Bind topmost-hit click Script or callback(event).

        event.data is (stage_position, button). Returning Script/Action keeps
        this registration busy until completion. Default repeated clicks ignore.
        """
        from .stage import _attached

        return _attached(self)._on_actor_click(self, work, when_busy)

    @overload
    def on_button_down(
        self,
        button: GamepadButton,
        *,
        gamepad: Gamepad | None = None,
        repeat: float | None = None,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> Callable[
        [Callable[[Event[Self, GamepadPress]], _R]], Callable[[Event[Self, GamepadPress]], _R]
    ]: ...
    @overload
    def on_button_down(
        self,
        button: GamepadButton,
        script: Script[Puppet] | Script[Actor],
        *,
        gamepad: Gamepad | None = None,
        repeat: float | None = None,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> None: ...
    def on_button_down(
        self,
        button: GamepadButton,
        script: Script[Puppet] | Script[Actor] | None = None,
        *,
        gamepad: Gamepad | None = None,
        repeat: float | None = None,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> object:
        """React to a logical press; optional repeat uses simulation seconds.

        Filter by a stage.gamepads slot for local multiplayer. Event.data contains
        gamepad and button. A script executes independently on this receiver.

        Args:
            button: The button to listen for.
            script: A script to run; omit it to decorate a function.
            gamepad: Listen to one player; omit to listen to all players.
            repeat: Seconds between repeated presses while held; omit for one press.
            when_busy: What to do if the previous script is still running.
        """
        from .stage import _attached, _gamepad_selection, _repeat_interval

        stage = _attached(self)
        repeat = _repeat_interval(repeat)
        _gamepad_selection(stage, button, gamepad)
        if script is not None:
            return stage.on_button_down(
                button, self, script, gamepad=gamepad, repeat=repeat, when_busy=when_busy
            )
        return stage._gamepad_decorator(button, self, gamepad, repeat, when_busy)

    @overload
    def on_button_up(
        self,
        button: GamepadButton,
        *,
        gamepad: Gamepad | None = None,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> Callable[
        [Callable[[Event[Self, GamepadRelease]], _R]], Callable[[Event[Self, GamepadRelease]], _R]
    ]: ...
    @overload
    def on_button_up(
        self,
        button: GamepadButton,
        script: Script[Puppet] | Script[Actor],
        *,
        gamepad: Gamepad | None = None,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> None: ...
    def on_button_up(
        self,
        button: GamepadButton,
        script: Script[Puppet] | Script[Actor] | None = None,
        *,
        gamepad: Gamepad | None = None,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> object:
        """React once when a logical button is released; event.data identifies its player.

        Args:
            button: The button to listen for.
            script: A script to run; omit it to decorate a function.
            gamepad: Listen to one player; omit to listen to all players.
            when_busy: What to do if the previous script is still running.
        """
        from .stage import _attached, _gamepad_selection

        stage = _attached(self)
        _gamepad_selection(stage, button, gamepad)
        if script is not None:
            return stage.on_button_up(button, self, script, gamepad=gamepad, when_busy=when_busy)
        return stage._gamepad_up_decorator(button, self, gamepad, when_busy)

    @overload
    def on_broadcast(
        self, message: Message[_D], *, when_busy: WhenBusy = WhenBusy.IGNORE
    ) -> Callable[[Callable[[Event[Self, _D]], _R]], Callable[[Event[Self, _D]], _R]]: ...
    @overload
    def on_broadcast(
        self,
        message: Message[_D],
        script: Script[Puppet] | Script[Actor],
        *,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> None: ...
    def on_broadcast(
        self,
        message: Message[_D],
        script: Script[Puppet] | Script[Actor] | None = None,
        *,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> object:
        """Receive a typed Event through callback(event) or Script.

        event.target is the receiver; event.source is the sender. Direct
        Script bindings ignore payload. Only accepted invocations evaluate work.
        """
        from .stage import _attached

        stage = _attached(self)
        if script is not None:
            return stage.on_broadcast(message, self, script, when_busy=when_busy)
        return stage._message_decorator(cast(Message[object], message), self, when_busy)

    def move(self, steps: float, *, after: Action | None = None) -> Action:
        """Move along direction in logical pixels when reached.

        Returns immediately. Use after to sequence; inspect the returned Action for completion.

        Args:
            steps: How far to move in the current direction, in pixels.
            after: Wait for this Action before moving.
        """
        from ._commands import _Move, _schedule

        return _schedule(self, _Move(steps), after=after)

    def move_to(
        self, *, x: float | None = None, y: float | None = None, after: Action | None = None
    ) -> Action:
        """Set supplied world coordinates when reached; omitted axes stay unchanged.

        Returns immediately. Use after to sequence; inspect the returned Action for completion.

        Args:
            x: The new world x coordinate; omit to leave x unchanged.
            y: The new world y coordinate; omit to leave y unchanged.
            after: Wait for this Action before moving.
        """
        from ._commands import _MoveTo, _schedule

        return _schedule(self, _MoveTo(x=x, y=y), after=after)

    def glide_to(
        self,
        *,
        x: float | None = None,
        y: float | None = None,
        seconds: float,
        easing: Ease = Ease.LINEAR,
        after: Action | None = None,
    ) -> Action:
        """Glide to a place in your world while the game keeps running.

        Args:
            x: Destination x in world pixels; leave out to keep x free.
            y: Destination y in world pixels; leave out to keep y free.
            seconds: How long the glide takes in game time.
            easing: How the glide speeds up or slows down; default is steady.
            after: Wait for this Action before starting the glide.

        Use a nonphysical or kinematic actor; dynamic bodies move using physics.
        """
        from ._commands import _GlideTo, _schedule

        return _schedule(self, _GlideTo(x=x, y=y, seconds=seconds, easing=easing), after=after)

    def move_cell(
        self,
        world: TileMap,
        *,
        direction: float,
        seconds: float = 0.2,
        after: Action | None = None,
    ) -> Action:
        """Schedule one cardinal cell step from a cell center; blocked steps do nothing.

        A second active step is ignored. Uses current clearance; moving blockers
        can cancel between centers. Nonphysical/kinematic actors only. Does not
        turn the actor. Directions: 0 up, 90 right, 180 down, 270 left.
        """
        from ._commands import _MoveCell, _schedule

        return _schedule(self, _MoveCell(world, direction, seconds), after=after)

    def follow_path(
        self, points: Iterable[Point], *, speed: float = 100, after: Action | None = None
    ) -> Action:
        """Schedule world waypoints at speed pixels/second using existing glides.

        Points snapshot now; movement begins when reached. Both axes are claimed.
        Pause/cancellation follow normal movement rules. This does not replan or
        detect newly edited walls; dynamic physical actors cannot use glides.
        """
        from ._commands import _FollowPath, _schedule

        return _schedule(self, _FollowPath(points, speed=speed), after=after)

    def glide_by(
        self,
        *,
        x: float | None = None,
        y: float | None = None,
        seconds: float,
        easing: Ease = Ease.LINEAR,
        after: Action | None = None,
    ) -> Action:
        """Glide by a distance while the rest of the game keeps running.

        Args:
            x: Pixels to move right; use a negative number to move left.
            y: Pixels to move up; use a negative number to move down.
            seconds: How long the glide takes in game time.
            easing: How the glide speeds up or slows down; default is steady.
            after: Wait for this Action before starting the glide.

        Leave out an axis to keep it free. Use a nonphysical or kinematic actor;
        dynamic bodies move using physics. The starting place is taken at start.
        """
        from ._commands import _GlideBy, _schedule

        return _schedule(self, _GlideBy(x=x, y=y, seconds=seconds, easing=easing), after=after)

    def remove_after(self, *, seconds: float, after: Action | None = None) -> Action:
        """Remove after simulated seconds; return an Action you can cancel.

        Pause freezes the wait. Zero yields one tick. Removal cancels this
        actor's other work; re-adding never revives an old removal deadline.
        """
        from ._commands import _Plan, _Remove, _schedule, _Wait

        return _schedule(self, _Plan(None, (_Wait(seconds), _Remove()), 1), after=after)

    def wait(self, seconds: float, *, after: Action | None = None) -> Action:
        """Wait simulated seconds; pause freezes progress and zero yields one tick.

        Returns immediately. Use after to sequence; inspect the returned Action for completion.
        """
        from ._commands import _schedule, _Wait

        return _schedule(self, _Wait(seconds), after=after)

    def turn_left(self, degrees: float, *, after: Action | None = None) -> Action:
        """Turn counterclockwise by degrees when reached.

        Returns immediately. Use after to sequence; inspect the returned Action for completion.
        """
        from ._commands import _schedule, _TurnLeft

        return _schedule(self, _TurnLeft(degrees), after=after)

    def turn_right(self, degrees: float, *, after: Action | None = None) -> Action:
        """Turn clockwise by degrees when reached.

        Returns immediately. Use after to sequence; inspect the returned Action for completion.
        """
        from ._commands import _schedule, _TurnRight

        return _schedule(self, _TurnRight(degrees), after=after)

    def point_towards(self, target: Point | Actor, *, after: Action | None = None) -> Action:
        """Face a world point or the target actor position sampled when reached.

        Returns immediately. Use after to sequence; inspect the returned Action for completion.
        """
        from ._commands import _PointTowards, _schedule

        return _schedule(self, _PointTowards(target), after=after)

    def go_to_random(self, bounds: Bounds | None = None, *, after: Action | None = None) -> Action:
        """Choose an anchor position uniformly in bounds, or the visible world.

        Returns immediately. Use after to sequence; inspect the returned Action for completion.
        """
        from ._commands import _GoToRandom, _schedule

        return _schedule(self, _GoToRandom(bounds), after=after)

    def bounce_on_edge(
        self, bounds: Bounds | None = None, *, after: Action | None = None
    ) -> Action:
        """Fit within bounds and reflect outward motion; oversized actors raise ValueError.

        Returns immediately. Use after to sequence; inspect the returned Action for completion.
        """
        from ._commands import _BounceOnEdge, _schedule

        return _schedule(self, _BounceOnEdge(bounds), after=after)

    def say(
        self, text: str, *, seconds: float | None = None, after: Action | None = None
    ) -> Action:
        """Show speech captured now; omit seconds to persist, or wait then clear this occurrence.

        Returns immediately. Use after to sequence; inspect the returned Action for completion.

        Args:
            text: The words to show, captured when this method is called.
            seconds: How long to show the bubble; omit to keep it visible.
            after: Wait for this Action before showing the bubble.
        """
        from ._commands import _Say, _schedule

        return _schedule(self, _Say(text, seconds=seconds), after=after)

    def think(
        self, text: str, *, seconds: float | None = None, after: Action | None = None
    ) -> Action:
        """Show thought captured now; timed dialogue waits using the simulation clock.

        Returns immediately. Use after to sequence; inspect the returned Action for completion.

        Args:
            text: The words to show, captured when this method is called.
            seconds: How long to show the bubble; omit to keep it visible.
            after: Wait for this Action before showing the bubble.
        """
        from ._commands import _schedule, _Think

        return _schedule(self, _Think(text, seconds=seconds), after=after)

    def clear_bubble(self, *, after: Action | None = None) -> Action:
        """Clear speech or thought when reached, interrupting any timed bubble writer.

        Returns immediately. Use after to sequence; inspect the returned Action for completion.
        """
        from ._commands import _ClearBubble, _schedule

        return _schedule(self, _ClearBubble(), after=after)

    def set_effect(self, effect: Effect, value: float, *, after: Action | None = None) -> Action:
        """Schedule an effect; zero resets graphics, while SCALE uses 1 as normal.

        COLOR cycles every 200, GHOST clamps 0..100, BRIGHTNESS -100..100.
        Other amounts follow Effect's hover documentation. Values must be finite.
        Replacing an animated effect cancels its whole Action; other effects continue.
        SCALE changes actor size and physics; other effects only change appearance.
        Returns immediately; use after to sequence.
        """
        from ._commands import _schedule, _SetEffect

        return _schedule(self, _SetEffect(effect, value), after=after)

    def change_effect(self, effect: Effect, by: float, *, after: Action | None = None) -> Action:
        """Add a finite amount to this effect's value when the command executes.

        Requires an attached actor. Cancels the previous same-effect writer's
        enclosing Action. Returns immediately; use after for ordering.
        """
        from ._commands import _ChangeEffect, _schedule

        return _schedule(self, _ChangeEffect(effect, by), after=after)

    def clear_effects(self, *, after: Action | None = None) -> Action:
        """Schedule a reset of all graphic effects and cancel their active writers.

        Resets scale to 1 as well as graphic effects, updating collision geometry.
        Returns an Action; use after to clear following a flash or fade.
        """
        from ._commands import _ClearEffects, _schedule

        return _schedule(self, _ClearEffects(), after=after)

    def animate_effect(
        self,
        effect: Effect,
        *,
        to: float,
        seconds: float,
        easing: Ease = Ease.LINEAR,
        after: Action | None = None,
    ) -> Action:
        """Animate an effect from its value at execution to a finite destination.

        seconds is finite and nonnegative; zero sets then yields one tick. Pause
        freezes progress. Completion retains the destination; cancellation freezes
        the current amount. Different effects run together. Same-effect replacement
        cancels the older whole Action. Use after for sequential fades or flashes.
        """
        from ._commands import _AnimateEffect, _schedule

        return _schedule(self, _AnimateEffect(effect, to, seconds, easing), after=after)

    def play_sound(
        self, sound: Sound, *, volume: float = 1, wait: bool = True, after: Action | None = None
    ) -> Action:
        """Play one sound occurrence; by default wait for its channel to finish.

        Returns immediately. Use after to sequence; inspect the returned Action for completion.
        """
        from ._commands import _PlaySound, _schedule

        return _schedule(self, _PlaySound(sound, volume=volume, wait=wait), after=after)

    def set_pose(self, pose: Pose, *, after: Action | None = None) -> Action:
        """Set a complete pose belonging to this Puppet skeleton.

        Returns immediately. Use after to sequence; inspect the returned Action for completion.
        """
        from ._commands import _schedule, _SetPose

        return _schedule(self, _SetPose(pose), after=after)

    def poses(self, poses: Iterable[Pose], *, fps: float, after: Action | None = None) -> Action:
        """Interpolate adjacent poses at fps; repeat the first pose to author a closing transition.

        Returns immediately. Use after to sequence; inspect the returned Action for completion.
        """
        from ._commands import _Poses, _schedule

        return _schedule(self, _Poses(poses, fps=fps), after=after)

    def set_part_image(
        self, joint: str, image: ImageSource, *, after: Action | None = None
    ) -> Action:
        """Replace an existing attachment without changing topology or interrupting pose motion.

        Returns immediately. Use after to sequence; inspect the returned Action for completion.
        """
        from ._commands import _schedule, _SetPartImage

        return _schedule(self, _SetPartImage(joint, image), after=after)

    def sequence(self) -> Script[Puppet]:
        """Create an empty reusable Script with this actor's capabilities.

        Does not bind this actor, require stage membership, or schedule work.
        Record commands, then pass the script to act() or an event registration.
        Other compatible actors can share it with independent progress.
        """
        from .scripts import Script

        return Script(Puppet)

    def repeat(self, times: int | None = None) -> Script[Puppet]:
        """Create a reusable Script repeated times, or indefinitely when omitted.

        Only records a definition; call act() to start it on a compatible actor.
        times must be a nonnegative integer, excluding bool. Empty indefinite
        scripts must receive commands before execution.
        """
        return self.sequence().repeat(times)

    def act(self, script: Script[Puppet] | Script[Actor], *, after: Action | None = None) -> Action:
        """Admit a fresh Script snapshot on this actor; return its Action.

        Requires stage membership. Effects start in the next eligible phase.
        Shared definitions have independent progress; later edits do not alter it.

        Args:
            script: The script to start on this actor.
            after: Wait for this Action before starting the script.
        """
        from ._commands import _schedule
        from .scripts import _snapshot

        receiver: Puppet = self
        plan = _snapshot(script, receiver)
        return _schedule(self, plan, after=after)

    @overload
    def broadcast(
        self,
        message: Message[None],
        *,
        to: Actor | None = None,
        wait: bool = False,
        after: Action | None = None,
    ) -> Action: ...
    @overload
    def broadcast(
        self,
        message: Message[_D],
        data: _D,
        *,
        to: Actor | None = None,
        wait: bool = False,
        after: Action | None = None,
    ) -> Action: ...
    def broadcast(
        self,
        message: Message[_D],
        data: _D | None = None,
        *,
        to: Actor | None = None,
        wait: bool = False,
        after: Action | None = None,
    ) -> Action:
        """Schedule a message from this actor; to selects a receiver, wait joins it.

        With no destination, all matching stage registrations receive it FIFO.
        Payload is captured by reference; cancellation cannot retract a sent message.
        """
        from ._commands import _schedule, _Send
        from .scripts import _message_arguments

        _message_arguments(message, to, wait)
        return _schedule(self, _Send(cast(Message[object], message), data, to, wait), after=after)

    def stop(self, action: Action | None = None) -> None:
        """Cancel this actor's owned executions; registrations remain available."""
        from ._scripts import _stop_actor

        _stop_actor(self, action)

    @property
    def rotation_style(self) -> RotationStyle:
        """Visual rotation only; movement always follows direction."""
        return self._rotation_style

    @rotation_style.setter
    def rotation_style(self, value: RotationStyle) -> None:
        if not isinstance(value, RotationStyle):
            raise TypeError("Use a RotationStyle value")
        from ._containment import _changed
        from .motion import _set_position

        position = _changed(self, style=value)
        self._rotation_style = value
        _set_position(self, position)


def _bounds(actor: Puppet, direction: float) -> Bounds:
    points: list[Point] = []
    pivots = _pivots(actor.pose)
    for name, image in actor._parts.items():
        (px, py), angle = pivots[name]
        ax, ay = image.anchor
        for x in (0, image.width):
            for y in (0, image.height):
                dx, dy = _rotate((x - ax, ay - y), angle + 90)
                local = (px + dx, py + dy)
                if _mirrored(direction, actor.rotation_style):
                    local = (-local[0], local[1])
                dx, dy = _rotate(
                    local, _visual_direction(direction, actor.rotation_style), actor.scale
                )
                points.append((actor.x + dx, actor.y + dy))
    return Bounds(
        min(p[0] for p in points),
        min(p[1] for p in points),
        max(p[0] for p in points),
        max(p[1] for p in points),
    )


def _stick_figure(color: Color, stroke_width: float) -> Puppet[None]:
    from math import ceil, floor

    import pygame
    from PIL import Image as PillowImage
    from PIL import ImageDraw

    width = _positive(stroke_width, "stroke_width")
    rgba = tuple(pygame.Color(color))
    skeleton = Skeleton.human()
    parts: dict[str, ImageSource] = {}
    for name in skeleton.joints:
        ends = [joint.offset for joint in skeleton.joints.values() if joint.parent == name]
        radius = 10.0 if name == HumanJoint.HEAD else width / 2
        if not ends and name != HumanJoint.HEAD:
            continue
        points = [(0.0, 0.0), *ends]
        left = floor(min(x for x, _ in points) - radius)
        top = ceil(max(y for _, y in points) + radius)
        right = ceil(max(x for x, _ in points) + radius)
        bottom = floor(min(y for _, y in points) - radius)
        image = PillowImage.new("RGBA", (max(1, right - left + 1), max(1, top - bottom + 1)))
        draw = ImageDraw.Draw(image)
        for x, y in ends:
            draw.line([(-left, top), (x - left, top - y)], fill=rgba, width=max(1, round(width)))
        for x, y in points:
            r = radius if name == HumanJoint.HEAD else width / 2
            draw.ellipse((x - left - r, top - y - r, x - left + r, top - y + r), fill=rgba)
        parts[name] = Image(image, anchor=(-left, top))
    return Puppet(skeleton, parts=parts)
