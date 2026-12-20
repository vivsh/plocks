"""Sky Steps. Use the arrows to run, Space to jump, and R to restart."""

from plocks import (
    AlertLevel,
    Anchor,
    BodyType,
    Bounds,
    Box,
    Event,
    GamepadButton,
    GamepadPress,
    Key,
    Label,
    Panel,
    Sprite,
    Stage,
    TileMap,
)
from plocks.art import characters, items, scenery, tiles

stage = Stage(720, 440, background="#a6daf0", physics=True)
player = stage.gamepads[0]
player.map_left_stick(left=Key.LEFT, right=Key.RIGHT)
player.map_key(Key.R, GamepadButton.SELECT)
stage.physics.gravity = (0, -720)

# Dots are gaps. The grass platforms are part of the same level as the soil.
tile = 32
view = stage.world_bounds
world = TileMap(
    rows=[
        "." * 19 + "gggg" + "." * 14,
        "." * 14 + "ggg" + "." * 20,
        "." * 8 + "gggg" + "." * 25,
        "ggggggg....gggg...ggggggggggggggggggg",
        "ddddddd....dddd...ddddddddddddddddddd",
    ],
    palette={"g": tiles.grass(), "d": tiles.dirt()},
    tile_size=(tile, tile),
    x=view.left,
    y=-48,
    solid={"g", "d"},
)
stage.add(world)
# Put the fox's feet on the first platform and the flag on the last one.
start_x, ground_center = world.cell_center(row=3, column=2)
ground_top = ground_center + tile / 2
start = (start_x, ground_top)
finish_x, _ = world.cell_center(row=3, column=35)
hero = Sprite(characters.fox(), shape=Box(34, 42, center=(0, 21)))
hero.position = start
flag = Sprite(
    items.flag().with_anchor(Anchor.BOTTOM_CENTER),
    x=finish_x,
    y=ground_top,
    body_type=BodyType.NONE,
)
stage.add(hero)
stage.add(flag)
hero.body.rotation_locked = True

cloud = scenery.cloud().resized(134, 58)
for x in range(-240, int(world.bounds.right), 240):
    stage.add(Sprite(cloud, x=x, y=120, layer=-1, body_type=BodyType.NONE))

camera_bounds = Bounds(world.bounds.left, view.bottom, world.bounds.right, view.top)
stage.follow(hero, offset=(-100, 0), bounds=camera_bounds)
stage.add(Label("SKY STEPS  /  Reach the flag", position=(0, 196), color="#173b4d", size=27))
# Keep the name above the fox, even while it jumps and the camera scrolls.
name = Label("Fox", size=18, color="#173b4d")
stage.add(name)
name.follow(hero, offset=(0, hero.image.height + 10))
footer = Panel(position=(0, -202), width=720, height=36, color="#173b4d")
footer.add(Label("Arrows to run   ·   Space to jump   ·   R to reset", size=21))
stage.add(footer)


def restart() -> None:
    hero.position = start
    hero.body.velocity = (0, 0)


@hero.on_update
def walk(event: Event[Sprite, float]) -> None:
    actor = event.target
    actor.body.walk(speed=player.left_stick[0] * 220)
    if actor.y < -330 or actor.x < -400:
        restart()


@hero.on_button_down(GamepadButton.A)
def jump(event: Event[Sprite, GamepadPress]) -> None:
    event.target.body.jump(height=116)


@hero.on_button_down(GamepadButton.SELECT)
def reset(event: Event[Sprite, GamepadPress]) -> None:
    restart()


@hero.on_touch(flag)
def finish(event: Event[Sprite, Sprite]) -> None:

    def play_again(event: Event[Stage, None]) -> None:
        restart()

    stage.alert("You reached the flag!", level=AlertLevel.SUCCESS, on_close=play_again)


if __name__ == "__main__":
    stage.run()
