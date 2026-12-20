"""Swing Lab: a physical rope, one ball, and a safe landing."""

from plocks import (
    Anchor,
    BodyType,
    Button,
    Canvas,
    Circle,
    Event,
    GamepadButton,
    GamepadPress,
    Image,
    Key,
    Label,
    Panel,
    Sprite,
    Stage,
    UITheme,
)

# Keep the camera fixed so the whole swing and its controls stay in view.
stage = Stage(
    width=640,
    height=400,
    background="#172536",
    ui_theme=UITheme(accent_color="gold", button_color="#315263"),
)
player = stage.gamepads[0]
stage.physics.gravity = (0, -500)
player.map_key(Key.R, GamepadButton.B)
ball = Sprite(
    Image.circle(16, color="gold", outline="orange", outline_width=2),
    x=80,
    y=-20,
    shape=Circle(16),
    body_type=BodyType.DYNAMIC,
)
floor = Sprite(Image.rectangle(620, 20, color="steelblue"), y=-170, body_type=BodyType.STATIC)
stage.add(ball)
stage.add(floor)
rope = stage.physics.rope((0, 100), ball, length=150)
hint = Label(
    "Space: cut the rope. R: try again.", position=(-300, 180), anchor=Anchor.TOP_LEFT, size=22
)
tools = Panel(position=(300, -85), width=180, height=110, anchor=Anchor.TOP_RIGHT)
cut = Button("Cut rope", width=150)
tools.add(cut)
stage.add(hint)
stage.add(tools)


@stage.on_button_down(GamepadButton.A, gamepad=player)
def release(event: Event[Stage, GamepadPress]) -> None:
    rope.disconnect()


@cut.on_click
def click_cut(event: Event[Button, None]) -> None:
    rope.disconnect()
    stage.focus(None)


@stage.on_button_down(GamepadButton.B, gamepad=player)
def reset(event: Event[Stage, GamepadPress]) -> None:
    global rope
    # Remove the old link before moving the ball back to its starting place.
    rope.disconnect()
    ball.position = (80, -20)
    ball.body.velocity = (0, 0)
    ball.body.angular_velocity = 0
    rope = stage.physics.rope((0, 100), ball, length=150)


@stage.on_draw
def draw(canvas: Canvas) -> None:
    canvas.connection(rope, color="#ffe09a", width=3)
    canvas.circle((0, 100), 6, color="#ffe09a")


if __name__ == "__main__":
    stage.run()
