# Let the camera follow

[Home](../index.md)

**Goal:** follow your character through a world bigger than the window.

Your world has places, like a map. `hero.x` and a tile map's `x` are places in
that world. The camera chooses which part you see. Moving it makes pictures and
tiles scroll on screen; you do not need to move the world yourself.

Physics is a separate choice. `Stage()` keeps it off; `Stage(physics=True)` turns
on gravity and physical collisions. Camera following works with either.

## 1. Copy a game

```sh
plocks examples maze_quest --copy-to camera-game
cd camera-game
```

## 2. Find the follow line

Open `main.py`. This line follows the hero and keeps the view inside the maze:

```python
stage.follow(hero, bounds=world.bounds, smoothing=0.12)
```

Change `0.12` to `0.3` for a gentler camera. Use `0` for immediate following.
Run `python main.py`, then click a distant floor tile.

## 3. Take control

For a fixed view, replace the follow line with:

```python
stage.camera = (0, 0)
```

Setting the camera yourself stops following. `stage.stop_following()` instead
leaves the view exactly where it is. Pausing freezes automatic following too.

**Notice:** Canvas text, labels and buttons stay on the screen while the maze moves.

## Try other views

- **Beat Blocks:** the cube runs through fixed spikes; `offset=(120, 0)` leaves
  space ahead. One-window-high bounds keep the camera level during jumps.
- **Dino Dash:** floor sections are added ahead and removed behind. Existing
  sections stay at their world positions.
- **Fruit Slice:** the camera stays at `(0, 0)` so mouse swipes line up with fruit.
- **Temple Trail and Snake Run:** perspective code shrinks faraway pictures to
  look 3D. Their 2D camera stays fixed.

## Make a longer world

In Scrolling World, we add three ground rows to a short section, then use it twice:

```python
section = section.extend(["G" * 35, "D" * 35, "S" * 35])
world = section.join(section, direction="right")
stage.add(world)
```

You can make a different `next_section` and join that instead. To build downward,
use `top.join(bottom, direction="down")`. Both sections need the same tile size:
for right they need the same number of rows; for down, the same number of columns.
Matching tile keys need the same picture and collision settings. The result is a
new map, so painting it does not change the original sections.

`extend(rows)` adds rows below and reuses the map's tile pictures and collision
settings. Use `extend(rows, direction="right")` to add columns on the right;
provide one fragment for each existing row. Both return a new map.

## Scenery that never runs out

`TiledBackground` repeats one picture endlessly. Let it follow the camera slowly:

```python
scenery = TiledBackground("assets/mountains.png", parallax=(0.2, 0))
stage.add(scenery)
```

Import `TiledBackground` from `plocks` beside `Stage`. With `stage.follow(hero)`,
the mountains scroll automatically. `0.2` moves slowly; `0` keeps that axis fixed.
`(1, 1)` moves with the world. The default `(0, 0)` stays on the screen.
You can still change `scenery.offset` to add drifting clouds or wind.

Make a background see-through with `opacity` (0 is invisible, 1 is fully visible):

```python
scenery.opacity = 0.5  # Let the sky or another layer show through.
```

You can also set `opacity=0.5` when creating a `TiledBackground`. Its picture's
transparent areas stay transparent, and you can change opacity during the game.

Tile maps can use `parallax=(0.3, 1)` to make distant scenery scroll more slowly.
Solid tiles use the normal `(1, 1)` so their pictures match their physical ground.

Mouse events give screen positions. In a scrolling world, add `stage.camera` to
find the world position, as Scrolling World's painting handler does.

[Next: screen controls](ui.md)


## Notice a level boundary

With `stage.follow(hero)`, your hero can stay near the screen center. Use
`hero.on_edge(world.bounds)` to watch the whole TileMap's rectangle, or
`hero.touching_edge(world.bounds)` to ask immediately. Omit bounds to use the
current camera-relative viewport instead. [Try the edge activity](edges.md).
