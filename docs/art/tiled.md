# 🧱 Build a tiny world

[Home](../index.md) · [Make artwork](index.md)

Paint a world from little square pictures called **tiles**.
Then choose where your hero starts.

**Ready?** Use the `my-game` copy from [Get ready](index.md#get-ready).
Its ground tile and starter map are already prepared.

## 1. Open your world

In Tiled, open `my-game/assets/jungle.tmj`.
This is your map: a grid of **32 × 32** tiles.

## 2. Paint some ground

Select the **Ground** layer. A layer is one sheet of your world.
Choose the ground tile in the Tilesets panel and use the **Stamp Brush**
to paint a few more blocks. Try making three stepping stones.

## 3. Move the starting spot

Select the **Spawns** layer, then the **Select Objects** tool.
Drag the point named **player_start** just above your ground.
That little point marks where the middle of your hero will appear.
Keep its name, including the underscore!

Choose **File → Save**. Keep the name `jungle.tmj`.
Keep `ground.png` beside it: the map uses that picture for its tiles.

## 4. Put the world on screen

Replace your copy's `main.py` with:

```python
from pathlib import Path
from plocks import PixeloramaSheet, Sprite, Stage, TiledMap

assets = Path(__file__).resolve().parent / "assets"
stage = Stage(background="skyblue")

# Put the map's top-left corner on our stage.
level = TiledMap(assets / "jungle.tmj", x=-160, y=64, layer=-1)
for tiles in level.layers.values():
    stage.add(tiles)

# Put our hero at the starting point we chose in Tiled.
art = PixeloramaSheet(assets / "hero.png")
hero = Sprite(art.frames[0])
hero.position = level.points["Spawns/player_start"]
stage.add(hero)

if __name__ == "__main__":
    stage.run()
```

## 5. Look at your creation

Open a terminal in `my-game` and run `python main.py`.
You should see your tiles and your hero at the starting spot.
This little program draws the world; it does not move the hero yet.
The original [Asset Workshop](workshop/main.py) adds movement and jumps.

To change levels without removing your hero or its controls, remove the old
tile maps, then add the new level's layers:

```python
stage.remove_clones()
for tiles in level.layers.values():
    stage.remove(tiles)
for tiles in next_level.layers.values():
    stage.add(tiles)
```

Removing a tile map also removes its solid physics tiles. Other stage objects
and callbacks stay in place.

If your map was exported from SpriteShed with named tiles, you can place one
by its name. For example, a tile named `Grass` can be placed with:

```python
level.layers["Ground"].set_cell(row=0, column=0, tile=level.tile_key("Grass"))
```

Use `level.tile_names` to see the names of existing tile keys. If several tiles
have the same name, `level.tile_keys("Grass")` lists their keys so you can
choose one.

## Change a tile's properties

A cell is a spot in your map. A tile is a reusable picture with rules.
Use `set_cell()` to change one spot, and `update_tile()` to change the rules
for every cell using that tile.

```python
from plocks import Contact

level.update_tile("Grass", layer="Ground", collision="solid")
level.update_tile(
    "Ice",
    layer="Ground",
    collision="solid",
    contact_with={"*": Contact(friction=0)},
)
```

Choose "solid", "one_way" (jump through from below), or "passable".
Give a tile a `body_group` and use `collides_with` to choose which groups
it can collide with. Omitted settings stay the same. Use None to clear a
contact rule or collision filter. A passable tile clears its physical settings.
These filters apply to physical collision and body casts; solid tiles still
block ordinary grid pathfinding. You can also change a handmade TileMap with
`world.update_tile("g", collision="solid")`.

To restart a level with its original tiles, call `reset_tiles()` on each layer.
You can do this while the level is on the stage or before you add it back.
Removing and re-adding a layer without calling `reset_tiles()` keeps its edits.

```python
for tiles in level.layers.values():
    tiles.reset_tiles()
```

**Make it yours:** move `player_start`, save, and restart. Where does the hero appear?

**Stuck?** Keep `Ground`, `Spawns`, and `player_start` spelled as shown.
If the map cannot find its picture, check that `ground.png` is still in `assets`.

Want your hero to fall and land? Try [jumping and landing](../activities/physics.md).
Give your character `body_type=BodyType.DYNAMIC` and mark solid tiles so it
can fall and land. In Tiled, you can also add a string tile property named
`body_group` to a solid tile and configure its surface rules by name.
[Try ice, mud and trampolines](../activities/surfaces.md).
