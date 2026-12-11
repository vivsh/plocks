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

These positions are on the screen, so the world camera never moves them.
By default, position is the control's center. Use the existing `Anchor` names
to choose another point:

```python
score = Label("Coins: 0", position=(-220, 160), anchor=Anchor.TOP_LEFT)
```

Import `Anchor` from `plocks`. Now a longer score keeps its top-left corner in
place. All nine anchors work with labels, bars, buttons and panels.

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
