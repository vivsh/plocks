# Put a score and buttons on screen

[Home](../index.md)

**Goal:** show information without a drawing callback.

## 1. Make a playground

```sh
plocks examples orchard --copy-to menu-game
cd menu-game
```

Open `main.py`. Find the score label and the Play again button. Change their colours or positions.

## 2. Read the controls

A label remembers the words it displays:

```python
score = Label("Coins: 0", position=(-225, 172))
stage.add(score)
score.text = "Coins: 1"
```

A bar shows a value from zero to its maximum:

```python
health = ProgressBar(value=100, maximum=100)
stage.add(health)
health.value = 75
```

These positions stay fixed on the screen when the camera moves.
By default, position is the control's center. Use the existing `Anchor` names
to choose another point:

```python
score = Label("Coins: 0", position=(-220, 160), anchor=Anchor.TOP_LEFT)
```

Import `Anchor` from `plocks`. Now a longer score keeps its top-left corner in
place. All nine anchors work with labels, bars, buttons and panels.

## Follow a character

A health bar above a character should move whenever the character moves.
Once both the character and the bar are on the stage, write:

```python
health.follow(hero, offset=(0, 35))
```

The two numbers move the bar's anchor right and up from the hero's position.
Plocks updates it after the character and camera move, even during a fast jump.
Labels, buttons and panels can follow characters too. A panel carries its
children along with it.

```python
health.unfollow()
health.position = (0, 120)
```

The first line stops following and leaves the bar in place. The second moves it
to a fixed screen position. Assigning `position` also stops following. If the
character is removed, its followed widgets become hidden and stop following.
Use `health.visible = True` if you want to show a reused bar again.

Within a panel, children keep their positions relative to the panel's center.
A child following its own character is still clipped to its panel. Add the
panel, its target and any other followed actors to the same stage first.

Try [Meteor Mail](../../examples/clone_blaster.py) to see the moving progress meter.
In [Village Builder](../../examples/village_builder.py), a bar above each
villager fills while they gather resources. A building has its own construction
bar. Run `plocks run village_builder` to try it.

## 3. Try the Play again button

Get a few orders right, then click Play again. The `restart` function resets
the score and picks a new order. Try changing the button's words.

Button functions receive `Event[Button, None]`. This function can use
`event.target` to get the button that was clicked.

## Build your own menu

[Put controls in a colored Panel](panels.md) and give them a matching `UITheme`.
[Show an alert](alerts.md) for “Game over!” or “You won!”—it appears above the game
and pauses play until the player acknowledges it.

[Next: panels and styling](panels.md)
