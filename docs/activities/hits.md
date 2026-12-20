# Bumps, overlaps and bright beams

[Home](../index.md) · [More activities](index.md)

Try **Meteor Mail**. Move with the arrows and hold **X** to clear rocks.

```sh
plocks run clone_blaster
```


## Did my body hit something?

With physical bodies, `on_collision` notices contact between collision shapes:

```python
from plocks import Collision, Event, Sprite

@hero.on_collision
def bumped(event: Event[Sprite, Collision]) -> None:
    other = event.data.target
    print("Bumped into", other)
```

`event.target` is your hero. `event.data.target` is the other Sprite, Puppet or
TileMap. Both actors can have their own hit handlers. You choose damage and sounds;
physics controls how their bodies move.

| `event.data` field | What it tells you |
| --- | --- |
| `target` | The other character or tile map |
| `point` | Where contact happened, in world coordinates |
| `normal` | Which way points out of the other surface towards your hero |
| `cell` | A tile's `(row, column)`, or `None` for characters |
| `body_group` | The other body or tile type's group |

A hit happens when contact begins. Standing on a floor doesn't keep calling it.
Step away and return to get another hit. Adjacent tiles in one map count as one
contact episode for a general handler. A handler with `groups=` also notices
when contact begins with a new named tile group in the same map.

Use `@hero.on_collision(groups="enemy")` when a function should run only for
enemies. Give enemy sprites `body_group="enemy"` when you create them.
Use `collides_with` on a sprite to control which bodies it can collide with.

Custom collision shapes, rotation and collision filters affect physical hits.
A sensor can report contact without pushing or blocking. Puppets work too.

## Are our pictures overlapping?

`on_touch` checks the rectangles around pictures and works without physics:

```python
@hero.on_touch(enemy)
def overlap(event: Event[Sprite, Sprite]) -> None:
    event.target.say("Hello!", seconds=1)
```

It accepts one Sprite, Puppet or TileMap. Both objects must be added to the same
stage first. For tiles it checks solid and one-way cells:

```python
from plocks import TileMap

@hero.on_touch(world)
def overlap_tiles(event: Event[Sprite, TileMap]) -> None:
    cells = event.data.tiles_touching(event.target.bounds)
    print(cells)
```

Use `on_touch_end(other)` to notice when the overlap ends. Transparent picture
padding counts in these rectangles. Physical collision filters don't change them.

## How does the railgun glow?

A `raycast()` finds the first target immediately. Use its contact point as the
end of a temporary beam. Three overlapping thin sprites can make a blue glow,
pale blue light, and a white core.

```python
beam = Sprite(beam_image, body_type=BodyType.NONE)
stage.add(beam)
beam.remove_after(seconds=0.12)
```

The beam uses game time, so pausing also pauses the flash. Future rays pass through it.

A ray is a query: your firing function applies damage from its result. It doesn't
call `on_collision` automatically. A flying bullet uses `Sprite(image, projectile=True)`
for swept physical hits, including thin walls between ticks. Sensor crossings
notify without stopping the bullet; blocking surfaces stop it.

**Type hint tip:** hit callbacks use `Collision`. Ray and shape queries return
`CastHit`, which also has travel `distance`. Older hit handlers annotated with
`CastHit` should change that annotation to `Collision`.

**Make it yours:** change the glow colors, shorten the flash, or give robots health
so they take two shots.
