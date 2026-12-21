# Make slippery ice and bouncy trampolines

[Home](../index.md) · [More activities](index.md)

Save [Surface Lab](surfaces.py) and run it with `python surfaces.py`. Press the
Left and Right arrows to push the ball. Press Space to hop. Watch what happens
as the ball rolls over grass, ice, mud and a trampoline.

## Give a surface its own rules

`Contact` describes what happens when two physical objects meet.

```python
from plocks import Contact

contact_with = {
    "*": Contact(bounce=0.9),
}
```

Put this in a trampoline sprite's constructor. The star means every body
that can collide with it. A body can bounce even if its own rules omit bounce.

In Surface Lab, change the rules of a whole kind of tile with one line.

```python
floor.update_tile("i", body_group="ice", contact_with={"*": Contact(friction=0)})
```

Every ice tile now uses that rule. Try changing friction to 0.8. To control
which actors can land on a tile, use `collides_with={"ball"}`. Omit settings
you want to keep. Use `collides_with=None` to allow every physical group again.

| Property | Try changing it |
| --- | --- |
| `friction=0.5` | Give grass more grip. Zero makes ice slippery. |
| `drag=(450, 0)` | Slow the ball sideways on mud. It can still fall. |
| `bounce=0.9` | Make the trampoline springier. One gives the most bounce. |

Contact drag stops when the ball leaves the mud. Ordinary `body.drag` keeps
slowing a body even while it is in the air.

## Make an exception

A shared rule on the stage can pick two named groups.

```python
stage.physics.contact("ball", "mud", drag=(50, 0))
```

Now this ball loses less speed on mud. Try changing 50 to 800. A rule for a
specific pair overrides the wildcard for that property.

The game gives the ball a push when you press a key. If your game sets a new
walking speed every update, it can keep speeding up a character on mud.

**Challenge:** add a new tile letter and give it a surprising contact rule.
