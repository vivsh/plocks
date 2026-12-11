# Clone Blaster

Walk, jump and shoot the robot targets. Every shot is a clone!

```sh
plocks run clone_blaster
```

**Arrows:** walk · **Space / gamepad A:** jump · **X / gamepad B:** fire
Hold the fire button to keep shooting. Targets stay put so you can practise.
Jump and shoot above their heads to hit the tile walls. Missed bullets disappear after two game seconds.

To edit it: `plocks examples clone_blaster --copy-to my-blaster`, then run
`python my-blaster/main.py`. The assets stay beside the code.

## The important bits

- `bullet` is a hidden template. It must stay attached to the stage.
- `bullet.clone()` creates and adds a separate bullet. Do not add it again.
- `event.target` is the bullet receiving a collision event.
- `bullet_clone.remove()` removes that copy. The next shot still uses `bullet`.
- Even hidden originals receive handlers. `is_clone` protects the template.
- The hero uses a centered image anchor so turning keeps its collider aligned.
- `can_travel()` checks the next walking step before the hero enters a wall.
- Fire belongs to the **hero**; bullets inherit the template's handlers, not the hero's.
- `projectile=True` lets fast bullets hit even thin walls.
- `collides_with=["enemy", "terrain"]` lets shots hit robots and tiles.
  `@bullet.on_collision(groups=["enemy", "terrain"])` handles those hits.
- `travel_along(speed=520, direction=...)` launches the copy along the hero’s facing direction.

Try changing bullet speed from 520 to 350 or the firing interval from 0.18 to 0.3.
