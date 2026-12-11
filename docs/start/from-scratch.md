# From Scratch to Plocks

[Home](../index.md) · [Set up Plocks](index.md)

## Make a frog hop

Save this file as `frog_hop.py`.

```python
from plocks import Sprite, Stage
from plocks.art import characters

stage = Stage(background="skyblue")
frog = Sprite(characters.frog())
stage.add(frog)

hop = frog.sequence()
hop.set_image(characters.frog(pose="jump"))
hop.glide_by(y=60, seconds=0.3)
hop.glide_by(y=-60, seconds=0.3)
hop.set_image(characters.frog())
hop.say("Boing!", seconds=0.7)
frog.on_click(hop)

if __name__ == "__main__":
    stage.run()
```

Run `python frog_hop.py` and click the frog. It switches to its jump picture
in the air and returns to its usual picture when it lands. That is what the
two `set_image` lines do.

Change “Boing!” to your own words, or try `pose="celebrate"` in place of
`pose="jump"`. To use another character, choose one with poses and change
`frog()` to its name on all three lines.
[See all character poses](../art/library.md#character-poses)

The frog starts in the middle. The first glide says “go up 60 pixels from
here.” The second says “go down 60 pixels from there.” To make a bigger hop,
change the two numbers to `90` and `-90`.

## Give your frog a floor

Once your frog hops, add these lines after `stage.add(frog)`.

```python
from plocks import TileMap
from plocks.art import tiles

tile = 32
floor = TileMap(
    rows=["ggggggggggggggg"],
    palette={"g": tiles.grass()},
    tile_size=(tile, tile),
    x=stage.world_bounds.left,
    y=stage.world_bounds.bottom + tile,
)
stage.add(floor)
frog.y = floor.bounds.top
```

Each `g` draws one grass tile. The floor starts at the stage’s left edge and
sits along the bottom. `floor.bounds.top` puts the frog’s feet on the grass.
Try `tiles.sand()` to make a beach. The same hop now starts and ends on the floor.

## Bring your Scratch ideas with you

| In Scratch | In Plocks |
| --- | --- |
| Stage | `stage = Stage()` |
| Add a sprite | `hero = Sprite(picture)` then `stage.add(hero)` |
| When green flag clicked | `hero.on_start(script)` |
| Move 10 steps | `hero.move(10)` |
| Go to x/y | `hero.position = (100, 20)` |
| Glide | `hero.glide_to(x=100, seconds=1)` |
| Say or think | `hero.say("Hello!")` or `hero.think("Hmm…")` |
| Wait | `script.wait(1)` |
| Repeat or forever | `hero.repeat(10)` or `hero.repeat()` |
| Broadcast | A shared `Message` and `broadcast(...)` |
| Variables | Python names such as `score = 0` |

Scratch calls a sprite’s pictures **costumes**. Plocks calls them **images**.
Both stages start at 480 × 360, with `(0, 0)` in the middle. Here, `x` goes right
and `y` goes up. The hop uses these directions to go up and come back down.

Explore the other collections or learn how to build a longer game.
[Built-in pictures](../art/library.md) · [Dino Dash course](../dino-run/index.md)
