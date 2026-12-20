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
plocks examples platformer --copy-to camera-game
cd camera-game
```

## 2. Find the follow line

Open `main.py`. This line follows the fox and keeps the view inside the level.

```python
stage.follow(hero, offset=(-100, 0), bounds=Bounds(-360, -220, 824, 220))
```

Add `smoothing=0.3` for a gentler camera. Run `python main.py` and use the arrows.

## 3. Take control

For a fixed view, replace the follow line with:

```python
stage.camera = (0, 0)
```

Setting the camera yourself stops following. `stage.stop_following()` instead
leaves the view exactly where it is. Pausing freezes automatic following too.

**Notice:** Canvas text and ordinary UI controls stay fixed on the screen
while the level scrolls. Look for the fox's label in the example. It moves with
the fox because it uses `name.follow(hero, offset=(0, hero.image.height + 10))`.

## Convert a point

World coordinates tell you where things are in the level. Screen coordinates
are measured from the center of the window. In both, x increases rightwards
and y increases upwards. The camera chooses which world point is at the center
of the screen.

```python
# Find the point on the screen where the hero appears.
screen_point = stage.world_to_screen(hero.position)

# Find the place in the world under the mouse.
world_point = stage.screen_to_world(stage.mouse.position)
```

For a label or health bar that keeps following an actor, use
[widget.follow()](ui.md#follow-a-character). The conversions are handy for
placing something once or using the mouse to choose a point in the world.

## Make a longer world

Add three ground rows to a short section, then join it to another copy.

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

Mouse events give screen positions. Use `stage.screen_to_world(position)`
when a click needs to reach a world object. [Try the pond painter](../../examples/mural.py).

[Next: screen controls](ui.md)


## Notice a level boundary

With `stage.follow(hero)`, your hero can stay near the screen center. Use
`hero.on_edge(world.bounds)` to watch the whole TileMap's rectangle, or
`hero.touching_edge(world.bounds)` to ask immediately. Omit bounds to use the
current camera-relative viewport instead. [Try the edge activity](edges.md).
