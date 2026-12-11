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
