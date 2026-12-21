"""Positive typing and editor hover inspection surface for the synchronous API."""

from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import assert_type

from plocks import (
    Action,
    Actor,
    AnimationSheet,
    ArtPack,
    BodyType,
    Box,
    CastHit,
    CastTarget,
    Circle,
    Click,
    Collision,
    Contact,
    Ease,
    Edge,
    Effect,
    Event,
    GamepadButton,
    GamepadDown,
    GamepadPress,
    GamepadRelease,
    Image,
    Key,
    Message,
    Not,
    Puppet,
    Script,
    Sprite,
    Stage,
    TiledBackground,
    TiledMap,
    TileMap,
    distance,
)


def main() -> None:
    stage = Stage(physics=True)
    art = ArtPack("village.zip")
    assert_type(art.maps, tuple[str, ...])
    assert_type(art.image("hero", frame="idle"), Image)
    assert_type(art.sheet("hero"), AnimationSheet)
    assert_type(art.sheet().shape, Box | Circle | None)
    level = art.map()
    assert_type(level, TiledMap)
    level.update_tile("Grass", layer="Ground", collision="one_way", collides_with=None)
    assert_type(level.point("player_start"), tuple[float, float])
    stage.add(level, Sprite(art.image()))
    stage.remove(level)
    section = TileMap(["#"], {"#": "ground.png"}, tile_size=(32, 32))
    section.set_cell(row=0, column=0, tile="#")
    assert_type(
        section.update_tile(
            "#",
            collision="solid",
            body_group="floor",
            contact_with={"*": Contact(friction=0.5)},
            collides_with="player",
        ),
        None,
    )
    assert_type(section.collides_with["#"], frozenset[str])
    assert_type(section.join(section, direction="right"), TileMap)
    assert_type(section.extend(["#"]), TileMap)
    assert_type(section.extend(["#"], direction="right"), TileMap)
    scenery = TiledBackground("mountains.png", parallax=(0.2, 0))
    assert_type(scenery.parallax, tuple[float, float])
    scenery.parallax = (0.3, 0)
    assert_type(scenery.opacity, float)
    scenery.opacity = 0.5
    stage.add(scenery)
    stage.gamepads[0].map_key(Key.F, GamepadButton.B)
    stage.gamepads[0].map_key(Key.H, GamepadButton.Y)
    stage.gamepads[0].map_key(Key.LEFT, GamepadButton.LEFT)
    stage.gamepads[0].map_key(Key.SPACE, GamepadButton.A)
    hero = Sprite(Path("hero.png"), body_type=BodyType.NONE)
    person = Puppet.stick_figure()
    stage.add(hero)
    stage.add(person)
    assert_type(section.bounds.edges_at((0, 0)), frozenset[Edge])
    assert_type(section.bounds.edges_at(hero.position), frozenset[Edge])
    hero.keep_inside(section.bounds)
    person.keep_inside(stage.world_bounds)
    hero.keep_inside(None)
    person.keep_inside(None)
    assert_type(hero.touching_edge(), bool)
    assert_type(person.touching_edge(section.bounds), bool)

    @hero.on_edge()
    def reached_edge(event: Event[Sprite, frozenset[Edge]]) -> None:
        assert_type(event.target, Sprite)
        assert_type(event.data, frozenset[Edge])

    @person.on_edge(section.bounds)
    def puppet_edge(event: Event[Puppet, frozenset[Edge]]) -> None:
        assert_type(event.target, Puppet)

    hero.on_edge(script=Script().wait(0.1))
    hero.on_edge(section.bounds, hero.sequence().say("Level edge", seconds=0.2))
    person.on_edge(script=person.sequence().wait(0.1))
    assert_type(distance((0, 0), (3, 4)), float)
    assert_type(hero.distance_to(person), float)
    assert_type(hero.direction_to(person), float)
    assert_type(hero.can_see(person, distance=300), bool)
    assert_type(hero.clone_count, int)
    assert_type(stage.clone_count, int)
    assert_type(stage.remove_clones(), None)
    hero.body.walk(speed=-120)
    assert_type(hero.body.jump(height=80), bool)
    hero.body.collision_group = "player"
    hero.body.collides_with = {"enemy", "terrain"}
    assert_type(hero.body.collides_with, frozenset[str] | None)
    assert_type(hero.body.projectile, bool)
    assert_type(hero.move_cell(section, direction=90), Action)
    assert_type(hero.remove_after(seconds=2), Action)
    Script().walk(speed=10).jump(height=50).move_cell(section, direction=90).wait(2).remove()

    @stage.every(seconds=3)
    def periodic(event: Event[Stage, float]) -> None:
        assert_type(event.data, float)

    @hero.every(seconds=2)
    def sprite_periodic(event: Event[Sprite[None], float]) -> Action:
        assert_type(event.target, Sprite[None])
        assert_type(event.data, float)
        return event.target.say("Hello", seconds=0.5)

    @person.every(seconds=1)
    def puppet_periodic(event: Event[Puppet[None], float]) -> Script[Puppet]:
        assert_type(event.target, Puppet[None])
        return event.target.sequence().turn_right(10)

    assert_type(sprite_periodic, Callable[[Event[Sprite[None], float]], Action])
    assert_type(puppet_periodic, Callable[[Event[Puppet[None], float]], Script[Puppet]])

    @hero.on_collision
    def impact(event: Event[Sprite, Collision]) -> None:
        assert_type(event.data.target, CastTarget)
        assert_type(event.data.point, tuple[float, float])
        assert_type(event.data.normal, tuple[float, float])
        assert_type(event.data.cell, tuple[int, int] | None)
        assert_type(event.data.body_group, str | None)

    @hero.on_clone_start
    def clone_start(event: Event[Sprite, None]) -> None:
        assert_type(event.target, Sprite)

    @hero.on_clone_end
    def clone_end(event: Event[Sprite, None]) -> None:
        assert_type(event.target, Sprite)

    assert_type(person.direction_to(hero), float)
    assert_type(hero.direction_to((100, 50)), float)
    assert_type(hero.bounds.distance_to(person.bounds), float)
    hero.body.travel_along(speed=120, direction=90)
    assert_type(hero.body.can_travel(distance=10, ignore=(person,)), bool)
    assert_type(hero.body.ground_ahead(distance=4), bool)
    assert_type(hero.body_group, str)
    rule = Contact(friction=0, bounce=0.8)
    assert_type(
        Sprite(
            hero.image, body_type=BodyType.DYNAMIC, body_group="hero", contact_with={"*": rule}
        ).contact_with["*"],
        Contact,
    )
    stage.physics.contact("hero", "*", friction=0, drag=(120, 0))
    stage.physics.clear_contact("hero", "*")
    hit = stage.physics.raycast(hero.position, person.position, ignore=(hero,))
    assert_type(hit, CastHit | None)
    if hit is not None:
        assert_type(hit.target, CastTarget)
        assert_type(hit.point, tuple[float, float])
        assert_type(hit.cell, tuple[int, int] | None)
        assert_type(hit.body_group, str | None)

    patrol = Script(Sprite).repeat(10).glide_by(x=10, seconds=0.2).images((hero.image,), fps=5)
    hero.on_start(patrol)
    assert_type(hero.set_effect(Effect.COLOR, 20), Action)
    assert_type(person.change_effect(Effect.GHOST, by=10), Action)
    fade = hero.animate_effect(Effect.GHOST, to=100, seconds=1, easing=Ease.OUT)
    assert_type(fade, Action)
    assert_type(hero.clear_effects(after=fade), Action)
    assert_type(
        hero.sequence().set_effect(Effect.BRIGHTNESS, 50).wait(0.1).clear_effects(), Script[Sprite]
    )
    assert_type(person.sequence().animate_effect(Effect.WHIRL, to=180, seconds=1), Script[Puppet])
    Script().set_effect(Effect.GHOST, 20).change_effect(Effect.COLOR, by=10).clear_effects()
    hero.sequence().set_image(hero.image)
    person.repeat(2).poses((person.pose,), fps=2)
    common = Script().when(
        Not(GamepadDown(GamepadButton.LEFT, gamepad=stage.gamepads[0])), then=Script().wait(0.1)
    )
    hero.act(common)
    person.act(common)
    hero.image = (
        hero.image.trimmed(color="white")
        .flipped(horizontal=True)
        .cropped(x=0, y=0, width=8, height=8)
        .with_anchor(x=4, y=8)
        .rotated(90)
        .resized(width=16, height=16)
    )

    @hero.on_button_down(GamepadButton.A, gamepad=stage.gamepads[0])
    def jump(event: Event[Sprite, GamepadPress]) -> Action:
        actor = event.target
        up = actor.glide_by(y=100, seconds=0.3, easing=Ease.OUT)
        return actor.glide_by(y=-100, seconds=0.3, easing=Ease.IN, after=up)

    @hero.on_button_up(GamepadButton.A)
    def released(event: Event[Sprite, GamepadRelease]) -> None:
        assert_type(event.data.gamepad.is_down(GamepadButton.A), bool)

    assert_type(hero.body.drag, tuple[float, float])
    hero.body.drag = (600, 0)

    key_command = Message[GamepadPress]("button command")
    hero.on_broadcast(key_command)(jump)
    hero.broadcast(key_command, GamepadPress(stage.gamepads[0], GamepadButton.A), to=hero)

    steps = Message[int]("steps")

    @hero.on_broadcast(steps)
    def walk(event: Event[Sprite, int]) -> Script[Sprite]:
        return Script(Sprite).glide_by(x=event.data, seconds=1)

    @person.on_click
    def answer(event: Event[Puppet, Click]) -> Action:
        actor = event.target
        position, button = event.data
        return actor.say(f"Clicked {button.name} at {position}", seconds=1)

    @hero.on_update
    def move(event: Event[Sprite, float]) -> None:
        actor = event.target
        dt = event.data
        actor.x += 20 * dt

    ready = Message[None]("ready")

    @person.on_broadcast(ready)
    def wave(event: Event[Puppet, None]) -> Script[Puppet]:
        return event.target.sequence().set_pose(event.target.pose)

    @stage.on_broadcast(steps)
    def adjust_volume(event: Event[Stage, int]) -> None:
        event.target.volume = min(1.0, event.data / 100)

    person.body.shape = Box(20, 80)
    person.body.rotation_locked = True
    target: Actor = hero if stage.gamepads[0].is_down(GamepadButton.Y) else person
    target.wait(0.2)


