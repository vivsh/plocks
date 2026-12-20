# Build a moving machine

[Home](../index.md)

**Goal:** join separate parts into a robot arm or a wheeled cart.

## Connect a swing arm

Save this as `machine.py` and run `python machine.py`.

```python
from plocks import BodyType, Sprite, Stage
from plocks.art import items, tiles

stage = Stage(background="#23304c")
arm = Sprite(tiles.platform().resized(20, 80), y=50, body_type=BodyType.DYNAMIC)
basket = Sprite(items.crate(), y=-7, body_type=BodyType.DYNAMIC)
stage.add(arm)
stage.add(basket)

# Join the top to a fixed point and the bottom to the basket.
shoulder = stage.physics.hinge((0, 90), arm, anchor_b=(0, 40))
stage.physics.hinge(arm, basket, anchor_a=(0, -40), anchor_b=(0, 17))
shoulder.motor(speed=35, max_torque=90000)

stage.run()
```

A hinge holds two points together while the parts turn. An anchor is measured
from an actor’s position, with right and up positive. Set the parts up so their
anchors meet.

**Try this:** change the motor speed from 35 to 50. Negative speed turns the
arm the other way. A speed of zero applies the motor as a brake. Removing a
body releases its connections.

[Try a rope in Lighthouse Delivery](connections.md)
