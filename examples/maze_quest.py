"""Click a path through the garden and collect the lanterns."""

from plocks import Anchor, Click, Event, Label, MouseButton, Sprite, Stage, TileMap
from plocks.art import characters, items, tiles

stage = Stage(background="#18342e")
rows = [
    "#############",
    "#.....#.....#",
    "#.###.#.###.#",
    "#.#.......#.#",
    "#.###.###.#.#",
    "#...........#",
    "#############",
]
tile = 32
# Use the size of the rows to center the board.

world = TileMap(
    rows,
    {"#": tiles.moss(), ".": tiles.straw_mat()},
    tile_size=(tile, tile),
    empty=" ",
    x=-len(rows[0]) * tile / 2,
    y=len(rows) * tile / 2,
)
# Moss tiles are walls. Every cell with this letter blocks the path.
world.update_tile("#", collision="solid")
stage.add(world)
hero = Sprite(characters.explorer().resized(23, 26).with_anchor(Anchor.CENTER))
hero.position = world.cell_center(row=1, column=1)
stage.add(hero)
sign = Label("Click a path tile. Find the three lanterns.", position=(0, 146))
stage.add(sign)
lanterns: list[Sprite] = []


def collect(event: Event[Sprite, Sprite]) -> None:
    lanterns.remove(event.data)
    event.data.remove()
    if lanterns:
        sign.text = f"Lanterns left: {len(lanterns)}"
    else:
        sign.text = "You lit the whole garden!"


# Use row and column numbers to place the lanterns on the map.
for row, column in ((1, 5), (5, 5), (1, 11)):
    lantern = Sprite(items.lantern().resized(20, 24))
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
    row, column = cell
    goal = world.cell_center(row=row, column=column)
    route = world.find_path(start=hero.position, goal=goal)
    if route:
        hero.follow_path(route, speed=175)
    else:
        hero.say("Try a path tile.", seconds=0.8)


if __name__ == "__main__":
    stage.run()
