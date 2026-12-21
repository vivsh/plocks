<p align="center">
  <img src="src/plocks/assets/icon.png" alt="The Plocks mascot, an orange block in green sneakers" width="128">
</p>

# Plocks

**Make your first Python game with ideas you already know from Scratch.**

## Overview

Plocks is a beginner-friendly Python library for making desktop games. Give
a sprite a picture, tell it what to do, and watch it happen in a game window.
Start with a hop or a speech bubble. When you’re ready, make a maze, a
platform game, or a world of your own.

[Getting started](#getting-started) · [Scratch and Plocks](#scratch-and-plocks) ·
[Art gallery](#art-gallery) · [Examples](#examples) · [Advanced projects](#advanced-projects)

## Getting started

### 1. Install Plocks and play a game

You’ll need **Python 3.12 or newer**. Ask a grown-up for help with setup if this
is your first time using a terminal. Open the terminal in your games folder and
create a virtual environment. It keeps your game’s Python tools together.

```sh
python -m venv .venv
```

Turn it on with the command for your computer.

| Computer | Command |
| --- | --- |
| macOS or Linux | `source .venv/bin/activate` |
| Windows PowerShell | `.venv\Scripts\Activate.ps1` |

Install Plocks from GitHub, then try **Frog Hop**.

```sh
python -m pip install --upgrade "https://github.com/vivsh/plocks/archive/refs/heads/main.zip"
plocks run frog_hop
```

Click the frog to make it hop.
Close the game window when you’re ready to write your own code.
If you already have a Plocks checkout, run `python -m pip install -e .` from
its root folder to install that copy. [More setup help](docs/start/index.md)

### 2. Write your first game

Save this as `frog_hop.py` in your games folder.

```python
from plocks import Sprite, Stage
from plocks.art import characters

stage = Stage(background="skyblue")
frog = Sprite(characters.frog())
stage.add(frog)

hop = frog.sequence()
hop.set_image(characters.frog(pose="jump"))
hop.glide_by(y=60, seconds=0.3)
hop.glide_by(y=-60, seconds=0.3)
hop.set_image(characters.frog())
hop.say("Boing!", seconds=0.7)
frog.on_click(hop)

if __name__ == "__main__":
    stage.run()
```

Run `python frog_hop.py` and click the frog. It changes to its jump pose,
lands, and says “Boing!” Try changing the words or using `pose="celebrate"`
in place of `pose="jump"`. Save the file and run it again.
[Make the hop bigger and add a floor](docs/start/from-scratch.md)

## Scratch and Plocks

You can carry ideas from your Scratch projects straight into Python.

| In Scratch | In Plocks |
| --- | --- |
| The stage where your game happens | `stage = Stage()` |
| Choose a sprite and its costume | Make a `Sprite` with an image, then give it to `stage.add(...)` |
| When this sprite clicked | `frog.on_click(hop)` |
| When green flag clicked | `frog.on_start(hop)` starts the script when the game opens |
| Snap blocks together | Make a script with `frog.sequence()`, then add instructions in order |
| Wait, repeat, and forever | `hop.wait(1)`, `frog.repeat(4)`, and `frog.repeat()` |
| Say and think | `frog.say("Hello!")` and `frog.think("Hmm…")` |
| Go to x and y | `frog.position = (100, 20)` |
| Broadcast a message | Give it a `Message` name, then use `broadcast(...)` |

The middle of the stage is `(0, 0)`. Positive `x` goes right and positive `y`
goes up. The frog starts in the middle. The first glide moves it 60 pixels up and the
second brings it back down.

## Art gallery

<p>
<img src="src/plocks/art/_pictures/characters/frog.png" alt="Frog" height="48">
<img src="src/plocks/art/_pictures/characters/robot.png" alt="Robot" height="48">
<img src="src/plocks/art/_pictures/items/star.png" alt="Star" height="40">
<img src="src/plocks/art/_pictures/tiles/grass.png" alt="Grass tile" height="40">
<img src="src/plocks/art/_pictures/scenery/tree.png" alt="Tree" height="48">
</p>

Choose from characters, items, tiles, and scenery. Living characters have
eight poses each, with Python code for every picture. [Browse the full art gallery](docs/art/library.md)

Run `plocks art` to browse offline and copy code into your game. To draw your
own characters or paint a level, try the [art lessons](docs/art/index.md),
including [loading a SpriteShed game artwork ZIP](docs/art/spriteshed.md).

## Examples

Start with Frog Hop or Sky Post. Both use one click to start a script.
Run `plocks examples` to list all twelve single-file games.

| Try a game | What you’ll learn |
| --- | --- |
| [Frog Hop](examples/frog_hop.py) · `plocks run frog_hop` | Click a sprite to start a short script |
| [Moss Maze](examples/maze_quest.py) · `plocks run maze_quest` | Find a path and collect lanterns |
| [Tile Studio](examples/mural.py) · `plocks run mural` | Paint a level by changing tiles |
| [Sky Post](examples/sky_mail.py) · `plocks run sky_mail` | Send a bird on a delivery script |
| [Orchard Orders](examples/orchard.py) · `plocks run orchard` | Match pictures and keep score |

Pick one and change a rule. This makes an editable copy of Sky Post in a new
folder called `my-game`.

```sh
plocks examples sky_mail --copy-to my-game
cd my-game
python main.py
```

**Want a longer adventure?** Try Sky Steps, Tide Pool Dash or Village Builder, or build Dino Dash one step at a time. [All examples](examples/README.md) ·
[Dino Dash course](docs/dino-run/index.md)

## Advanced projects

Every stage can use physics. Ordinary sprites move when you tell them to.
Give a character `body_type=BodyType.DYNAMIC` to let gravity pull it down
and solid platforms hold it up. Use contact rules for slippery ice, mud
that slows bodies down and bouncy trampolines.

| I want to… | Start here |
| --- | --- |
| Let characters talk to each other | [Broadcast messages](docs/dino-run/04-obstacles-and-score.md) and [give characters their own state](docs/activities/memory.md) |
| Add gravity, ropes, or moving parts | [Physics](docs/activities/physics.md) · [Ropes](docs/activities/connections.md) · [Hinges and motors](docs/activities/assemblies.md) · [Ice, mud and trampolines](docs/activities/surfaces.md) |
| Build a bigger world | [Camera following](docs/activities/camera.md) · [Tile maps](docs/art/tiled.md) · [Route finding](docs/activities/navigation.md) |
| Animate a character or flash its picture | [Kite Parade](examples/puppet_parade.py) · [Graphic effects](docs/activities/effects.md) |
| Build a village with working sprites | [Village Builder](examples/village_builder.py) uses resources and progress bars above villagers and buildings |
| Make enemies, copies, or fast shots | [Clones](docs/activities/clones.md) · [Collisions and projectiles](docs/activities/hits.md) |
| Add gamepads or a computer player | [Controls](docs/activities/controls.md) · [Computer players](docs/activities/computer-players.md) |

### Add a score and a button

A function is a job with a name. The line starting with `@` tells Plocks when
to call it. Here, each button click adds one coin.

```python
from plocks import AlertLevel, Button, Event, Label, ProgressBar, Stage

stage = Stage(background="#293654")
score = Label("Coins: 0", position=(0, 95), size=32)
coins = ProgressBar(maximum=3, position=(0, 35), width=230)
collect = Button("Collect a coin", position=(0, -40), width=230)
stage.add(score)
stage.add(coins)
stage.add(collect)

@collect.on_click
def collect_coin(event: Event[Button, None]) -> None:
    coins.value += 1
    score.text = f"Coins: {int(coins.value)}"
    if coins.value == 3:
        event.target.enabled = False
        stage.alert("You found all three coins!", level=AlertLevel.SUCCESS)

if __name__ == "__main__":
    stage.run()
```

`event.target` is the button that received the click. Type hints like
`Event[Button, None]` help your editor suggest what the event can do. Hover
over a Plocks name in your editor to see its help.
Labels, buttons, panels and progress bars can also move with characters.
For a health bar above a hero, use `health.follow(hero, offset=(0, 35))`
after adding both to the stage.
[More buttons, menus and following widgets](docs/activities/ui.md)

### Try ideas live with IPython

With terminal IPython, you can move a character and see the change without
restarting the game. Install it with `python -m pip install "ipython>=9,<10"`
and start it with `ipython`. Enter this setup at the prompt.

```python
from plocks import Sprite, Stage
from plocks.art import characters

stage = Stage(background="skyblue")
frog = Sprite(characters.frog())
stage.add(frog)
stage.run(interactive=True)
```

The window stays open when the prompt comes back. Move the frog and give it
something to say.

```python
frog.x = 100
frog.say("Hello from Python!")
```

Use `stage.stop()` to close the game when you’re done. Try `frog.glide_by?`
at the IPython prompt to see help for that command.

## Need a hand?

Try the [quick fixes](docs/help/index.md) if something goes wrong. Explore
the [learning guides](docs/index.md) when you’re ready for your next game.
