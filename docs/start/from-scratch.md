# From Scratch to Plocks

[Home](../index.md) · [Set up Plocks](index.md)

## Pick a character

Run `plocks art`. Open **Characters**, pick a picture, and click **Copy code**.
You can use the dinosaur below or paste in another character’s code. In **Tiles**,
you can pick a picture for your floor the same way.

## Make it hop

Save this file as `hop.py`.

```python
from plocks import GamepadButton, Sprite, Stage, TileMap
from plocks.art import characters, tiles

stage = Stage()
hero = Sprite(characters.dinosaur(), x=-70, y=-100)
stage.add(hero)

# Each g is one grass tile. The top of the floor is at y=-100.
floor = TileMap(
    rows=["ggggggggggggggg"],
    palette={"g": tiles.grass()},
    tile_size=(32, 32),
    x=-240,
    y=-100,
)
stage.add(floor)

# The script goes up, then comes back down.
hop = hero.sequence()
hop.glide_by(y=70, seconds=0.3)
hop.glide_by(y=-70, seconds=0.3)
hero.on_button_down(GamepadButton.A, hop)

stage.run()
```

Run `python hop.py` and press **Space** to hop. Space is already mapped to
player 1’s A button. All the pictures come with Plocks and work offline.

Try changing both `70` values to `100`. Then try `characters.frog()` for the
hero or `tiles.sand()` for the floor. Each `g` uses the picture named in
`palette`, so one change gives the whole floor a new look.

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
and `y` goes up. That is why the first glide adds 70 and the second subtracts 70.

Explore the other collections or learn how to build a longer game.
[Built-in pictures](../art/library.md) · [Dino Dash course](../dino-run/index.md)