@dataclass
class PlayerState:
    """Ordinary dataclass fields retain their types through the actor and its events."""

    health: int = 100
    speed: float = 1
    alive: bool = True
    coins: list[int] = field(default_factory=list[int])


@dataclass
class GameState:
    """Shared values belong directly to this Stage's own dataclass instance."""

    score: int = 0


def state_example() -> None:
    """State types follow Sprite, Puppet, Stage and their event receivers."""
    from plocks import Joint, Skeleton

    stage = Stage(state=GameState)
    stage.gamepads[0].map_key(Key.F, GamepadButton.B)
    stage.gamepads[0].map_key(Key.H, GamepadButton.Y)
    stage.gamepads[0].map_key(Key.LEFT, GamepadButton.LEFT)
    stage.gamepads[0].map_key(Key.SPACE, GamepadButton.A)
    hero = Sprite(Path("hero.png"), shape=Box(20, 40), state=PlayerState)
    person = Puppet(
        Skeleton({"root": Joint(parent=None)}),
        parts={"root": Path("hero.png")},
        shape=Box(20, 40),
        state=PlayerState,
    )
    assert_type(stage, Stage[GameState])
    assert_type(hero, Sprite[PlayerState])
    assert_type(person, Puppet[PlayerState])
    assert_type(Stage().state, None)
    assert_type(Stage(state=None).state, None)
    assert_type(Sprite(Path("hero.png")).state, None)
    assert_type(Sprite(Path("hero.png"), state=None).state, None)
    assert_type(Puppet(person.skeleton, parts=person.parts, shape=Box(20, 40)).state, None)
    assert_type(Puppet.stick_figure().state, None)

    @hero.on_edge()
    def player_edge(event: Event[Sprite[PlayerState], frozenset[Edge]]) -> None:
        assert_type(event.target.state.health, int)

    @person.on_edge()
    def stateful_puppet_edge(event: Event[Puppet[PlayerState], frozenset[Edge]]) -> None:
        assert_type(event.target.state.speed, float)

    def accept_broad(sprite: Sprite, shared_stage: Stage, puppet: Puppet) -> None:
        assert_type(sprite.state, object)
        assert_type(shared_stage.state, object)
        assert_type(puppet.state, object)

    accept_broad(hero, stage, person)
    stage.add(hero)
    stage.add(person)

    @hero.every(seconds=1)
    def stateful_periodic(event: Event[Sprite[PlayerState], float]) -> None:
        assert_type(event.target.state.health, int)
        event.target.state.health -= 1

    @person.every(seconds=2)
    def stateful_puppet_periodic(event: Event[Puppet[PlayerState], float]) -> None:
        assert_type(event.target.state.speed, float)

    @stage.every(seconds=3)
    def stateful_stage_periodic(event: Event[Stage[GameState], float]) -> None:
        assert_type(event.target.state.score, int)

    hero.state.health -= 1
    hero.state.speed = 0.5
    hero.state.coins.append(1)
    stage.state.score += 1
    health_changed = Message[int]("health changed")

    @hero.on_start
    def started(event: Event[Sprite[PlayerState], None]) -> Script[Sprite]:
        event.target.state.health = 100
        event.target.state.alive = True
        return hero.sequence().say("Ready!", seconds=1)

    @hero.on_click
    def clicked(event: Event[Sprite[PlayerState], Click]) -> None:
        event.target.state.health += 1

    @hero.on_broadcast(health_changed)
    def health(event: Event[Sprite[PlayerState], int]) -> None:
        event.target.state.health += event.data
        if event.target.state.health <= 0:
            event.target.state.alive = False

    hero.on_button_down(
        GamepadButton.Y,
        Script().wait(0.1).broadcast(health_changed, -10, to=hero),
        gamepad=stage.gamepads[0],
    )

    @person.on_button_down(GamepadButton.Y, gamepad=stage.gamepads[0])
    def puppet_key(event: Event[Puppet[PlayerState], GamepadPress]) -> None:
        event.target.state.health -= 1

    @person.on_start
    def puppet_start(event: Event[Puppet[PlayerState], None]) -> Script[Puppet]:
        event.target.state.alive = True
        event.target.state.health = 100
        return person.sequence().wait(0.1)

    @stage.on_start
    def stage_start(event: Event[Stage[GameState], None]) -> None:
        event.target.state.score = 0

    @stage.on_click
    def stage_click(event: Event[Stage[GameState], Click]) -> None:
        event.target.state.score += 1

    @stage.on_update
    def stage_update(event: Event[Stage[GameState], float]) -> None:
        event.target.state.score += 1


