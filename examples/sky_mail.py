"""Click the mailbox. The bird delivers a letter and flies home."""

from plocks import Action, Click, Event, Label, Sprite, Stage
from plocks.art import characters, scenery

stage = Stage(background="skyblue")
home = -100
bird = Sprite(characters.bird(), x=home)
mailbox = Sprite(scenery.mailbox(), x=100)
stage.add(bird)
stage.add(mailbox)
stage.add(Label("Click the mailbox to send a letter", position=(0, 120), color="midnightblue"))

trip = bird.sequence()
trip.glide_to(x=mailbox.x, seconds=1)
trip.say("Special delivery!", seconds=0.8)
trip.glide_to(x=home, seconds=1)


@mailbox.on_click
def deliver(event: Event[Sprite, Click]) -> Action:
    return bird.act(trip)


if __name__ == "__main__":
    stage.run()
