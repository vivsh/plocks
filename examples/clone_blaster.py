"""Meteor Mail. Move your ship and fire star copies at falling rocks."""

from plocks import (
    BodyType,
    Circle,
    Collision,
    Event,
    GamepadButton,
    GamepadPress,
    Key,
    Label,
    ProgressBar,
    Sprite,
    Stage,
)
from plocks.art import items, scenery

stage = Stage(720, 440, background="#151831", physics=True, max_clones=40)
stage.physics.gravity = (0, 0)
player = stage.gamepads[0]
player.map_left_stick(left=Key.LEFT, right=Key.RIGHT)
player.map_key(Key.X, GamepadButton.B)
# Tiny copies of the star picture decorate the sky at different sizes.
for x, y, size in (
    (-300, 128, 9),
    (-205, 64, 6),
    (-65, 142, 8),
    (66, 103, 4),
    (190, 127, 6),
    (288, 96, 10),
    (260, -70, 4),
    (177, -29, 5),
    (-170, -56, 8),
    (-300, -74, 4),
    (-37, -81, 5),
    (74, -115, 6),
):
    stage.add(Sprite(items.star().resized(size, size), x=x, y=y, body_type=BodyType.NONE))
ship = Sprite(items.parachute().resized(55, 55), y=-137, body_type=BodyType.NONE)
shot = Sprite(
    items.star().resized(17, 17),
    y=1000,
    visible=False,
    projectile=True,
    shape=Circle(7),
    collision_group="star",
    collides_with="rock",
)
stage.add(ship)
stage.add(shot)
rocks: list[Sprite] = []
for x, y in ((-250, 116), (-125, 28), (0, 138), (125, 70), (250, 118)):
    rock = Sprite(
        scenery.boulder().resized(62, 43),
        x=x,
        y=y,
        body_type=BodyType.KINEMATIC,
        collision_group="rock",
        collides_with="star",
    )
    stage.add(rock)
    rocks.append(rock)
title = Label("METEOR MAIL    0 / 5 rocks cleared", position=(0, 190), size=28, color="#ffe78f")
stage.add(title)
# The meter above the ship fills as its five rocks are cleared.
progress = ProgressBar(maximum=len(rocks), width=50, height=8, color="#ffe78f")
stage.add(progress)
progress.follow(ship, offset=(0, ship.image.height / 2 + 10))
stage.add(Label("Arrows to move   ·   Hold X to fire stars", position=(0, -196), size=21))


@ship.on_update
def steer(event: Event[Sprite, float]) -> None:
    ship.x = max(-320, min(320, ship.x + player.left_stick[0] * 290 * event.data))
    for rock in rocks:
        rock.y -= 32 * event.data
        if rock.y < -105:
            rock.y = 148


@ship.on_button_down(GamepadButton.B, repeat=0.17)
def fire(event: Event[Sprite, GamepadPress]) -> None:
    if not rocks:
        return
    star = shot.clone()
    star.visible = True
    star.position = (ship.x, ship.y + 28)
    star.body.velocity = (0, 570)
    star.remove_after(seconds=0.8)


@shot.on_collision(groups="rock")
def hit(event: Event[Sprite, Collision]) -> None:
    rock = event.data.target
    if isinstance(rock, Sprite) and rock in rocks:
        rocks.remove(rock)
        rock.remove()
        progress.value = progress.maximum - len(rocks)
        title.text = f"METEOR MAIL    {5 - len(rocks)} / 5 rocks cleared"
    event.target.remove()
    if not rocks:
        ship.say("The sky is clear!", seconds=2)


if __name__ == "__main__":
    stage.run()