def imported_controls() -> None:
    """Exports and typed input preserve dataclass-specific receiver information."""
    from plocks import (
        GamepadButton,
        GamepadDown,
        GamepadLayout,
        GamepadPress,
        PixeloramaSheet,
        TiledMap,
    )

    stage = Stage(state=GameState, gamepad_count=2, gamepad_layout=GamepadLayout.XBOX)
    stage.gamepads[0].map_key(Key.F, GamepadButton.B)
    stage.gamepads[0].map_key(Key.H, GamepadButton.Y)
    stage.gamepads[0].map_key(Key.LEFT, GamepadButton.LEFT)
    stage.gamepads[0].map_key(Key.SPACE, GamepadButton.A)
    art = PixeloramaSheet(Path("hero.png"))
    level = TiledMap(Path("level.tmj"))
    hero = Sprite(art.frames[0], state=PlayerState)
    person = Puppet.stick_figure()
    stage.add(hero)
    stage.add(person)
    for layer in level.layers.values():
        stage.add(layer)
    hero.position = level.points["Spawns/start"]
    player = stage.gamepads[0]
    player.map_key(Key.SPACE, GamepadButton.A)
    player.map_right_stick(left=Key.A, right=Key.D)
    hero.images(art.frames, durations=art.durations)
    hero.sequence().images(art.frames, fps=10)
    hero.on_button_down(
        GamepadButton.B, hero.sequence().move(1), repeat=0.1, gamepad=stage.gamepads[0]
    )
    hero.on_button_down(GamepadButton.A, art.animation(), gamepad=player)

    @hero.on_button_down(GamepadButton.B, gamepad=player, repeat=0.2)
    def shoot(event: Event[Sprite[PlayerState], GamepadPress]) -> Script[Sprite]:
        assert_type(event.data, GamepadPress)
        assert_type(event.target.state, PlayerState)
        event.target.state.health -= 1
        return event.target.sequence().say(event.data.button.name, seconds=0.1)

    @stage.on_button_down(GamepadButton.START)
    def start(event: Event[Stage[GameState], GamepadPress]) -> None:
        event.target.state.score += event.data.gamepad.index

    @person.on_button_down(GamepadButton.A)
    def pose(event: Event[Puppet, GamepadPress]) -> Script[Puppet]:
        return event.target.sequence().set_pose(event.target.pose)

    person.on_button_down(GamepadButton.B, person.sequence().wait(1))
    stage.on_button_down(GamepadButton.X, hero, hero.sequence().wait(1), gamepad=player)
    hero.sequence().when(GamepadDown(GamepadButton.A, player), then=hero.sequence().move(1))


