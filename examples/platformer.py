"""Sky Steps. Use the arrows to run, Space to jump, and R to restart."""

from plocks import (
    AlertLevel,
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

for x, y in ((-255, 125), (15, 153), (258, 113), (554, 145), (730, 100)):
    stage.add(Sprite(scenery.cloud().resized(134, 58), x=x, y=y, layer=-5, body_type=BodyType.NONE))
for x, y, picture in (
    (-322, -145, scenery.fir_tree()),
    (0, -145, scenery.tree()),
    (384, -145, scenery.bush()),
    (690, -145, scenery.tree()),
):
    stage.add(Sprite(picture, x=x, y=y, layer=-3, body_type=BodyType.NONE))

# Dots are gaps. The grass platforms are part of the same level as the soil.
world = TileMap(
    rows=[
        "." * 19 + "gggg" + "." * 14,
        "." * 14 + "ggg" + "." * 20,
        "." * 8 + "gggg" + "." * 25,
        "ggggggg....gggg...ggggggggggggggggggg",
        "ddddddd....dddd...ddddddddddddddddddd",
    ],
    palette={"g": tiles.grass(), "d": tiles.dirt()},
    tile_size=(32, 32),
    x=-360,
    y=-48,
    solid={"g", "d"},
)
stage.add(world)
hero = Sprite(characters.fox(), x=-268, y=-143, shape=Box(34, 42, center=(0, 21)))
flag = Sprite(items.flag(), x=760, y=-128, body_type=BodyType.NONE)
for actor in (flag, hero):
    stage.add(actor)
hero.body.rotation_locked = True
stage.follow(hero, offset=(-100, 0), bounds=Bounds(-360, -220, 824, 220))
stage.add(Label("SKY STEPS  /  Reach the flag", position=(0, 196), color="#173b4d", size=27))
footer = Panel(position=(0, -202), width=720, height=36, color="#173b4d")
footer.add(Label("Arrows to run   ·   Space to jump   ·   R to reset", size=21))
stage.add(footer)


def restart() -> None:
    hero.position = (-268, -143)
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
