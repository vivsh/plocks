"""Hold the arrow keys to collect every pellet in the maze."""

from pathlib import Path

import plocks as pl

# Each character is one 6-pixel tile. # is a wall, o is a pellet, and . is empty.
level = [
    "###########################################",
    "#.........................................#",
    "#.........................................#",
    "#........o.....o.....o.....o.....o.....o..#",
    "#.........................................#",
    "#....########....#########....########....#",
    "#....#......#....#.......#....#......#....#",
    "#..o.#......#..o.#.......#.o..#......#.o..#",
    "#....#......#....#.......#....#......#....#",
    "#....########....#########....########....#",
    "#.........................................#",
    "#..o.....o.....o.....o.....o.....o.....o..#",
    "#.........................................#",
    "#############....#########....#############",
    "#...........#....#.......#....#...........#",
    "#...........#..o.#.......#.o..#...........#",
    "#...........#....#.......#....#...........#",
    "#############....#########....#############",
    "#.........................................#",
    "#..o.....o.....o.....o.....o.....o.....o..#",
    "#.........................................#",
    "#....########....#########....########....#",
    "#....#......#....#.......#....#......#....#",
    "#..o.#......#..o.#.......#.o..#......#.o..#",
    "#....#......#....#.......#....#......#....#",
    "#....########....#########....########....#",
    "#.........................................#",
    "#..o.....o.....o.....o.....o.....o.....o..#",
    "#.........................................#",
    "#.........................................#",
    "###########################################",
]

assets = Path(__file__).resolve().parent / "assets"
stage = pl.Stage(294, 250, background="#080b1c", gamepad_count=2)
maze = pl.TileMap(
    level,
    {"#": pl.Image.rectangle(6, 6, color="#486cff"), "o": assets / "pellet.png"},
    tile_size=(6, 6),
    solid={"#"},
    x=-129,
    y=93,
)
stage.add(maze)

pacman = pl.Sprite(assets / "pacman.png")
pacman.position = maze.cell_center(row=3, column=3)
stage.add(pacman)

score = pl.Label(f"Pellets left: {sum(row.count('o') for row in maze.cells)}", position=(0, 110))
stage.add(score)
stage.add(pl.Label("Hold the arrow keys to move", position=(0, -109), size=14))

# Plocks maps the arrow keys to the second gamepad slot.
arrows = stage.gamepads[1]
directions = [
    (pl.GamepadButton.LEFT, -1, 0, 270),
    (pl.GamepadButton.RIGHT, 1, 0, 90),
    (pl.GamepadButton.UP, 0, 1, 0),
    (pl.GamepadButton.DOWN, 0, -1, 180),
]


@stage.on_update
def move(event: pl.Event[pl.Stage, float]) -> None:
    distance = 100 * event.data
    for button, x_direction, y_direction, angle in directions:
        if not arrows.is_down(button):
            continue

        dx = x_direction * distance
        dy = y_direction * distance
        body = pacman.bounds
        # Check the rectangle swept by the whole sprite as it moves in a straight line.
        path = pl.Bounds(
            body.left + min(0, dx),
            body.bottom + min(0, dy),
            body.right + max(0, dx),
            body.top + max(0, dy),
        )
        if maze.tiles_touching(path):
            continue

        pacman.direction = angle
        pacman.position = (pacman.x + dx, pacman.y + dy)
        break

    for row, column in maze.tiles_touching(pacman.bounds, solid_only=False):
        if maze.get_tile(row=row, column=column) == "o":
            maze.set_tile(row=row, column=column, tile=None)
            remaining = sum(line.count("o") for line in maze.cells)
            score.text = f"Pellets left: {remaining}" if remaining else "You got every pellet!"


if __name__ == "__main__":
    stage.run()