def interactive(stage: Stage) -> None:
    """The same typed stage supports optional live terminal authoring."""
    assert_type(stage.run(interactive=True), None)


def clone_example() -> None:
    """Clone results and cloned-event receivers retain their actor and dataclass types."""
    from plocks import Joint, Skeleton

    stage = Stage(physics=True)
    art = ArtPack("village.zip")
    assert_type(art.maps, tuple[str, ...])
    assert_type(art.image("hero", frame="idle"), Image)
    assert_type(art.sheet("hero"), AnimationSheet)
    assert_type(art.sheet().shape, Box | Circle | None)
    level = art.map()
    assert_type(level, TiledMap)
    level.update_tile("Grass", layer="Ground", collision="one_way", collides_with=None)
    assert_type(level.point("player_start"), tuple[float, float])
    stage.add(level, Sprite(art.image()))
    stage.remove(level)
    stage.gamepads[0].map_key(Key.F, GamepadButton.B)
    stage.gamepads[0].map_key(Key.H, GamepadButton.Y)
    stage.gamepads[0].map_key(Key.LEFT, GamepadButton.LEFT)
    stage.gamepads[0].map_key(Key.SPACE, GamepadButton.A)
    enemy = Sprite(Path("enemy.png"), state=PlayerState)
    person = Puppet(
        Skeleton({"root": Joint(None)}),
        parts={"root": Path("body.png")},
        state=PlayerState,
    )
    stage.add(enemy)
    stage.add(person)
    assert_type(enemy.clone(), Sprite[PlayerState])
    assert_type(person.clone(), Puppet[PlayerState])
    assert_type(enemy.clone().state.health, int)
    assert_type(person.clone().state.coins, list[int])
    assert_type(enemy.is_clone, bool)
    enemy.on_clone_start(enemy.sequence().wait(0.2))
    person.on_clone_start(person.sequence().wait(0.2))

    @enemy.on_clone_start
    def launched(event: Event[Sprite[PlayerState], None]) -> None:
        assert_type(event.target, Sprite[PlayerState])
        assert_type(event.data, None)
        event.target.body.velocity = (200, 0)
        event.target.state.coins = list(event.target.state.coins)

    @person.on_clone_start
    def animated(event: Event[Puppet[PlayerState], None]) -> Script[Puppet]:
        event.target.state.health = 50
        return event.target.sequence().wait(1)


