"""Sky Post. Choose a delivery route and watch the bird fly it in order."""

from plocks import Button, Ease, Event, Label, Sprite, Stage
from plocks.art import characters, items, scenery

stage = Stage(720, 440, background="#badfed")
for x, y, width in (
    (-245, 107, 143),
    (-31, 65, 95),
    (239, 107, 143),
    (-214, -51, 108),
    (89, 132, 79),
    (29, -122, 155),
):
    stage.add(Sprite(scenery.cloud().resized(width, 48), x=x, y=y, layer=-3))
bird = Sprite(characters.bird().resized(72, 55), x=-270, y=-54)
stage.add(bird)
for x, y, label in ((-270, -115, "Post office"), (225, 53, "High nest"), (230, -87, "Low nest")):
    stage.add(Sprite(scenery.mailbox().resized(51, 57), x=x, y=y))
    stage.add(Label(label, position=(x, y - 39), size=20, color="#123951"))
stage.add(Sprite(items.scroll(), x=-319, y=190))
stage.add(Label("SKY POST", position=(-226, 190), size=34, color="#123951"))
stage.add(
    Label(
        "Send a letter. The bird will fly the route and come home.",
        position=(21, 154),
        size=22,
        color="#123951",
    )
)
high = Button("High nest", position=(-90, -182), width=150)
low = Button("Low nest", position=(90, -182), width=150)
for button in (high, low):
    stage.add(button)


def deliver(height: float, name: str) -> None:
    # Each instruction waits for the one above it before starting.
    bird.stop()
    route = bird.sequence()
    route.glide_to(x=0, y=height + 65, seconds=0.7, easing=Ease.OUT)
    route.glide_to(x=228, y=height, seconds=0.65, easing=Ease.IN)
    route.say(f"Letter for {name}!", seconds=1.1)
    route.glide_to(x=-270, y=-54, seconds=1.15, easing=Ease.IN_OUT)
    bird.act(route)


@high.on_click
def high_nest(event: Event[Button, None]) -> None:
    deliver(88, "High Nest")


@low.on_click
def low_nest(event: Event[Button, None]) -> None:
    deliver(-33, "Low Nest")


if __name__ == "__main__":
    stage.run()
