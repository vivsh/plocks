"""Moss Maze. Click a path through the garden to collect three lanterns."""

from plocks import Click, Event, Label, MouseButton, Sprite, Stage, TileMap
from plocks.art import characters, items, tiles

stage = Stage(720, 440, background="#172f2d")
world = TileMap(
    [
        "###############",
        "#.....#.......#",
        "#.###.#.#####.#",
        "#.#...#.....#.#",
        "#.#.#####.#.#.#",
        "#.#.......#...#",
        "#.#######.###.#",
        "#.............#",
        "###############",
    ],
    {"#": tiles.moss(), "p": tiles.straw_mat()},
    tile_size=(40, 36),
    x=-300,
    y=154,
    solid={"#"},
)
# Every empty tile becomes a path tile. Walls keep their own pattern.
for row in range(9):
    for column in range(15):
        if world.get_tile(row=row, column=column) is None:
            world.set_tile(row=row, column=column, tile="p")
stage.add(world)
hero = Sprite(characters.explorer().resized(31, 35).with_anchor((15.5, 21)))
hero.position = world.cell_center(row=1, column=1)
stage.add(hero)
title = Label("MOSS MAZE    Lanterns 0 / 3", position=(0, 189), size=28, color="#f7df9b")
hint = Label(
    "Click a path tile. Your explorer will find a way around the walls.",
    position=(0, -193),
    size=20,
    color="#d3ead4",
)
stage.add(title)
stage.add(hint)
lanterns: list[Sprite] = []


def collect(event: Event[Sprite, Sprite]) -> None:
    lanterns.remove(event.data)
    event.data.remove()
    title.text = f"MOSS MAZE    Lanterns {3 - len(lanterns)} / 3"
    if not lanterns:
        hint.text = "You lit the whole garden!"
        hero.say("I found them all!", seconds=2)


for row, column in ((1, 5), (5, 8), (1, 13)):
    lantern = Sprite(items.lantern())
    lantern.position = world.cell_center(row=row, column=column)
    stage.add(lantern)
    lanterns.append(lantern)
    hero.on_touch(lantern)(collect)


@stage.on_click
def travel(event: Event[Stage, Click]) -> None:
    (x, y), button = event.data
    cell = world.cell_at(x=x, y=y)
    if button is not MouseButton.LEFT or cell is None:
        return
    goal = world.cell_center(row=cell[0], column=cell[1])
    route = world.find_path(start=hero.position, goal=goal)
    if route:
        hero.follow_path(route, speed=175)
    else:
        hero.say("Try a path tile.", seconds=0.8)


if __name__ == "__main__":
    stage.run()