def one_way_platforms() -> None:
    """Platform configuration remains fully typed through generic state and clones."""
    lift = Sprite("platform.png", body_type=BodyType.KINEMATIC, one_way=True)
    assert_type(lift.one_way, bool)
    assert_type(lift.clone().one_way, bool)
    terrain = TileMap(["P"], {"P": "platform.png"}, tile_size=(32, 16), one_way={"P"})
    assert_type(terrain.one_way, frozenset[str])


def automated_players() -> None:
    """Local computer players preserve typed state, events and logical samples."""
    from plocks import GamepadInput

    stage = Stage(gamepad_count=3, state=PlayerState)

    @stage.on_bot(gamepad=stage.gamepads[2])
    def opponent(event: Event[Stage[PlayerState], float]) -> GamepadInput:
        assert_type(event.target.state.health, int)
        return GamepadInput(left_stick=(0.5, 0))

    stage.run()


def gameplay_foundations() -> None:
    """Touch payloads retain state, paths compose, and mechanical/UI controls stay typed."""
    from plocks import Button, Hinge, Label, Motor, Point, ProgressBar, Rope, Spring

    stage = Stage(physics=True)
    art = ArtPack("village.zip")
    assert_type(art.maps, tuple[str, ...])
    assert_type(art.image("hero", frame="idle"), Image)
    assert_type(art.sheet("hero"), AnimationSheet)
    assert_type(art.sheet().shape, Box | Circle | None)
    level = art.map()
    assert_type(level, TiledMap)
    level.update_tile("Grass", layer="Ground", collision="one_way", collides_with=None)
    assert_type(level.point("player_start"), tuple[float, float])
    stage.add(level, Sprite(art.image()))
    stage.remove(level)
    hero = Sprite("hero.png", state=PlayerState)
    coin = Sprite("coin.png", state=PlayerState)
    stage.add(hero)
    stage.add(coin)

    @hero.on_touch(coin)
    def collect(event: Event[Sprite[PlayerState], Sprite[PlayerState]]) -> None:
        assert_type(event.target.state.health, int)
        assert_type(event.data.state.health, int)

    hero.on_touch_end(coin, hero.sequence().wait(0.1))
    world = TileMap(["...", ".#.", "..."], {"#": "tile.png"}, tile_size=(32, 32), solid={"#"})
    assert_type(world.cell_center(row=0, column=0), Point)
    route = world.find_path(start=hero.position, goal=(60, -60), actor=hero)
    assert_type(route, tuple[Point, ...] | None)
    if route is not None:
        assert_type(hero.follow_path(route), Action)
        assert_type(hero.sequence().follow_path(route), Script[Sprite])
    stage.follow(hero, bounds=world.bounds, smoothing=0.1)
    stage.unfollow()
    assert_type(stage.physics.rope((0, 100), hero), Rope)
    hinge = stage.physics.hinge(hero, coin)
    assert_type(hinge, Hinge)
    assert_type(hinge.motor(speed=30, max_torque=1000), Motor)
    assert_type(stage.physics.spring((0, 100), hero), Spring)
    assert_type(hero.body.sensor, bool)
    label = Label("Score: 0")
    bar = ProgressBar(value=100)
    button = Button("Continue")
    for control in (label, bar, button):
        stage.add(control)
    assert_type(stage.focused_button, Button | None)
    assert_type(stage.world_to_screen(hero.position), Point)
    assert_type(stage.screen_to_world(stage.mouse.position), Point)
    bar.follow(hero, offset=(0, 35))
    label.follow(hero)
    button.follow(coin)
    bar.unfollow()

    @button.on_click
    def resume(event: Event[Button, None]) -> None:
        assert_type(event.target, Button)
        assert_type(event.data, None)
        event.target.visible = False
        stage.resume()


