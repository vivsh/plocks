"""Tile Studio. Pick a tile, paint the courtyard, and clear it with one click."""

from plocks import Button, Canvas, Click, Event, Label, MouseButton, Sprite, Stage, TileMap
from plocks.art import items, tiles

stage = Stage(720, 440, background="#272747")
palette = {
    "g": tiles.grass(),
    "w": tiles.water(),
    "b": tiles.brick(),
    "s": tiles.sand(),
    "c": tiles.crystal(),
    "d": tiles.cobblestone(),
}
world = TileMap(
    [
        "............",
        "............",
        "...gggggg...",
        "..ggwwwwgg..",
        "..ggwwwwgg..",
        "...gggggg...",
        "............",
        "............",
    ],
    palette,
    tile_size=(34, 34),
    x=-318,
    y=135,
)
stage.add(world)
stage.add(Sprite(items.plocks_logo(), x=-310, y=181))
stage.add(Label("TILE STUDIO", position=(-123, 182), size=31, color="#facbf0"))
hint = Label("Left click to paint   ·   Right click to erase", position=(0, -187), size=22)
stage.add(hint)
selected = "g"
choices: dict[Sprite, str] = {}
tool = Label("Grass selected", position=(238, 138), size=21, color="#ffcfe6")
stage.add(tool)


def select(event: Event[Sprite, Click]) -> None:
    global selected
    selected = choices[event.target]
    tool.text = f"Brush: {names[selected]}"


names = {"g": "Grass", "w": "Water", "b": "Brick", "s": "Sand", "c": "Crystal", "d": "Stone"}
for i, (key, picture) in enumerate(palette.items()):
    x = 200 + i % 2 * 92
    y = 90 - i // 2 * 72
    swatch = Sprite(picture.resized(45, 45), x=x, y=y)
    stage.add(swatch)
    stage.add(Label(names[key], position=(x, y - 32), size=18))
    choices[swatch] = key
    swatch.on_click(select)


@stage.on_click
def paint(event: Event[Stage, Click]) -> None:
    (x, y), button = event.data
    cell = world.cell_at(x=x, y=y)
    if cell is not None:
        if button is MouseButton.LEFT:
            world.set_tile(row=cell[0], column=cell[1], tile=selected)
        elif button is MouseButton.RIGHT:
            world.set_tile(row=cell[0], column=cell[1], tile=None)


@stage.on_draw
def draw_grid(canvas: Canvas) -> None:
    # The grid makes empty cells visible as well as the pictures we paint.
    for row in range(9):
        y = 135 - row * 34
        canvas.line((-318, y), (90, y), color=(117, 118, 166, 120))
    for column in range(13):
        x = -318 + column * 34
        canvas.line((x, 135), (x, -137), color=(117, 118, 166, 120))


clear = Button("Clear board", position=(240, -128), width=146)
stage.add(clear)


@clear.on_click
def clear_board(event: Event[Button, None]) -> None:
    for row in range(8):
        for column in range(12):
            world.set_tile(row=row, column=column, tile=None)


if __name__ == "__main__":
    stage.run()
