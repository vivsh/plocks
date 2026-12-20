"""Paint a pond with tiles. Right-click to put the sand back."""

from plocks import Button, Click, Event, Label, MouseButton, Stage, TileMap
from plocks.art import tiles

stage = Stage(background="#293c48")
stage.add(Label("Paint a pond", position=(0, 146), size=31))
stage.add(Label("Left click to paint. Right click to erase.", position=(0, 112)))

rows = [
    "ssssssssss",
    "ssssssssss",
    "sssggggsss",
    "ssggwwggss",
    "sssggggsss",
    "ssssssssss",
]
tile = 32
# Use the size of the rows to center the board.

world = TileMap(
    rows,
    {"s": tiles.sand(), "g": tiles.grass(), "w": tiles.water()},
    tile_size=(tile, tile),
    x=-len(rows[0]) * tile / 2,
    y=len(rows) * tile / 2,
)
stage.add(world)

brush = "w"
choose = Button("Brush: Water", position=(-94, -135))
clear = Button("Clear", position=(94, -135))
stage.add(choose)
stage.add(clear)


@choose.on_click
def change_brush(event: Event[Button, None]) -> None:
    global brush
    if brush == "w":
        brush = "g"
        choose.text = "Brush: Grass"
    else:
        brush = "w"
        choose.text = "Brush: Water"


@stage.on_click
def paint(event: Event[Stage, Click]) -> None:
    position, button = event.data
    x, y = stage.screen_to_world(position)
    cell = world.cell_at(x=x, y=y)
    if cell is None:
        return

    row, column = cell
    if button is MouseButton.LEFT:
        world.set_tile(row=row, column=column, tile=brush)
    elif button is MouseButton.RIGHT:
        world.set_tile(row=row, column=column, tile="s")


@clear.on_click
def clear_board(event: Event[Button, None]) -> None:
    for row in range(len(rows)):
        for column in range(len(rows[0])):
            world.set_tile(row=row, column=column, tile="s")


if __name__ == "__main__":
    stage.run()