def image_assets() -> None:
    """Images, anchors and typed custom loaders retain precise types."""
    from collections.abc import Mapping

    from plocks import Anchor, Image, ImageGrid, ImageMap, ImageSource

    image = Image("atlas.png", anchor=Anchor.BOTTOM_CENTER)
    assert_type(image.with_anchor(Anchor.TOP_CENTER), Image)
    assert_type(image.with_anchor((1, 2)), Image)
    assert_type(image.with_anchor(x=1, y=2), Image)

    def custom(atlas: Image) -> Mapping[str, Image]:
        return {"hero": atlas.cropped(0, 0, 16, 24).with_anchor(Anchor.BOTTOM_CENTER)}

    pictures = ImageMap(image, metadata=custom)
    assert_type(pictures["hero"], Image)
    assert_type(pictures.get("missing"), Image | None)
    grid = ImageGrid(image, frame_size=(16, 24))
    assert_type(grid.frames(anchor=Anchor.BOTTOM_CENTER), tuple[Image, ...])
    hero = Sprite(pictures["hero"])
    source: ImageSource = image
    hero.image = source
    assert_type(hero.images(grid.frames(), fps=10), Action)
    assert_type(hero.sequence().set_image(image).images(grid.frames(), fps=10), Script[Sprite])


def shape_images() -> None:
    """Generated assets need no author-side Pillow imports and retain ordinary Image types."""
    from plocks import Anchor, Image, ImageSource, Point

    assert_type(Image.rectangle(80, 20, color="green"), Image)
    assert_type(Image.circle(12, color=None, outline="white", outline_width=2), Image)
    assert_type(Image.ellipse(40, 24, color=(255, 0, 0, 128)), Image)
    assert_type(Image.triangle(32, 48, anchor=Anchor.BOTTOM_CENTER), Image)
    points: tuple[Point, ...] = ((0, 0), (24, 0), (12, 16))
    assert_type(Image.polygon(point for point in points), Image)
    image: ImageSource = Image.circle(16)
    hero = Sprite(image)
    assert_type(hero.image, Image)
    assert_type(hero.set_image(Image.triangle(32, 32).rotated(90)), Action)
    assert_type(hero.sequence().images((Image.circle(8), Image.circle(12)), fps=2), Script[Sprite])


