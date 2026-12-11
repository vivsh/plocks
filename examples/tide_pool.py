"""Tide Pool Dash. Two players race to carry shells back to their shores."""

from plocks import Event, Key, Label, Point, Sprite, Stage, TileMap
from plocks.art import characters, items, scenery, tiles

stage = Stage(720, 440, background="#12364d", gamepad_count=2)
left, right = stage.gamepads
left.map_left_stick(left=Key.A, right=Key.D, up=Key.W, down=Key.S)
right.map_left_stick(left=Key.LEFT, right=Key.RIGHT, up=Key.UP, down=Key.DOWN)
shore = TileMap(
    ["sswwwwwwwwwwwwss"] * 8,
    {"s": tiles.sand(), "w": tiles.water()},
    tile_size=(45, 40),
    x=-360,
    y=155,
)
stage.add(shore)
for x, y, picture in (
    (-212, 67, scenery.coral()),
    (133, -90, scenery.seaweed()),
    (63, 109, scenery.tide_pool()),
    (232, 66, scenery.fern()),
    (-124, -85, scenery.reeds()),
):
    stage.add(Sprite(picture, x=x, y=y))
crab = Sprite(characters.crab(), x=-290)
turtle = Sprite(characters.turtle(), x=290)
stage.add(crab)
stage.add(turtle)
shell_picture = items.blue_shell()
shell = Sprite(shell_picture)
stage.add(shell)
points = {crab: 0, turtle: 0}
carrier: Sprite[None] | None = None
spots: tuple[Point, ...] = ((-14, 19), (-96, 98), (89, -97), (21, 102), (-82, -36))
next_spot = 1
shell.position = spots[0]
title = Label("TIDE POOL DASH     Crab 0  ·  Turtle 0", position=(0, 187), size=29, color="#c4f5ee")
help_text = Label(
    "Crab: WASD    ·    Turtle: arrows    ·    Bring shells to your own shore",
    position=(0, -196),
    size=20,
)
stage.add(title)
stage.add(help_text)


@stage.on_update
def race(event: Event[Stage, float]) -> None:
    global carrier, next_spot
    if max(points.values()) == 3:
        return
    for swimmer, controller in ((crab, left), (turtle, right)):
        x, y = controller.left_stick
        dt = event.data
        swimmer.x = max(-327, min(327, swimmer.x + x * 180 * dt))
        swimmer.y = max(-124, min(120, swimmer.y + y * 180 * dt))
        if carrier is None and swimmer.touching(shell):
            carrier = swimmer
    if carrier is None:
        return
    shell.position = (carrier.x, carrier.y + 42)
    if (carrier is crab and crab.x < -274) or (carrier is turtle and turtle.x > 274):
        points[carrier] += 1
        title.text = f"TIDE POOL DASH     Crab {points[crab]}  ·  Turtle {points[turtle]}"
        if points[carrier] == 3:
            help_text.text = "Crab wins!" if carrier is crab else "Turtle wins!"
            return
        carrier = None
        shell.position = spots[next_spot % len(spots)]
        next_spot += 1


if __name__ == "__main__":
    stage.run()
