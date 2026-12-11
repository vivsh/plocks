"""Signal Station. Remember a short color sequence and send it back."""

from random import choice

from plocks import Button, Effect, Event, Label, Message, Sprite, Stage, TileMap
from plocks.art import characters, items, tiles

stage = Stage(720, 440, background="#17263c")
stage.add(TileMap(["b" * 12] * 2, {"b": tiles.blue_mosaic()}, tile_size=(60, 38), x=-360, y=-124))
robot = Sprite(characters.robot().resized(90, 97), x=-231, y=14)
stage.add(robot)
beacons = {
    "red": Sprite(items.heart().resized(54, 48), x=-71, y=50),
    "gold": Sprite(items.star().resized(54, 54), x=62, y=50),
    "purple": Sprite(items.gem().resized(54, 42), x=195, y=50),
}
for beacon in beacons.values():
    stage.add(beacon)
title = Label("SIGNAL STATION", position=(0, 188), size=31, color="#b8e2ff")
status = Label("Start a round, watch the signal, then send it back.", position=(0, 135), size=22)
stage.add(title)
stage.add(status)
start = Button("Start round", position=(0, -170), width=162)
stage.add(start)
answer = Message[str]("a color from the player")
sequence = ["red", "gold", "purple"]
entered: list[str] = []
ready_at = float("inf")


def forward(color: str) -> None:
    stage.broadcast(answer, color)


def color_button(color: str, x: float) -> None:
    button = Button(color.title(), position=(x, -39), width=108)
    stage.add(button)

    @button.on_click
    def press(event: Event[Button, None]) -> None:
        forward(color)


for color, beacon in beacons.items():
    color_button(color, beacon.x)


@start.on_click
def watch(event: Event[Button, None]) -> None:
    global ready_at
    if stage.time < ready_at < float("inf"):
        return
    entered.clear()
    sequence[:] = [choice(tuple(beacons)) for _ in range(3)]
    ready_at = stage.time + 2.1
    status.text = "Watch the robot call out three colors."
    script = robot.sequence()
    for color in sequence:
        script.say(color.title(), seconds=0.48).wait(0.2)
    robot.act(script)


@stage.on_broadcast(answer)
def check(event: Event[Stage, str]) -> None:
    global ready_at
    if stage.time < ready_at:
        return
    color = event.data
    beacon = beacons[color]
    flash = beacon.animate_effect(Effect.BRIGHTNESS, to=55, seconds=0.1)
    beacon.animate_effect(Effect.BRIGHTNESS, to=0, seconds=0.2, after=flash)
    if color != sequence[len(entered)]:
        status.text = "That color was out of order. Start another round."
        ready_at = float("inf")
        return
    entered.append(color)
    status.text = f"Correct signals: {len(entered)} / 3"
    if len(entered) == len(sequence):
        status.text = "Signal received! You got all three."
        ready_at = float("inf")


if __name__ == "__main__":
    stage.run()
