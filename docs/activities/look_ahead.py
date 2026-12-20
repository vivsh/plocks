"""An enemy patrols a ledge and uses a ray to look for the player."""

from plocks import (
    BodyType,
    Canvas,
    Event,
    Image,
    Key,
    Label,
    Sprite,
    Stage,
    TileMap,
)

stage = Stage(width=480, height=360, background="midnightblue")
player = stage.gamepads[0]
player.map_left_stick(left=Key.LEFT, right=Key.RIGHT)
tile = 32
platform_top = -32
wall_rows = 5
world = TileMap(
    ["#.............#"] * wall_rows
    + ["#===========..#", "#.............#", "#.............#", "###############"],
    {
        "#": Image.rectangle(tile, tile, color="slategray"),
        "=": Image.rectangle(tile, tile, color="steelblue"),
    },
    tile_size=(tile, tile),
    solid={"#"},
    one_way={"="},
    x=-240,
    y=platform_top + wall_rows * tile,
)
stage.add(world)
hero = Sprite(
    Image.rectangle(20, 32, color="orange"), x=-120, y=platform_top + 16, body_type=BodyType.DYNAMIC
)
enemy = Sprite(
    Image.rectangle(20, 32, color="skyblue"), x=40, y=platform_top + 16, body_type=BodyType.DYNAMIC
)
for actor in (hero, enemy):
    stage.add(actor)
    actor.body.rotation_locked = True
hint = Label("Arrows: walk. The blue enemy checks ahead.", position=(0, 150), size=18)
stage.add(hint)


def can_step(distance: float, direction: float) -> bool:
    body = enemy.body
    return body.can_travel(distance=distance, direction=direction) and body.ground_ahead(
        distance=distance, direction=direction
    )


def patrol(dt: float) -> None:
    body = enemy.body
    if not body.grounded:
        return

    speed = 80
    step = speed * dt + 2
    heading = enemy.direction
    # Try the other way at a wall or a drop. Stop if both sides are blocked.
    if not can_step(step, heading):
        heading = (heading + 180) % 360
        if not can_step(step, heading):
            body.walk(speed=0)
            return
        enemy.direction = heading
    body.walk(speed=speed if heading == 90 else -speed)


@stage.on_update
def update(event: Event[Stage, float]) -> None:
    hero.body.walk(speed=player.left_stick[0] * 120)
    patrol(event.data)
    # The ray ignores its owner. A hit on the hero means no wall is in the way.
    hit = stage.physics.raycast(enemy.position, hero.position, ignore=(enemy,))
    sees_hero = hit is not None and hit.target is hero and enemy.distance_to(hero) < 180
    hint.text = "I see you!" if sees_hero else "Arrows: walk. The enemy checks ahead."


@stage.on_draw
def draw(canvas: Canvas) -> None:
    # A fixed camera makes world coordinates and overlay coordinates coincide.
    canvas.line(enemy.position, hero.position, color="gold", width=1)


if __name__ == "__main__":
    stage.run()