def themed_ui() -> None:
    """Panels, live theme inheritance and alert callbacks retain their public target types."""
    from plocks import AlertLevel, Anchor, Button, Color, Label, Panel, ProgressBar, UITheme

    stage = Stage(state=PlayerState, ui_theme=UITheme(accent_color="orange"))
    panel = Panel(anchor=Anchor.TOP_LEFT, color=(20, 30, 40, 200))
    label = Label("Health", anchor=Anchor.TOP_LEFT)
    bar = ProgressBar(value=100, anchor=Anchor.CENTER_LEFT)
    button = Button("Lose 10 health")
    for child in (label, bar, button):
        panel.add(child)
    stage.add(panel)
    assert_type(panel.children, tuple[Label | Button | ProgressBar, ...])
    assert_type(label.color, Color)
    assert_type(label.size, int)
    assert_type(stage.ui_theme, UITheme)
    label.color = None
    label.size = None
    button.text_size = None
    bar.color = None

    def restart(event: Event[Stage[PlayerState], None]) -> None:
        assert_type(event.target.state.health, int)
        assert_type(event.data, None)
        event.target.state.health = 100

    @button.on_click
    def lose(event: Event[Button, None]) -> None:
        assert_type(event.target, Button)
        stage.alert("Game over", level=AlertLevel.ERROR, on_close=restart)
