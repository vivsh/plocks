# Ten Plocks examples

Pick a game, open its Python file, and change one thing. The pictures come from
`plocks.art`, so all you need is the file and an installation of Plocks.

```sh
plocks examples
plocks run platformer
```

| Example | What you do | What to look for in the code |
| --- | --- | --- |
| [Sky Steps](platformer.py) | Run and jump to the flag | Solid tiles, gravity, and a camera that follows |
| [Moss Maze](maze_quest.py) | Click paths to collect lanterns | Route finding and touch events |
| [Lighthouse Delivery](swing_lab.py) | Cut the rope to land a parcel on the pier | A physical rope and a landing callback |
| [Meteor Mail](clone_blaster.py) | Clear falling rocks with stars | Clones, projectile mode, and collision groups |
| [Tile Studio](mural.py) | Paint a courtyard with different tiles | Editing map cells with the mouse |
| [Orchard Orders](orchard.py) | Pick the picture that matches each order | Click targets, shuffled choices, and score |
| [Sky Post](sky_mail.py) | Send a bird along a delivery route | A script that glides, speaks, and returns |
| [Signal Station](signal_station.py) | Watch three colors and send them back | Broadcasts that carry data |
| [Kite Parade](puppet_parade.py) | Make a rabbit sway and bow with its kite | A puppet with joints and poses |
| [Tide Pool Dash](tide_pool.py) | Race another player for shells | Two players sharing one keyboard |

In a checkout, run a file directly with `python examples/sky_mail.py`. From any
folder with Plocks installed, run `plocks run sky_mail`. To make a copy you can
edit, run `plocks examples sky_mail --copy-to my-game`. It copies one
`main.py` file. The game shows its controls when it opens.
