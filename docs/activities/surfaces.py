"""Push a ball across grass, ice, mud and a trampoline."""

from plocks import (
    BodyType,
    Circle,
    Contact,
    Event,
    GamepadButton,
    GamepadPress,
    Key,
    Label,
    Sprite,
    Stage,
    TileMap,
)
from plocks.art import items, tiles

stage = Stage(720, 360, background="#b5def4")
player = stage.gamepads[0]
player.map_key(Key.LEFT, GamepadButton.LEFT)
player.map_key(Key.RIGHT, GamepadButton.RIGHT)
player.map_key(Key.SPACE, GamepadButton.A)

# Each letter is a different kind of floor. Give each kind a body group.
floor = TileMap(
    ["ggggiiiiimmmmmtttt"],
    {
        "g": tiles.grass(),
        "i": tiles.ice(),
        "m": tiles.mud(),
        "t": tiles.platform(),
    },
    tile_size=(40, 40),
    solid={"g", "i", "m", "t"},
    x=stage.world_bounds.left,
    y=-120,
)
# One rule for each kind of tile, applied wherever its letter appears.
floor.update_tile("g", body_group="grass", contact_with={"*": Contact(friction=0.5)})
floor.update_tile("i", body_group="ice", contact_with={"*": Contact(friction=0)})
floor.update_tile("m", body_group="mud", contact_with={"*": Contact(drag=(450, 0))})
floor.update_tile("t", body_group="trampoline", contact_with={"*": Contact(bounce=0.9)})
stage.add(floor)

ball = Sprite(
    items.soccer_ball().resized(36, 36),
    body_type=BodyType.DYNAMIC,
    body_group="ball",
    shape=Circle(16),
)
stage.add(ball)
ball.body.rotation_locked = True
ball.position = (-290, floor.y + 16)
ball.keep_inside(stage.world_bounds)

stage.add(Label("SURFACE LAB", position=(0, 145), size=32, color="#1e4961"))
stage.add(Label("Left/Right: push    Space: hop", position=(0, 106), color="#1e4961"))
for text, column in (("Grass", 1), ("Ice", 6), ("Mud", 11), ("Trampoline", 15)):
    x, _ = floor.cell_center(row=0, column=column)
    stage.add(Label(text, position=(x, floor.y - 52), size=20, color="#1e4961"))

speed_label = Label("Speed: 0", position=(0, 65), color="#1e4961")
stage.add(speed_label)


@ball.on_button_down(GamepadButton.LEFT)
def push_left(event: Event[Sprite, GamepadPress]) -> None:
    event.target.body.impulse(x=-150)


@ball.on_button_down(GamepadButton.RIGHT)
def push_right(event: Event[Sprite, GamepadPress]) -> None:
    event.target.body.impulse(x=150)


@ball.on_button_down(GamepadButton.A)
def hop(event: Event[Sprite, GamepadPress]) -> None:
    event.target.body.jump(height=85)


@ball.on_update
def show_speed(event: Event[Sprite, float]) -> None:
    speed_label.text = f"Speed: {abs(event.target.body.velocity[0]):.0f}"


if __name__ == "__main__":
    stage.run()
