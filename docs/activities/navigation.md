# Find a way around walls

[Home](../index.md)

**Goal:** let a character find and follow a route.

## 1. Try Moss Maze

```sh
plocks examples maze_quest --copy-to route-game
cd route-game
python main.py
```

Click a floor tile. Your hero walks around walls. Clicking a wall shows a message.

## 2. Read the route function

In `main.py`, find `travel`. Its important lines are:

```python
route = world.find_path(start=hero.position, goal=goal)
if route:
    hero.follow_path(route, speed=175)
else:
    hero.say("Try a path tile.", seconds=0.8)
```

To check that the hero fits, add `actor=hero`. The route is a tuple of world positions.
`None` means there is no route. Both solid and one-way tiles count as walls here.
This is for walking through top-down maps; it does not plan platform jumps.

## 3. Make it yours

Change `speed=175` to `speed=100`. Edit a `#` in the map into a `.` to open a door.
Save and run again. A new route sees your edited map; an old route stays unchanged.

You can also put `follow_path` inside `hero.sequence()` or `hero.repeat()`.
Individual actions still support `after=previous_action`.
Ask for a new route when the destination changes, rather than in every update.

**Stuck?** A large character may not fit a narrow passage. Try a smaller image.

[Next: collect a lantern](touch.md)
