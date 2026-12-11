"""Lighthouse Delivery. Cut the rope when the parcel is above the pier."""

from plocks import (
    Anchor,
    BodyType,
    Box,
    Button,
    Canvas,
    Circle,
    Collision,
    Event,
    GamepadButton,
    GamepadPress,
    Key,
    Label,
    Sprite,
    Stage,
    TileMap,
)
from plocks.art import items, scenery, tiles

stage = Stage(720, 440, background="#1c485e", physics=True)
stage.physics.gravity = (0, -440)
stage.gamepads[0].map_key(Key.R, GamepadButton.SELECT)
for x, y in ((-270, 115), (235, 126), (62, 74)):
    stage.add(Sprite(scenery.cloud(), x=x, y=y, body_type=BodyType.NONE))
stage.add(TileMap(["w" * 18] * 2, {"w": tiles.water()}, tile_size=(40, 26), x=-360, y=-166))
stage.add(
    Sprite(
        scenery.lighthouse().resized(95, 124).with_anchor(Anchor.BOTTOM_CENTER),
        x=256,
        y=-160,
        body_type=BodyType.NONE,
    )
)
pier = Sprite(
    tiles.platform().resized(142, 24),
    x=164,
    y=-154,
    body_type=BodyType.STATIC,
    shape=Box(142, 24),
    collision_group="pier",
)
parcel = Sprite(items.crate().resized(42, 42), x=-194, y=30, shape=Circle(19))
for actor in (pier, parcel):
    stage.add(actor)
hook = (-28, 102)
rope = stage.physics.rope(hook, parcel, length=183)
label = Label("LIGHTHOUSE DELIVERY", position=(0, 190), size=30, color="#fff3bd")
hint = Label("Space or Cut rope to drop the parcel. R resets.", position=(0, -198), size=21)
cut = Button("Cut rope", position=(268, 56), width=128)
for widget in (label, hint, cut):
    stage.add(widget)


def reset() -> None:
    global rope
    rope.disconnect()
    parcel.position = (-194, 30)
    parcel.body.velocity = (0, 0)
    parcel.body.angular_velocity = 0
    rope = stage.physics.rope(hook, parcel, length=183)
    hint.text = "Space or Cut rope to drop the parcel. R resets."


@cut.on_click
def cut_with_mouse(event: Event[Button, None]) -> None:
    rope.disconnect()


@stage.on_button_down(GamepadButton.A)
def release(event: Event[Stage, GamepadPress]) -> None:
    rope.disconnect()


@stage.on_button_down(GamepadButton.SELECT)
def reset_with_key(event: Event[Stage, GamepadPress]) -> None:
    reset()


@parcel.on_collision(groups="pier")
def delivered(event: Event[Sprite, Collision]) -> None:
    hint.text = "Parcel delivered! Press R to try again."


@parcel.on_update
def check_water(event: Event[Sprite, float]) -> None:
    if event.target.y < -218:
        reset()
        hint.text = "Splash! Try dropping closer to the pier."


@stage.on_draw
def draw(canvas: Canvas) -> None:
    canvas.connection(rope, color="#f4d284", width=3)
    canvas.circle(hook, 6, color="#f4d284")


if __name__ == "__main__":
    stage.run()
