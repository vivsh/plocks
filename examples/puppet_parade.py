"""Kite Parade. Pose a puppet made from ordinary library pictures."""

from plocks import Anchor, Button, Event, Joint, Label, Puppet, Skeleton, Sprite, Stage, TileMap
from plocks.art import characters, items, scenery, tiles

stage = Stage(720, 440, background="#315b68")
stage.add(TileMap(["p" * 16] * 2, {"p": tiles.parquet()}, tile_size=(45, 32), x=-360, y=-121))
for x, y, picture in (
    (-240, -76, scenery.sunflower()),
    (234, -79, scenery.rosebush()),
    (-250, 104, scenery.cloud()),
    (223, 116, scenery.cloud()),
):
    stage.add(Sprite(picture, x=x, y=y))
# The scarf and kite turn around their own pivots, then follow the body.
rig = Skeleton(
    {
        "body": Joint(None),
        "kite": Joint("body", offset=(54, 25)),
        "ribbon": Joint("kite", offset=(0, -38)),
    }
)
performer = Puppet(
    rig,
    parts={
        "body": characters.rabbit().resized(107, 124),
        "kite": items.kite().resized(54, 68),
        "ribbon": items.medal().resized(22, 29).with_anchor(Anchor.TOP_CENTER),
    },
)
performer.position = (-20, -99)
stage.add(performer)
rest = rig.rest_pose()
left = rest.with_angles({"body": -12, "kite": -28, "ribbon": 25})
right = rest.with_angles({"body": 12, "kite": 28, "ribbon": -25})
bow_pose = rest.with_angles({"body": 24, "kite": 28, "ribbon": -14})
stage.add(Label("KITE PARADE", position=(0, 188), size=34, color="#fff5c4"))
stage.add(
    Label("Choose a pose for the rabbit and its kite.", position=(0, 142), size=23, color="#e6f5ef")
)
sway = Button("Sway", position=(-90, -186), width=140)
bow = Button("Bow", position=(90, -186), width=140)
stage.add(sway)
stage.add(bow)


@performer.on_start
def welcome(event: Event[Puppet, None]) -> None:
    event.target.poses((rest, left, right, rest), fps=2)


@sway.on_click
def move_left_right(event: Event[Button, None]) -> None:
    performer.poses((performer.pose, left, right, rest), fps=2)


@bow.on_click
def take_a_bow(event: Event[Button, None]) -> None:
    performer.poses((performer.pose, bow_pose, rest), fps=1.5)


if __name__ == "__main__":
    stage.run()
