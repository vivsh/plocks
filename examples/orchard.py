"""Find the picture on the order card. Get six right to finish."""

from random import choice

from plocks import Button, Click, Event, Label, Sprite, Stage
from plocks.art import items

orders_to_fill = 6
stage = Stage(background="#4d3440")
title = Label("Orchard Orders", position=(0, 140), size=32, color="#ffdb9f")
ticket = Label("", position=(0, 94))
scoreboard = Label(f"0 / {orders_to_fill}", position=(0, -70), size=28)
again = Button("Play again", position=(0, -124))
for widget in (title, ticket, scoreboard, again):
    stage.add(widget)

fruit = {"apple": items.apple(), "pear": items.pear(), "carrot": items.carrot()}
pictures: dict[Sprite, str] = {}
score = 0
order = choice(list(fruit))
ticket.text = f"Find the {order}."


def pick(event: Event[Sprite, Click]) -> None:
    global score, order
    if score == orders_to_fill:
        return
    name = pictures[event.target]
    if name != order:
        ticket.text = f"That's a {name}. Find the {order}."
        return

    score += 1
    scoreboard.text = f"{score} / {orders_to_fill}"
    if score == orders_to_fill:
        ticket.text = "All orders filled!"
        return

    order = choice([name for name in fruit if name != order])
    ticket.text = f"Find the {order}."


# The three pictures sit a hundred pixels apart.
for x, name in zip((-100, 0, 100), fruit, strict=True):
    card = Sprite(fruit[name].resized(62, 62), x=x)
    stage.add(card)
    pictures[card] = name
    card.on_click(pick)


@again.on_click
def restart(event: Event[Button, None]) -> None:
    global score, order
    score = 0
    order = choice(list(fruit))
    scoreboard.text = f"0 / {orders_to_fill}"
    ticket.text = f"Find the {order}."


if __name__ == "__main__":
    stage.run()
