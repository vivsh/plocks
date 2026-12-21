# Draw a game in SpriteShed

[Home](../index.md) · [Make artwork](index.md)

[SpriteShed](https://spriteshed.com/) lets you draw characters, make
animations and paint levels. Download all your artwork as a ZIP.

## Export your artwork

1. Open the Meadow Village starter project or create your own.
2. Paint a level and place a point named `player_start` on the Markers layer.
3. Choose **Export → All game artwork → Prepare export → Download ZIP**.
4. Save the ZIP beside your game as `village-art.zip`. Keep your editable
   .spriteshed project so you can change the art later.

## Play your level

```python
from pathlib import Path
from plocks import ArtPack, Event, Key, Sprite, Stage

art = ArtPack(Path(__file__).parent / "village-art.zip")
level = art.map("meadow_village")
knight = art.sheet("knight")

stage = Stage(background=level.background or "skyblue")
hero = Sprite(knight.frame())
hero.position = level.point("player_start")
stage.add(level, hero)
stage.follow(hero, bounds=level.bounds)

player = stage.gamepads[0]
player.map_left_stick(left=Key.LEFT, right=Key.RIGHT, up=Key.UP, down=Key.DOWN)


@hero.on_update
def move(event: Event[Sprite, float]) -> None:
    x, y = player.left_stick
    event.target.x += x * 100 * event.data
    event.target.y += y * 100 * event.data


hero.on_start(knight.animation("walk").repeat())
stage.run()
```

Use the arrow keys to explore! Try editing the art, downloading the ZIP again,
replacing your old ZIP, and running the same Python file.

## Choose your art

- `art.sheets` lists the names of all exported sprite sheets.
- `art.maps` lists exported maps.
- `knight.frame_names` lists the drawings; `knight.frame("name")` picks one.
- `knight.animations` lists the clips; `knight.animation("walk")` makes a Script.
- `art.image("coin")` loads the first coin image if you have a sheet named coin.
- `level.region("exit")` gives the bounds of a rectangle marker named exit.

Names must match your export. If your pack has only one map or sheet, you
can use `art.map()` or `art.sheet()`. You can also unpack the ZIP and pass
its folder to ArtPack.

## Add physics

Give a character a dynamic body to make gravity and solid platforms matter.

```python
from plocks import BodyType, Sprite

hero = Sprite(knight.frame(), body_type=BodyType.DYNAMIC, shape=knight.shape)
```

A shape drawn with SpriteShed's Hitbox tool keeps the same collision shape
during animation. Without one, Plocks fits the body to the current image.
You can still choose your own Box or Circle in Python.

Solid tiles stop physical actors, while one-way tiles let them jump through
from below. A decorative layer can scroll at a different speed using its
parallax settings. Give special tiles a body group like ice or mud to use
Plocks' named contact rules.

Explore the [physics activities](../activities/physics.md) to add jumping and
movement with a physical body.
