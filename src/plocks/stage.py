"""Explicit scene membership, event registration, and fixed-step execution."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from typing import TYPE_CHECKING, Generic, Literal, Self, TypeVar, cast, overload

import pygame

from ._alerts import _Alert
from ._camera import _CameraFollow
from ._cloning import _CloneStart
from ._commands import Actor, _Command
from ._operations import _Delivery
from ._scripts import WhenBusy, _admit, _detach, _Handler, _InputBinding
from .actions import Action
from .audio import Sound, Voice, _play, _volume
from .callbacks import ActorUpdateCallback, UpdateCallback
from .canvas import Canvas
from .errors import StageError
from .events import Click, Event, GamepadPress, GamepadRelease
from .gamepads import Gamepad, GamepadButton, GamepadInput, GamepadLayout, _new_gamepad
from .geometry import Bounds, Color, Point, _integer, _number, _point
from .input import Key, Mouse, MouseButton
from .messages import Message
from .physics import Body, BodyType, Physics, _role_for
from .puppets import Puppet
from .scripts import Script, _message_arguments, _snapshot
from .sprites import Sprite
from .state import _new_state, _State_co
from .theme import _DEFAULT_THEME, AlertLevel, UITheme
from .tiled import TiledMap
from .tiling import TiledBackground, TileMap
from .ui import Button, Label, Panel, ProgressBar

type _Result = None | Action
_D = TypeVar("_D")
_R = TypeVar("_R", bound=_Result)
type _Draw = Callable[[Canvas], None]
if TYPE_CHECKING:
    from ._edges import _EdgeWatch
    from ._render import _AcceleratedDisplay
    from ._timers import _Timer
    from ._touches import _TouchWatch
    from .queries import CastTarget

type _InputEvent = tuple[Point, MouseButton] | GamepadPress | GamepadRelease | _CloneStart
type _StageObject = (
    Sprite | Puppet | TileMap | TiledBackground | Button | Label | ProgressBar | Panel
)


def _expand_members(*objects: _StageObject | TiledMap) -> tuple[_StageObject, ...]:
    return tuple(
        member
        for obj in objects
        for member in (obj.layers.values() if isinstance(obj, TiledMap) else (obj,))
    )


def _unique_members(members: tuple[_StageObject, ...]) -> None:
    if len({id(member) for member in members}) != len(members):
        raise ValueError("A stage object appears more than once in the batch")


class Stage(Generic[_State_co]):  # noqa: UP046 -- default state type supports Python 3.12
    """A centered 2D world. Register callbacks, then end your script with run().

    Construction opens no window. One stage may run at once, and each stage
    runs only once. Width/height are logical pixels; tick_rate defaults to 60.

    Args:
        width: The game window's width in pixels; default 480.
        height: The game window's height in pixels; default 360.
        tick_rate: Game updates per simulated second; default 60.
        background: Background color, such as "skyblue".
        bubble_text_size: Speech and thought text size in pixels.
        ui_theme: Colors and styles for UI controls; omit for the default.
        physics: Deprecated legacy mode. Choose physical body types on actors instead.
        max_clones: Maximum attached clones across all actors; default 1000, or None for unlimited.
        gamepad_count: Number of player controller slots; default 4.
        gamepad_layout: Controller button naming style.
        state: A dataclass type for your game's state, if needed.
    """

    __slots__ = (
        "_accelerated_display",
        "_accumulator",
        "_actions",
        "_alert",
        "_background",
        "_bots",
        "_bubble_text_size",
        "_camera",
        "_camera_follow",
        "_clicks",
        "_clone_end_handlers",
        "_clone_handlers",
        "_draws",
        "_edges",
        "_game_state",
        "_gamepad_handlers",
        "_gamepad_up_handlers",
        "_gamepads",
        "_height",
        "_held_keys",
        "_hit_contacts",
        "_hit_handlers",
        "_last_wall",
        "_legacy_physics",
        "_max_clones",
        "_members",
        "_message_handlers",
        "_messages",
        "_mouse",
        "_pause_reasons",
        "_pending",
        "_physics",
        "_starts",
        "_state",
        "_target",
        "_task",
        "_tick",
        "_tick_rate",
        "_timers",
        "_touches",
        "_ui_focus",
        "_ui_theme",
        "_updates",
        "_voices",
        "_volume",
        "_width",
    )

    @overload
    def __init__(
        self: Stage[None],
        width: int = 480,
        height: int = 360,
        *,
        tick_rate: int = 60,
        background: Color = "black",
        bubble_text_size: int = 24,
        ui_theme: UITheme | None = None,
        physics: bool | None = None,
        max_clones: int | None = 1000,
        gamepad_count: int = 4,
        gamepad_layout: GamepadLayout = GamepadLayout.XBOX,
        state: None = None,
    ) -> None: ...
    @overload
    def __init__(
        self,
        width: int = 480,
        height: int = 360,
        *,
        tick_rate: int = 60,
        background: Color = "black",
        bubble_text_size: int = 24,
        ui_theme: UITheme | None = None,
        physics: bool | None = None,
        max_clones: int | None = 1000,
        gamepad_count: int = 4,
        gamepad_layout: GamepadLayout = GamepadLayout.XBOX,
        state: type[_State_co],
    ) -> None: ...
    def __init__(
        self,
        width: int = 480,
        height: int = 360,
        *,
        tick_rate: int = 60,
        background: Color = "black",
        bubble_text_size: int = 24,
        ui_theme: UITheme | None = None,
        physics: bool | None = None,
        max_clones: int | None = 1000,
        gamepad_count: int = 4,
        gamepad_layout: GamepadLayout = GamepadLayout.XBOX,
        state: type[object] | None = None,
    ) -> None:
        self.ui_theme = _DEFAULT_THEME if ui_theme is None else ui_theme
        self._game_state: _State_co = cast(_State_co, _new_state(state))
        self._width = _integer(width, "width", minimum=1)
        self._bubble_text_size = _integer(bubble_text_size, "bubble_text_size", minimum=1)
        self._height = _integer(height, "height", minimum=1)
        self._tick_rate = _integer(tick_rate, "tick_rate", minimum=1)
        pygame.Color(background)
        self._background = background
        self._camera: Point = (0, 0)
        self._camera_follow: _CameraFollow | None = None
        self._volume = 1.0
        self._max_clones = (
            None if max_clones is None else _integer(max_clones, "max_clones", minimum=0)
        )
        self._members: list[_StageObject] = []
        self._updates: list[tuple[Actor | None, UpdateCallback | ActorUpdateCallback[Actor]]] = []
        self._gamepad_handlers: dict[tuple[Gamepad, GamepadButton], list[_InputBinding]] = {}
        self._gamepad_up_handlers: dict[tuple[Gamepad, GamepadButton], list[_Handler]] = {}
        self._actions: list[Action] = []
        self._starts: list[_Handler] = []
        self._timers: list[_Timer] = []
        self._clone_handlers: list[_Handler] = []
        self._clone_end_handlers: list[_Handler] = []
        self._hit_handlers: list[tuple[_Handler, frozenset[str] | None]] = []
        self._hit_contacts: set[tuple[Actor, CastTarget, str | None]] = set()
        self._touches: list[_TouchWatch] = []
        self._edges: list[_EdgeWatch] = []
        self._clicks: dict[Actor | None, list[_Handler]] = {}
        self._messages: list[_Delivery] = []
        self._message_handlers: dict[Message[object], list[_Handler]] = {}
        self._draws: list[_Draw] = []
        self._alert: _Alert | None = None
        self._ui_focus: Button | None = None
        count = _integer(gamepad_count, "gamepad_count", minimum=1)
        if count > 16:
            raise ValueError("gamepad_count must be at most 16")
        if not isinstance(gamepad_layout, GamepadLayout):
            raise TypeError("Use a GamepadLayout")
        self._gamepads = tuple(_new_gamepad(self, gamepad_layout, index) for index in range(count))
        self._held_keys: set[Key] = set()
        self._bots: dict[Gamepad, Callable[[Event[Self, float]], GamepadInput]] = {}
        self._mouse = Mouse()
        self._pending: list[_InputEvent] = []
        self._state: Literal["new", "running", "closed"] = "new"
        self._pause_reasons: set[str] = set()
        self._tick = 0
        self._accumulator = 0.0
        self._last_wall: float | None = None
        self._voices: list[Voice] = []
        self._target: pygame.Surface | None = None
        self._accelerated_display: _AcceleratedDisplay | None = None
        self._task: asyncio.Task[None] | None = None
        if physics is not None:
            if not isinstance(physics, bool):
                raise TypeError("physics must be bool or None")
            from warnings import warn

            warn(
                "Stage(physics=...) is deprecated; choose body_type on actors",
                DeprecationWarning,
                stacklevel=2,
            )
        self._legacy_physics = physics
        self._physics: Physics | None = Physics(self) if physics is True else None

    @property
    def gamepads(self) -> tuple[Gamepad, ...]:
        """Stable player slots (four by default); keyboard mapping needs no hardware."""
        return self._gamepads

    def on_bot(
        self, *, gamepad: Gamepad
    ) -> Callable[
        [Callable[[Event[Self, float]], GamepadInput]],
        Callable[[Event[Self, float]], GamepadInput],
    ]:
        """Supply computer-player controls once per simulation step, before updates.

        Register before run. The driver receives fixed dt and returns immutable
        GamepadInput. It pauses with the game and uses the human player's mechanics.
        Ordinary patrolling enemies can keep using actor updates and scripts.
        """

        def register(
            callback: Callable[[Event[Self, float]], GamepadInput],
        ) -> Callable[[Event[Self, float]], GamepadInput]:
            if self._state != "new":
                raise StageError("Register automated controls before run")
            if not isinstance(gamepad, Gamepad) or gamepad._stage is not self:
                raise StageError("Use a gamepad belonging to this stage")
            if gamepad in self._bots:
                raise StageError("This gamepad already has an automated driver")
            _sync(callback, "bot")
            self._bots[gamepad] = callback
            return callback

        return register

    @property
    def state(self) -> _State_co:
        """This owner's dataclass instance, or None when state was not supplied.

        The association is read-only; its fields follow ordinary Python behavior.
        Each owner constructs its own instance. Values survive removal and closure.
        """
        return self._game_state

    @property
    def physics(self) -> Physics:
        """The stage's physics world; acquire it lazily on first access."""
        from ._physics import _close, _terrain
        from .errors import PhysicsError

        if self._physics is None:
            _open(self)
            if self._legacy_physics is False:
                raise PhysicsError("Physics is disabled by the deprecated physics=False option")
            world = Physics(self)
            try:
                for obj in self._members:
                    if isinstance(obj, TileMap):
                        _terrain(world, obj)
            except BaseException as error:
                try:
                    _close(world)
                except BaseException as cleanup:  # noqa: BLE001 -- retain both failures
                    error.add_note(f"Physics initialization rollback failed: {cleanup!r}")
                raise
            self._physics = world
        return self._physics

    @property
    def bubble_text_size(self) -> int:
        """Positive logical-pixel font size for every bubble; default 24.

        Changes apply on the next draw without restarting dialogue. Text stays
        upright and independent of actor scale. Too little viewport space hides
        the bubble rather than silently shrinking the requested size.
        """
        return self._bubble_text_size

    @bubble_text_size.setter
    def bubble_text_size(self, value: int) -> None:
        self._bubble_text_size = _integer(value, "bubble_text_size", minimum=1)

    @property
    def width(self) -> int:
        """Logical viewport width in pixels; resizing CSS does not change it."""
        return self._width

    @property
    def height(self) -> int:
        """Logical viewport height in pixels."""
        return self._height

    @property
    def tick_rate(self) -> int:
        """Fixed simulation updates per simulated second."""
        return self._tick_rate

    @property
    def time(self) -> float:
        """Simulated seconds since run started, excluding pause and dropped backlog."""
        return self._tick / self.tick_rate

    @property
    def running(self) -> bool:
        """True between run startup and stop, including while paused."""
        return self._state == "running"

    @property
    def paused(self) -> bool:
        """Whether user pause, a modal alert or automatic suspension freezes simulation."""
        return bool(self._pause_reasons)

    @property
    def mouse(self) -> Mouse:
        """Mouse position in stage coordinates, and held mouse buttons."""
        return self._mouse

    @property
    def bounds(self) -> Bounds:
        """Viewport bounds in stage coordinates, independent of camera."""
        return Bounds(-self.width / 2, -self.height / 2, self.width / 2, self.height / 2)

    @property
    def world_bounds(self) -> Bounds:
        """The currently visible world rectangle, derived from viewport and camera."""
        x, y = self.camera
        bounds = self.bounds
        return Bounds(bounds.left + x, bounds.bottom + y, bounds.right + x, bounds.top + y)

    @property
    def camera(self) -> Point:
        """World position at the viewport center; (0, 0) shows the world origin."""
        return self._camera

    @camera.setter
    def camera(self, value: Point) -> None:
        point = _point(value, "camera")
        self._camera_follow = None
        self._camera = point

    def follow(
        self,
        actor: Actor,
        *,
        offset: Point = (0, 0),
        bounds: Bounds | None = None,
        smoothing: float = 0.0,
    ) -> None:
        """Move the camera to follow a sprite or Puppet around your world.

        Args:
            actor: The character to follow; add it to this stage first.
            offset: Camera distance from the character, in (x, y) pixels.
            bounds: Keep the camera inside this world rectangle, if provided.
            smoothing: Follow gently over this many seconds; 0 follows immediately.

        Setting stage.camera yourself, removing the actor, or calling
        unfollow() stops the camera following.
        """
        _open(self)
        _actor(self, actor)
        if bounds is not None and not isinstance(bounds, Bounds):
            raise TypeError("bounds must be Bounds or None")
        from ._camera import _target

        config = _CameraFollow(
            actor, _point(offset, "offset"), bounds, _number(smoothing, "smoothing", minimum=0)
        )
        _target(self, config)
        self._camera_follow = config

    def unfollow(self) -> None:
        """Freeze the current camera position and stop automatic following."""
        self._camera_follow = None

    @property
    def ui_theme(self) -> UITheme:
        """Live immutable styling shared by screen widgets and alerts."""
        return self._ui_theme

    @ui_theme.setter
    def ui_theme(self, value: UITheme) -> None:
        if not isinstance(value, UITheme):
            raise TypeError("ui_theme must be UITheme")
        self._ui_theme = value

    @property
    def background(self) -> Color:
        """Color used to clear the viewport before drawing each frame."""
        return self._background

    @background.setter
    def background(self, value: Color) -> None:
        pygame.Color(value)
        self._background = value

    @property
    def volume(self) -> float:
        """Master sound volume, 0.0 silent through 1.0 full volume."""
        return self._volume

    @volume.setter
    def volume(self, value: float) -> None:
        self._volume = _volume(value)
        for voice in self._voices:
            if not voice.finished and voice._channel is not None:
                voice._channel.set_volume(self._volume)

    @property
    def max_clones(self) -> int | None:
        """Maximum simultaneous clones on this stage. None allows any count."""
        return self._max_clones

    @property
    def clone_count(self) -> int:
        """Number of clones currently attached, including clones of clones."""
        from ._cloning import _count_clones

        return _count_clones(self)

    @property
    def objects(self) -> tuple[_StageObject, ...]:
        """A membership snapshot. Change membership with add/remove/clear."""
        return tuple(self._members)

    def add(self, obj: _StageObject | TiledMap, *objects: _StageObject | TiledMap) -> None:
        """Attach objects or every layer of an imported map in order.

        A batch validates membership before adding. If an acquisition fails,
        earlier successful additions remain attached. clone() already attaches copies.
        """
        if not objects and not isinstance(obj, TiledMap):
            self._add_one(obj)
            return
        members = _expand_members(obj, *objects)
        _unique_members(members)
        for member in members:
            self._validate_add(member)
        limit = self.max_clones
        if limit is not None:
            clones = sum(
                isinstance(member, (Sprite, Puppet)) and member.is_clone for member in members
            )
            if self.clone_count + clones > limit:
                raise StageError(f"Cannot add clone: stage limit of {limit} reached")
        for index, member in enumerate(members):
            try:
                self._add_one(member)
            except BaseException as error:
                error.add_note(
                    f"Stage.add failed at member {index + 1}; {index} earlier members added"
                )
                raise

    def _validate_add(self, obj: _StageObject) -> None:
        _open(self)
        if obj in self._members:
            if isinstance(obj, (Sprite, Puppet)) and obj.is_clone:
                raise ValueError(
                    "This clone is already in the stage. clone() adds its copy automatically; "
                    "use the returned actor without calling stage.add() again."
                )
            raise ValueError("This object is already in the stage")
        if not isinstance(
            obj, (Sprite, Puppet, TileMap, TiledBackground, Button, Label, ProgressBar, Panel)
        ):
            raise TypeError("Stage objects are actors, tile worlds, backgrounds or UI controls")
        if isinstance(obj, (Sprite, Puppet, TileMap)):
            if obj._stage is not None:
                raise StageError("An actor belongs to at most one stage")
            if isinstance(obj, (Sprite, Puppet)) and obj.is_clone:
                from ._cloning import _check_quota

                _check_quota(self)
        if isinstance(obj, (Button, Label, ProgressBar, Panel)):
            if isinstance(obj, (Button, Label, ProgressBar)) and obj._panel is not None:
                raise StageError("Add the containing panel instead of its child")
            if obj._stage is not None:
                raise StageError("A UI control belongs to at most one stage")

    def _add_one(self, obj: _StageObject) -> None:
        self._validate_add(obj)
        if isinstance(obj, (Sprite, Puppet, TileMap)):
            if isinstance(obj, (Sprite, Puppet)):
                _attach_actor(self, obj)
            else:
                if self._physics is not None:
                    from ._physics import _terrain

                    _terrain(self._physics, obj)
                obj._stage = self
        if isinstance(obj, (Button, Label, ProgressBar, Panel)):
            obj._stage = self
            if isinstance(obj, Panel):
                for child in obj._children:
                    child._stage = self
        self._members.append(obj)

    def remove(self, obj: _StageObject | TiledMap, *objects: _StageObject | TiledMap) -> None:
        """Detach objects or all layers of a map; nonmembers raise ValueError.

        A batch validates membership first. On later failure, the completed
        prefix remains removed. Ordinary actors retain registrations for re-add.
        """
        if not objects and not isinstance(obj, TiledMap):
            self._remove_one(obj)
            return
        members = _expand_members(obj, *objects)
        _unique_members(members)
        if any(member not in self._members for member in members):
            raise ValueError("This object is not in the stage")
        for index, member in enumerate(members):
            try:
                self._remove_one(member)
            except BaseException as error:
                error.add_note(
                    f"Stage.remove failed at member {index + 1}; {index} earlier members removed"
                )
                raise

    def _remove_one(self, obj: _StageObject) -> None:
        if obj not in self._members:
            raise ValueError("This object is not in the stage")
        ends = tuple(h for h in self._clone_end_handlers if h.actor is obj)
        if isinstance(obj, (Sprite, Puppet, TileMap)):
            from ._collisions import _prune

            _prune(self, obj)
        try:
            if isinstance(obj, Panel):
                for child in obj._children:
                    child.unfollow()
                    if self._ui_focus is child:
                        self._ui_focus = None
                    child._stage = None
                obj.unfollow()
                obj._stage = None
            if isinstance(obj, (Button, Label, ProgressBar)):
                obj.unfollow()
                if self._ui_focus is obj:
                    self._ui_focus = None
                obj._stage = None
            if isinstance(obj, (Sprite, Puppet)):
                from ._gamepads import _input_bindings
                from .ui import _unfollow_removed_actor

                _unfollow_removed_actor(self, obj)
                for binding in _input_bindings(self):
                    if binding.handler.actor is obj:
                        binding.next_repeat = None
                _detach(self, obj)
            elif isinstance(obj, TileMap):
                if self._physics is not None:
                    from ._physics import _remove_terrain

                    _remove_terrain(self._physics, obj)
                obj._stage = None
        finally:
            from ._touches import _detach as detach_touches

            if isinstance(obj, (Sprite, Puppet, TileMap)):
                detach_touches(self, obj)
                if self._camera_follow is not None and self._camera_follow.actor is obj:
                    self._camera_follow = None
            if obj in self._members:
                self._members.remove(obj)
            if isinstance(obj, (Sprite, Puppet)):
                from ._edges import _detach as detach_edges

                detach_edges(self, obj)
            if isinstance(obj, (Sprite, Puppet)) and obj.is_clone:
                from ._cloning import _forget

                _forget(self, obj)
        if isinstance(obj, (Sprite, Puppet)):
            from ._cloning import _notify_end

            _notify_end(self, obj, ends)

    def _on_actor_clone(self, actor: Actor, work: object) -> object:
        _open(self)
        _actor(self, actor)
        self._clone_handlers.append(_work_handler(self, actor, work, WhenBusy.IGNORE))
        return None if isinstance(work, Script) else work

    @property
    def focused_button(self) -> Button | None:
        """Current menu focus, or None when logical controls go to gameplay."""
        return self._ui_focus

    def focus(self, button: Button | None) -> None:
        """Focus an attached visible/enabled button, or release focus with None.

        Directional gamepad buttons cycle the menu; A activates. Keyboard mappings
        and controllers work identically. Menu edges suppress gameplay turbo.
        """
        _open(self)
        if button is not None:
            if not isinstance(button, Button):
                raise TypeError("focus requires Button or None")
            from ._ui_layout import _available

            if button._stage is not self or not _available(self, button):
                raise StageError("Focus a visible, enabled button attached to this stage")
        self._ui_focus = button
        if button is not None:
            from ._gamepads import _clear_repeats

            _clear_repeats(self)

    def clear(self) -> None:
        """Detach all objects without changing their positions or visuals."""
        for obj in tuple(self._members):
            self.remove(obj)

    def remove_clones(self) -> None:
        """Remove the clones currently on this stage, leaving original actors attached.

        Each clone follows the normal removal lifecycle, including on_clone_end.
        Clones created by those callbacks are not part of this removal snapshot.
        """
        for obj in tuple(self._members):
            if isinstance(obj, (Sprite, Puppet)) and obj.is_clone and obj._stage is self:
                self.remove(obj)

    def on_update(
        self, callback: Callable[[Event[Self, float]], None]
    ) -> Callable[[Event[Self, float]], None]:
        """Register a callback(event) -> None; event.data is fixed simulated seconds."""
        _open(self)
        _sync(callback, "update")
        self._updates.append((None, cast(UpdateCallback, callback)))
        return callback

    def _on_actor_update(self, actor: Actor, callback: object) -> object:
        _open(self)
        _actor(self, actor)
        _sync(callback, "actor update")
        self._updates.append((actor, cast(ActorUpdateCallback[Actor], callback)))
        return callback

    @overload
    def on_start(
        self, work: Callable[[Event[Self, None]], _R]
    ) -> Callable[[Event[Self, None]], _R]: ...
    @overload
    def on_start(self, work: Sprite, script: Script[Actor] | Script[Sprite]) -> None: ...
    @overload
    def on_start(self, work: Puppet, script: Script[Actor] | Script[Puppet]) -> None: ...
    def on_start(self, work: object, script: object = None) -> object:
        """Register startup callback(event) or actor/Script before run."""
        if self._state != "new":
            raise StageError("Register startup handlers before run")
        self._starts.append(
            _binding(self, work, script, WhenBusy.IGNORE)
            if script is not None
            else _callback_handler(work, None, WhenBusy.IGNORE)
        )
        return None if script is not None else work

    def _on_actor_start(self, actor: Actor, work: object) -> object:
        _actor(self, actor)
        if self._state != "new":
            raise StageError("Register startup handlers before run")
        self._starts.append(_work_handler(self, actor, work, WhenBusy.IGNORE))
        return None if isinstance(work, Script) else work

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
        actor: Sprite,
        script: Script[Actor] | Script[Sprite],
        *,
        gamepad: Gamepad | None = None,
        repeat: float | None = None,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> None: ...
    @overload
    def on_button_down(
        self,
        button: GamepadButton,
        actor: Puppet,
        script: Script[Actor] | Script[Puppet],
        *,
        gamepad: Gamepad | None = None,
        repeat: float | None = None,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> None: ...
    def on_button_down(
        self,
        button: GamepadButton,
        actor: object = None,
        script: object = None,
        *,
        gamepad: Gamepad | None = None,
        repeat: float | None = None,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> object:
        """Bind a script or callback(Event) to a logical gamepad press.

        Omit gamepad to listen to all player slots. repeat is an optional positive
        simulation-second interval; otherwise only the initial press fires.
        Event.data contains gamepad and button; Event.source is this Stage.

        Args:
            button: The button to listen for.
            actor: The actor that should run the script, if using a script.
            script: A script to run; omit it to decorate a function.
            gamepad: Listen to one player; omit to listen to all players.
            repeat: Seconds between repeated presses while held; omit for one press.
            when_busy: What to do if the previous script is still running.
        """
        _open(self)
        repeat = _repeat_interval(repeat)
        _gamepad_selection(self, button, gamepad)
        if actor is not None:
            handler = _binding(self, actor, script, when_busy)
            self._register_gamepad(button, gamepad, handler, repeat)
            return None
        return self._gamepad_decorator(button, None, gamepad, repeat, when_busy)

    def _register_gamepad(
        self,
        button: GamepadButton,
        gamepad: Gamepad | None,
        handler: _Handler,
        repeat: float | None,
    ) -> None:
        for slot in self.gamepads if gamepad is None else (gamepad,):
            self._gamepad_handlers.setdefault((slot, button), []).append(
                _InputBinding(handler, repeat)
            )

    def _gamepad_decorator(
        self,
        button: GamepadButton,
        actor: Actor | None,
        gamepad: Gamepad | None,
        repeat: float | None,
        when_busy: WhenBusy,
    ) -> Callable[[object], object]:
        def register(callback: object) -> object:
            _open(self)
            _gamepad_selection(self, button, gamepad)
            handler = _callback_handler(callback, actor, when_busy)
            self._register_gamepad(button, gamepad, handler, repeat)
            return callback

        return register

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
        actor: Sprite,
        script: Script[Actor] | Script[Sprite],
        *,
        gamepad: Gamepad | None = None,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> None: ...
    @overload
    def on_button_up(
        self,
        button: GamepadButton,
        actor: Puppet,
        script: Script[Actor] | Script[Puppet],
        *,
        gamepad: Gamepad | None = None,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> None: ...
    def on_button_up(
        self,
        button: GamepadButton,
        actor: object = None,
        script: object = None,
        *,
        gamepad: Gamepad | None = None,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> object:
        """React once when a logical button is released; event.data identifies its player.

        Args:
            button: The button to listen for.
            actor: The actor that should run the script, if using a script.
            script: A script to run; omit it to decorate a function.
            gamepad: Listen to one player; omit to listen to all players.
            when_busy: What to do if the previous script is still running.
        """
        _open(self)
        _gamepad_selection(self, button, gamepad)
        if actor is not None:
            self._register_gamepad_up(button, gamepad, _binding(self, actor, script, when_busy))
            return None
        return self._gamepad_up_decorator(button, None, gamepad, when_busy)

    def _register_gamepad_up(
        self,
        button: GamepadButton,
        gamepad: Gamepad | None,
        handler: _Handler,
    ) -> None:
        for slot in self.gamepads if gamepad is None else (gamepad,):
            self._gamepad_up_handlers.setdefault((slot, button), []).append(handler)

    def _gamepad_up_decorator(
        self,
        button: GamepadButton,
        actor: Actor | None,
        gamepad: Gamepad | None,
        when_busy: WhenBusy,
    ) -> Callable[[object], object]:
        def register(callback: object) -> object:
            _open(self)
            _gamepad_selection(self, button, gamepad)
            self._register_gamepad_up(
                button, gamepad, _callback_handler(callback, actor, when_busy)
            )
            return callback

        return register

    def on_click(
        self, callback: Callable[[Event[Self, Click]], _R]
    ) -> Callable[[Event[Self, Click]], _R]:
        """Observe every pointer-down with callback(event); event.data is (point,button)."""
        _open(self)
        handler = _callback_handler(callback, None, WhenBusy.IGNORE)
        self._clicks.setdefault(None, []).append(handler)
        return callback

    def _on_actor_click(self, actor: Actor, work: object, when_busy: WhenBusy) -> object:
        _open(self)
        _actor(self, actor)
        handler = _work_handler(self, actor, work, when_busy)
        self._clicks.setdefault(actor, []).append(handler)
        return None if isinstance(work, Script) else work

    @overload
    def on_broadcast(
        self, message: Message[_D], *, when_busy: WhenBusy = WhenBusy.IGNORE
    ) -> Callable[[Callable[[Event[Self, _D]], _R]], Callable[[Event[Self, _D]], _R]]: ...
    @overload
    def on_broadcast(
        self,
        message: Message[_D],
        actor: Sprite,
        script: Script[Actor] | Script[Sprite],
        *,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> None: ...
    @overload
    def on_broadcast(
        self,
        message: Message[_D],
        actor: Puppet,
        script: Script[Actor] | Script[Puppet],
        *,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> None: ...
    def on_broadcast(
        self,
        message: Message[_D],
        actor: object = None,
        script: object = None,
        *,
        when_busy: WhenBusy = WhenBusy.IGNORE,
    ) -> object:
        """Receive Event[Stage, Payload], or bind a compatible actor/Script."""
        _open(self)
        _message_arguments(message, None, False)
        token = cast(Message[object], message)
        if actor is not None:
            handler = _binding(self, actor, script, when_busy)
            self._message_handlers.setdefault(token, []).append(handler)
            return None
        return self._message_decorator(token, None, when_busy)

    def _message_decorator(
        self, message: Message[object], actor: Actor | None, when_busy: WhenBusy
    ) -> Callable[[object], object]:
        def register(callback: object) -> object:
            _open(self)
            _message_arguments(message, None, False)
            handler = _callback_handler(callback, actor, when_busy)
            self._message_handlers.setdefault(message, []).append(handler)
            return callback

        return register

    def _enqueue(
        self,
        message: Message[object],
        source: Stage | Actor,
        data: object,
        destination: Actor | None,
    ) -> _Delivery:
        if not self.running:
            raise StageError("Sending requires a running stage")
        if destination is not None and destination._stage is not self:
            raise StageError("Message destination must belong to this stage")
        if len(self._messages) >= 256:
            raise StageError(f"Message {message.name!r} exceeded the 256-delivery queue limit")
        delivery = _Delivery(message, source, data, destination)
        self._messages.append(delivery)
        return delivery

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
        """Schedule FIFO delivery from Stage; wait joins accepted receivers.

        Default is stage-wide. An explicit destination receives exclusively.
        Payload is captured by reference; effects start in the next eligible phase.
        """
        from ._commands import _send

        _message_arguments(message, to, wait)
        return _admit(
            self, _send(cast(Message[object], message), data, self, to, wait), None, after=after
        )

    def every(
        self, *, seconds: float, when_busy: WhenBusy = WhenBusy.IGNORE
    ) -> Callable[[Callable[[Event[Self, float]], _R]], Callable[[Event[Self, float]], _R]]:
        """Call a function every simulated interval; first call follows one interval.

        event.data is the configured interval. Pause/alerts freeze it. Returning
        an Action uses normal busy ignore/restart rules. Missed sub-tick repeats
        are skipped; callbacks run at most once per tick. Stage closure stops it.
        """
        from ._timers import _interval, _register

        _open(self)
        seconds = _interval(seconds, when_busy)

        def decorate(
            callback: Callable[[Event[Self, float]], _R],
        ) -> Callable[[Event[Self, float]], _R]:
            _open(self)
            _register(self, _callback_handler(callback, None, when_busy), seconds)
            return callback

        return decorate

    def wait(self, seconds: float, *, after: Action | None = None) -> Action:
        """Schedule a simulation-time wait; zero yields until the next tick."""
        from ._operations import _wait
        from .geometry import _number

        seconds = _number(seconds, "seconds", minimum=0)
        return _admit(self, _wait(self, seconds), None, after=after)

    def join(self, first: Action, *rest: Action, after: Action | None = None) -> Action:
        """Wait for independent actions; canceling this join does not cancel them."""
        from ._commands import _join

        actions = (first, *rest)
        if any(action._stage is not self for action in actions):
            raise StageError("Join actions from the same stage")
        return _admit(self, _join(actions), None, after=after)

    def on_draw(self, callback: _Draw) -> _Draw:
        """Register a Canvas callback drawn above the scene, also while paused."""
        _open(self)
        _sync(callback, "draw")
        self._draws.append(callback)
        return callback

    def world_to_screen(self, point: Point) -> Point:
        """Convert world coordinates to centered screen coordinates used by GUI controls."""
        x, y = _point(point)
        cx, cy = self.camera
        return _point((x - cx, y - cy), "screen position")

    def screen_to_world(self, point: Point) -> Point:
        """Convert centered screen coordinates, such as mouse.position, to world coordinates."""
        x, y = _point(point)
        cx, cy = self.camera
        return _point((x + cx, y + cy), "world position")

    def to_screen(self, point: Point, *, world: bool = True) -> Point:
        """Convert centered coordinates to top-left screen pixels; world applies camera."""
        x, y = _point(point)
        cx, cy = self.camera if world else (0, 0)
        return self.width / 2 + x - cx, self.height / 2 - y + cy

    def from_screen(self, point: Point, *, world: bool = True) -> Point:
        """Convert top-left screen pixels to centered world or stage coordinates."""
        x, y = _point(point)
        cx, cy = self.camera if world else (0, 0)
        return x - self.width / 2 + cx, self.height / 2 - y + cy

    def alert(
        self,
        text: str,
        *,
        button_text: str = "OK",
        level: AlertLevel = AlertLevel.INFO,
        on_close: Callable[[Event[Self, None]], None] | None = None,
    ) -> None:
        """Show one nonblocking, screen-centered alert and pause gameplay.

        Requires a running stage; a second open alert raises StageError. Mouse or
        logical A dismisses it before invoking synchronous on_close(event) once.
        The callback receives this Stage as target/source and None as data.
        Existing user/automatic pause and ordinary button focus are preserved.
        Text wraps and oversized content is truncated to fit the window. Level
        changes presentation only. Stage closure discards the alert silently.
        """
        from ._alerts import _reset_input
        from .ui import _text

        if not self.running:
            raise StageError("Alerts require a running stage; use an on_start or event callback")
        if self._alert is not None:
            raise StageError("An alert is already open; close it before showing another")
        _text(text)
        _text(button_text, multiline=False)
        if not button_text.strip():
            raise ValueError("button_text must not be empty")
        if not isinstance(level, AlertLevel):
            raise TypeError("level must be an AlertLevel")
        if on_close is not None:
            _sync(on_close, "alert")
        callback = cast(Callable[[Event[Stage, None]], None] | None, on_close)
        self._alert = _Alert(text, button_text, level, callback)
        self._set_pause("alert", True)
        _reset_input(self)

    def pause(self) -> None:
        """Freeze simulation/audio. Input and drawing callbacks continue."""
        if not self.running:
            raise StageError("Pause requires a running stage")
        self._set_pause("user", True)

    def resume(self) -> None:
        """Remove user pause; automatic suspension may still keep the stage paused."""
        if not self.running:
            raise StageError("Resume requires a running stage")
        self._set_pause("user", False)

    def _set_pause(self, reason: str, paused: bool) -> None:
        before = self.paused
        if paused:
            self._pause_reasons.add(reason)
        else:
            self._pause_reasons.discard(reason)
        if before != self.paused:
            self._accumulator = 0
            self._last_wall = None
            if pygame.mixer.get_init() is not None:
                if self.paused:
                    pygame.mixer.pause()
                else:
                    pygame.mixer.unpause()

    def play(self, sound: Sound, *, volume: float = 1, loop: bool = False) -> Voice:
        """Play an OGG occurrence; raises AudioError if no device/channel is available."""
        if not self.running:
            raise StageError("Play sound after stage.run starts, inside a callback")
        self._voices[:] = [voice for voice in self._voices if not voice.finished]
        voice = _play(sound, _volume(volume), loop)
        if voice._channel is not None:
            voice._channel.set_volume(self.volume)
            if self.paused:
                voice._channel.pause()
        self._voices.append(voice)
        return voice

    def stop_sounds(self) -> None:
        """Stop and invalidate every current voice belonging to this stage."""
        for voice in self._voices:
            voice.stop()
        self._voices.clear()

    def stop(self) -> None:
        """End this stage; an IPython prompt call also releases its window immediately.

        Calling stop again is harmless. A closed stage cannot restart; make a new
        Stage instead. A call inside a game callback cleans up after that callback.
        """
        self._state = "closed"
        if self._task is not None:
            from ._ipython import _stop

            _stop(self)

    def run(self, *, interactive: bool = False, accelerated: bool = False) -> None:
        """Open a desktop window once; optionally keep a terminal IPython prompt usable.

        With accelerated=True, use SDL hardware drawing for simple sprite frames when
        available. Other frames use the software renderer in the same window. Hardware
        blending can round translucent pixels differently.

        With interactive=False (default), return after the window closes and
        resources are released. With interactive=True, return to terminal IPython
        immediately; edit actors at the prompt and call stop() to close the game.
        Switching to the terminal clears held input without suspending simulation.
        Minimized/hidden windows and pause() still suspend simulation and audio.

        IPython 9.x is optional and must use its full terminal prompt. Notebooks and
        plain Python shells do not support interactive=True. Long Python commands
        block the shared main thread. Raises StageError for unsupported contexts,
        reuse, conflicting event loops, or already-active native resources.

        """
        if not isinstance(accelerated, bool):
            raise TypeError("accelerated must be bool")
        if not isinstance(interactive, bool):
            raise TypeError("interactive must be bool")
        if interactive:
            from ._ipython import _start

            _start(self, accelerated=accelerated)
        else:
            from ._runtime import start

            start(self, accelerated=accelerated)


def _attach_actor(stage: Stage, actor: Actor) -> None:
    """Acquire a body and restart retained periodic bindings as one add operation."""
    from ._containment import _enforce
    from ._physics import _attach, _close, _retire
    from ._timers import _check_attach, _detach, _resume

    _check_attach(stage, actor)
    previous = actor._transform
    previous_world = stage._physics
    try:
        if stage._legacy_physics is not False and _role_for(actor, stage) is not BodyType.NONE:
            _attach(stage.physics, actor)
        if not isinstance(actor._transform, Body):
            _enforce(actor)
        actor._stage = stage
        _resume(stage, actor)
    except BaseException as error:
        actor._stage = None
        try:
            _detach(stage, actor)
        except BaseException as cleanup:  # noqa: BLE001 -- preserve failed admission, finish native cleanup
            error.add_note(f"Timer attachment rollback also failed: {cleanup!r}")
        try:
            if isinstance(actor._transform, Body):
                _retire(actor._transform)
        except BaseException as cleanup:  # noqa: BLE001 -- always restore detached placement
            error.add_note(f"Physics attachment rollback also failed: {cleanup!r}")
        actor._transform = previous
        if previous_world is None and stage._physics is not None:
            try:
                _close(stage._physics)
            except BaseException as cleanup:  # noqa: BLE001 -- retain both failures
                error.add_note(f"Physics world rollback failed: {cleanup!r}")
            finally:
                stage._physics = None
        raise


def _open(stage: Stage) -> None:
    if stage._state == "closed":
        raise StageError("This stage is closed")


def _actor(stage: Stage, value: object) -> Actor:
    if not isinstance(value, (Sprite, Puppet)) or value._stage is not stage:
        raise StageError("Add the actor to this stage before binding events")
    return cast(Actor, value)


def _binding(stage: Stage, actor: object, script: object, when_busy: WhenBusy) -> _Handler:
    target = _actor(stage, actor)
    if not isinstance(when_busy, WhenBusy):
        raise TypeError("Use WhenBusy.IGNORE or RESTART")
    if not isinstance(script, Script):
        raise TypeError("Bind a Script, not an actor-bound group")
    recipe = cast(Script[Actor], script)
    _snapshot(recipe, target)

    def start(event: Event[Stage | Actor, object]) -> _Command[Actor]:
        return _snapshot(recipe, _actor(stage, event.target))

    return _Handler(start, target, when_busy)


def _work_handler(stage: Stage, actor: Actor, work: object, when_busy: WhenBusy) -> _Handler:
    return (
        _binding(stage, actor, cast(object, work), when_busy)
        if isinstance(work, Script)
        else _callback_handler(work, actor, when_busy)
    )


def _callback_handler(callback: object, actor: Actor | None, when_busy: WhenBusy) -> _Handler:
    _sync(callback, "event")
    if not isinstance(when_busy, WhenBusy):
        raise TypeError("Use WhenBusy.IGNORE or RESTART")

    def start(event: Event[Stage | Actor, object]) -> None | Action | _Command[Actor]:
        result = cast(Callable[[object], object], callback)(event)
        if result is None or isinstance(result, Action):
            return result
        if isinstance(result, Script):
            if isinstance(event.target, Stage):
                raise TypeError(
                    "A Stage callback cannot return an unbound Script; return actor.act(script)"
                )
            return _snapshot(cast(Script[Actor], result), event.target)
        _reject_result(
            result,
            "Event callbacks must return None, a same-stage Action, or an actor-compatible Script",
        )
        return None

    return _Handler(start, actor, when_busy)


def _attached(actor: Actor) -> Stage:
    if actor._stage is None:
        raise StageError("Add the actor to a stage before registering events")
    _open(actor._stage)
    return actor._stage


def _sync(callback: object, kind: str) -> None:
    from inspect import isasyncgenfunction, iscoroutinefunction, isgeneratorfunction, unwrap

    if not callable(callback):
        raise TypeError(f"{kind} callbacks must be synchronous functions")
    function = unwrap(callback)
    for candidate in (function, unwrap(function.__call__)):
        if (
            iscoroutinefunction(candidate)
            or isasyncgenfunction(candidate)
            or isgeneratorfunction(candidate)
        ):
            raise TypeError(f"{kind} callbacks must be synchronous functions")


def _reject_result(result: object, message: str) -> None:
    from collections.abc import Coroutine, Generator

    error = TypeError(message)
    if isinstance(result, (Coroutine, Generator)):
        try:
            result.close()
        except BaseException as cleanup:  # noqa: BLE001 -- retain the contract failure when result cleanup fails
            error.add_note(f"Rejected callback result cleanup also failed: {cleanup!r}")
    raise error


def _check_callback_result(result: object, kind: str) -> None:
    if result is not None:
        _reject_result(
            result, f"{kind} callbacks must return None, not an Action, Script or coroutine"
        )


def _repeat_interval(value: float | None) -> float | None:
    from .geometry import _positive

    return None if value is None else _positive(value, "repeat")


def _gamepad_selection(stage: Stage, button: GamepadButton, gamepad: Gamepad | None) -> None:
    if not isinstance(button, GamepadButton):
        raise TypeError("Use a GamepadButton")
    if gamepad is not None and (not isinstance(gamepad, Gamepad) or gamepad._stage is not stage):
        raise StageError("Use a gamepad slot belonging to this stage")
