"""Orchard Orders. Fill six market orders by clicking the correct baskets."""

from random import choice, shuffle

from plocks import Button, Click, Effect, Event, Label, Sprite, Stage, TileMap
from plocks.art import items, scenery, tiles

stage = Stage(720, 440, background="#563948")
stage.add(TileMap(["w" * 12] * 2, {"w": tiles.parquet()}, tile_size=(60, 30), x=-360, y=40))
for x in (-274, 274):
    stage.add(Sprite(scenery.market_stall(), x=x, y=107))
fruit = {
    "apple": items.apple(),
    "pear": items.pear(),
    "carrot": items.carrot(),
    "cupcake": items.cupcake(),
}
positions = ((-229, 14), (-76, 14), (76, 14), (229, 14))
baskets: list[Sprite] = []
pictures: dict[Sprite, str] = {}
score = 0
order = "apple"
title = Label("ORCHARD ORDERS    0 / 6", position=(0, 189), size=30, color="#ffe3a2")
ticket = Label("Find the apple!", position=(0, 139), size=24)
hint = Label("Click the picture that matches the order.", position=(0, -165), size=22)
reset_button = Button("New orders", position=(0, -92), width=145)
for widget in (title, ticket, hint, reset_button):
    stage.add(widget)


def set_order() -> None:
    global order
    names = list(fruit)
    shuffle(names)
    order = choice(names)
    for basket, name in zip(baskets, names, strict=True):
        pictures[basket] = name
        basket.image = fruit[name].resized(72, 72)
    ticket.text = f"Find the {order}!"


def pick(event: Event[Sprite, Click]) -> None:
    global score
    if score == 6:
        return
    basket = event.target
    if pictures[basket] != order:
        hint.text = f"That's a {pictures[basket]}. Look for the {order}."
        flash = basket.animate_effect(Effect.BRIGHTNESS, to=40, seconds=0.12)
        basket.animate_effect(Effect.BRIGHTNESS, to=0, seconds=0.2, after=flash)
        return
    score += 1
    title.text = f"ORCHARD ORDERS    {score} / 6"
    if score == 6:
        ticket.text = "All orders filled!"
        hint.text = "The whole market is happy. Try a new set of orders."
    else:
        hint.text = "Good pick! Here's the next order."
        set_order()


for x, y in positions:
    stage.add(Sprite(items.crate().resized(115, 83), x=x, y=y - 5))
    basket = Sprite(fruit["apple"], x=x, y=y + 18)
    stage.add(basket)
    baskets.append(basket)
    basket.on_click(pick)
set_order()


@reset_button.on_click
def restart(event: Event[Button, None]) -> None:
    global score
    score = 0
    title.text = "ORCHARD ORDERS    0 / 6"
    hint.text = "Click the picture that matches the order."
    set_order()


if __name__ == "__main__":
    stage.run()
