# Swing, cut and bounce

[Home](../index.md)

**Goal:** connect a parcel to a fixed point with a physical rope.

## 1. Play Lighthouse Delivery

```sh
plocks examples swing_lab --copy-to my-swing
cd my-swing
python main.py
```

Press Space or click Cut rope. Press R to try again.

## 2. Change the rope

In `main.py`, find:

```python
rope = stage.physics.rope(hook, parcel, length=183)
```

The point is the fixed end. `parcel` is the moving end. Length is in pixels.
Try a longer rope. A rope can go slack; it only stops the ends getting too far apart.
The factory already connects it. Do not call `stage.add(rope)`.

To release it, the game calls:

```python
rope.disconnect()
```

Removing the parcel also disconnects its rope. Pausing freezes the physics.
The drawing function uses `canvas.connection(rope)` to show the live link.

## 3. Try a different connection

A spring pulls and pushes toward its resting length. Try replacing the rope
with a spring.

```python
rope = stage.physics.spring(hook, parcel, rest_length=183, stiffness=65, damping=7)
```

Update the matching line in `reset()` too. Try changing the stiffness and see
how springy the parcel feels.

[Next: build moving parts](assemblies.md)
