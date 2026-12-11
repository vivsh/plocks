# Plocks art gallery

[Home](../../README.md) · [Make your first hop](../start/from-scratch.md)

Pick a picture for your game. People, animals, and living fantasy characters have eight poses each.

[Characters](#characters) · [Character poses](#character-poses) · [Items](#items) · [Tiles](#tiles) · [Scenery](#scenery)

Copy the import for your section, then use the code under a picture.
For example, `Sprite(characters.frog())` makes a frog sprite.

To browse the same pictures on your computer, run `plocks art`.
Pick a picture and click **Copy code**. In the Characters tab, select a character
and click **See poses** when the button is shown. The desktop gallery works offline.

## Characters

Pick someone to star in your game. Characters are anchored at their feet, so they can stand on the same floor when you swap images.

```python
from plocks.art import characters
```

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/dinosaur.png" alt="Dinosaur" height="56"><br><code>characters.dinosaur()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bird.png" alt="Bird" height="56"><br><code>characters.bird()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/frog.png" alt="Frog" height="56"><br><code>characters.frog()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/explorer.png" alt="Explorer" height="56"><br><code>characters.explorer()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/robot.png" alt="Robot" height="56"><br><code>characters.robot()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/slime.png" alt="Slime" height="56"><br><code>characters.slime()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/rabbit.png" alt="Rabbit" height="56"><br><code>characters.rabbit()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/fox.png" alt="Fox" height="56"><br><code>characters.fox()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/crab.png" alt="Crab" height="56"><br><code>characters.crab()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/raccoon.png" alt="Raccoon" height="56"><br><code>characters.raccoon()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/ghost.png" alt="Ghost" height="56"><br><code>characters.ghost()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/turtle.png" alt="Turtle" height="56"><br><code>characters.turtle()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/squirrel.png" alt="Squirrel" height="56"><br><code>characters.squirrel()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bear.png" alt="Bear" height="56"><br><code>characters.bear()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/duck.png" alt="Duck" height="56"><br><code>characters.duck()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/penguin.png" alt="Penguin" height="56"><br><code>characters.penguin()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/dragon.png" alt="Dragon" height="56"><br><code>characters.dragon()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/octopus.png" alt="Octopus" height="56"><br><code>characters.octopus()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/owl.png" alt="Owl" height="56"><br><code>characters.owl()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/axolotl.png" alt="Axolotl" height="56"><br><code>characters.axolotl()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/cat.png" alt="Cat" height="56"><br><code>characters.cat()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/puppy.png" alt="Puppy" height="56"><br><code>characters.puppy()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/whale.png" alt="Whale" height="56"><br><code>characters.whale()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/seal.png" alt="Seal" height="56"><br><code>characters.seal()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/ladybug.png" alt="Ladybug" height="56"><br><code>characters.ladybug()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bee.png" alt="Bee" height="56"><br><code>characters.bee()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/butterfly.png" alt="Butterfly" height="56"><br><code>characters.butterfly()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/astronaut.png" alt="Astronaut" height="56"><br><code>characters.astronaut()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/gardener.png" alt="Gardener" height="56"><br><code>characters.gardener()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/chef.png" alt="Chef" height="56"><br><code>characters.chef()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/wizard.png" alt="Wizard" height="56"><br><code>characters.wizard()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/knight.png" alt="Knight" height="56"><br><code>characters.knight()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/pirate.png" alt="Pirate" height="56"><br><code>characters.pirate()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/firefighter.png" alt="Firefighter" height="56"><br><code>characters.firefighter()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/alien.png" alt="Alien" height="56"><br><code>characters.alien()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/yeti.png" alt="Yeti" height="56"><br><code>characters.yeti()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/mummy.png" alt="Mummy" height="56"><br><code>characters.mummy()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/pumpkin_monster.png" alt="Pumpkin monster" height="56"><br><code>characters.pumpkin_monster()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/walking_cactus.png" alt="Walking cactus" height="56"><br><code>characters.walking_cactus()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/snail.png" alt="Snail" height="56"><br><code>characters.snail()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/cloud_creature.png" alt="Cloud creature" height="56"><br><code>characters.cloud_creature()</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/shark.png" alt="Shark" height="56"><br><code>characters.shark()</code></td>
</tr>
</tbody>
</table>

[Back to collections](#plocks-art-gallery)

## Character poses

Expand a character to see its poses. You can use the same pose names for any
character in this list. For example, `characters.frog(pose="jump")` gives you
the frog’s jump picture. `characters.frog()` gives you its idle picture.

<details>
<summary>Dinosaur</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/dinosaur.png" alt="Dinosaur, idle pose" height="56"><br><code>characters.dinosaur(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/dinosaur/ready.png" alt="Dinosaur, ready pose" height="56"><br><code>characters.dinosaur(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/dinosaur/move.png" alt="Dinosaur, move pose" height="56"><br><code>characters.dinosaur(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/dinosaur/jump.png" alt="Dinosaur, jump pose" height="56"><br><code>characters.dinosaur(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/dinosaur/celebrate.png" alt="Dinosaur, celebrate pose" height="56"><br><code>characters.dinosaur(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/dinosaur/surprised.png" alt="Dinosaur, surprised pose" height="56"><br><code>characters.dinosaur(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/dinosaur/tired.png" alt="Dinosaur, tired pose" height="56"><br><code>characters.dinosaur(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/dinosaur/sleep.png" alt="Dinosaur, sleep pose" height="56"><br><code>characters.dinosaur(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Bird</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/bird.png" alt="Bird, idle pose" height="56"><br><code>characters.bird(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bird/ready.png" alt="Bird, ready pose" height="56"><br><code>characters.bird(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bird/move.png" alt="Bird, move pose" height="56"><br><code>characters.bird(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/bird/jump.png" alt="Bird, jump pose" height="56"><br><code>characters.bird(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bird/celebrate.png" alt="Bird, celebrate pose" height="56"><br><code>characters.bird(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bird/surprised.png" alt="Bird, surprised pose" height="56"><br><code>characters.bird(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/bird/tired.png" alt="Bird, tired pose" height="56"><br><code>characters.bird(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bird/sleep.png" alt="Bird, sleep pose" height="56"><br><code>characters.bird(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Frog</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/frog.png" alt="Frog, idle pose" height="56"><br><code>characters.frog(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/frog/ready.png" alt="Frog, ready pose" height="56"><br><code>characters.frog(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/frog/move.png" alt="Frog, move pose" height="56"><br><code>characters.frog(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/frog/jump.png" alt="Frog, jump pose" height="56"><br><code>characters.frog(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/frog/celebrate.png" alt="Frog, celebrate pose" height="56"><br><code>characters.frog(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/frog/surprised.png" alt="Frog, surprised pose" height="56"><br><code>characters.frog(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/frog/tired.png" alt="Frog, tired pose" height="56"><br><code>characters.frog(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/frog/sleep.png" alt="Frog, sleep pose" height="56"><br><code>characters.frog(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Explorer</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/explorer.png" alt="Explorer, idle pose" height="56"><br><code>characters.explorer(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/explorer/ready.png" alt="Explorer, ready pose" height="56"><br><code>characters.explorer(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/explorer/move.png" alt="Explorer, move pose" height="56"><br><code>characters.explorer(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/explorer/jump.png" alt="Explorer, jump pose" height="56"><br><code>characters.explorer(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/explorer/celebrate.png" alt="Explorer, celebrate pose" height="56"><br><code>characters.explorer(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/explorer/surprised.png" alt="Explorer, surprised pose" height="56"><br><code>characters.explorer(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/explorer/tired.png" alt="Explorer, tired pose" height="56"><br><code>characters.explorer(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/explorer/sleep.png" alt="Explorer, sleep pose" height="56"><br><code>characters.explorer(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Slime</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/slime.png" alt="Slime, idle pose" height="56"><br><code>characters.slime(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/slime/ready.png" alt="Slime, ready pose" height="56"><br><code>characters.slime(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/slime/move.png" alt="Slime, move pose" height="56"><br><code>characters.slime(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/slime/jump.png" alt="Slime, jump pose" height="56"><br><code>characters.slime(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/slime/celebrate.png" alt="Slime, celebrate pose" height="56"><br><code>characters.slime(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/slime/surprised.png" alt="Slime, surprised pose" height="56"><br><code>characters.slime(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/slime/tired.png" alt="Slime, tired pose" height="56"><br><code>characters.slime(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/slime/sleep.png" alt="Slime, sleep pose" height="56"><br><code>characters.slime(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Rabbit</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/rabbit.png" alt="Rabbit, idle pose" height="56"><br><code>characters.rabbit(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/rabbit/ready.png" alt="Rabbit, ready pose" height="56"><br><code>characters.rabbit(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/rabbit/move.png" alt="Rabbit, move pose" height="56"><br><code>characters.rabbit(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/rabbit/jump.png" alt="Rabbit, jump pose" height="56"><br><code>characters.rabbit(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/rabbit/celebrate.png" alt="Rabbit, celebrate pose" height="56"><br><code>characters.rabbit(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/rabbit/surprised.png" alt="Rabbit, surprised pose" height="56"><br><code>characters.rabbit(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/rabbit/tired.png" alt="Rabbit, tired pose" height="56"><br><code>characters.rabbit(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/rabbit/sleep.png" alt="Rabbit, sleep pose" height="56"><br><code>characters.rabbit(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Fox</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/fox.png" alt="Fox, idle pose" height="56"><br><code>characters.fox(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/fox/ready.png" alt="Fox, ready pose" height="56"><br><code>characters.fox(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/fox/move.png" alt="Fox, move pose" height="56"><br><code>characters.fox(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/fox/jump.png" alt="Fox, jump pose" height="56"><br><code>characters.fox(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/fox/celebrate.png" alt="Fox, celebrate pose" height="56"><br><code>characters.fox(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/fox/surprised.png" alt="Fox, surprised pose" height="56"><br><code>characters.fox(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/fox/tired.png" alt="Fox, tired pose" height="56"><br><code>characters.fox(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/fox/sleep.png" alt="Fox, sleep pose" height="56"><br><code>characters.fox(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Crab</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/crab.png" alt="Crab, idle pose" height="56"><br><code>characters.crab(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/crab/ready.png" alt="Crab, ready pose" height="56"><br><code>characters.crab(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/crab/move.png" alt="Crab, move pose" height="56"><br><code>characters.crab(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/crab/jump.png" alt="Crab, jump pose" height="56"><br><code>characters.crab(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/crab/celebrate.png" alt="Crab, celebrate pose" height="56"><br><code>characters.crab(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/crab/surprised.png" alt="Crab, surprised pose" height="56"><br><code>characters.crab(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/crab/tired.png" alt="Crab, tired pose" height="56"><br><code>characters.crab(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/crab/sleep.png" alt="Crab, sleep pose" height="56"><br><code>characters.crab(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Raccoon</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/raccoon.png" alt="Raccoon, idle pose" height="56"><br><code>characters.raccoon(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/raccoon/ready.png" alt="Raccoon, ready pose" height="56"><br><code>characters.raccoon(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/raccoon/move.png" alt="Raccoon, move pose" height="56"><br><code>characters.raccoon(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/raccoon/jump.png" alt="Raccoon, jump pose" height="56"><br><code>characters.raccoon(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/raccoon/celebrate.png" alt="Raccoon, celebrate pose" height="56"><br><code>characters.raccoon(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/raccoon/surprised.png" alt="Raccoon, surprised pose" height="56"><br><code>characters.raccoon(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/raccoon/tired.png" alt="Raccoon, tired pose" height="56"><br><code>characters.raccoon(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/raccoon/sleep.png" alt="Raccoon, sleep pose" height="56"><br><code>characters.raccoon(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Turtle</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/turtle.png" alt="Turtle, idle pose" height="56"><br><code>characters.turtle(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/turtle/ready.png" alt="Turtle, ready pose" height="56"><br><code>characters.turtle(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/turtle/move.png" alt="Turtle, move pose" height="56"><br><code>characters.turtle(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/turtle/jump.png" alt="Turtle, jump pose" height="56"><br><code>characters.turtle(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/turtle/celebrate.png" alt="Turtle, celebrate pose" height="56"><br><code>characters.turtle(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/turtle/surprised.png" alt="Turtle, surprised pose" height="56"><br><code>characters.turtle(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/turtle/tired.png" alt="Turtle, tired pose" height="56"><br><code>characters.turtle(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/turtle/sleep.png" alt="Turtle, sleep pose" height="56"><br><code>characters.turtle(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Squirrel</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/squirrel.png" alt="Squirrel, idle pose" height="56"><br><code>characters.squirrel(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/squirrel/ready.png" alt="Squirrel, ready pose" height="56"><br><code>characters.squirrel(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/squirrel/move.png" alt="Squirrel, move pose" height="56"><br><code>characters.squirrel(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/squirrel/jump.png" alt="Squirrel, jump pose" height="56"><br><code>characters.squirrel(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/squirrel/celebrate.png" alt="Squirrel, celebrate pose" height="56"><br><code>characters.squirrel(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/squirrel/surprised.png" alt="Squirrel, surprised pose" height="56"><br><code>characters.squirrel(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/squirrel/tired.png" alt="Squirrel, tired pose" height="56"><br><code>characters.squirrel(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/squirrel/sleep.png" alt="Squirrel, sleep pose" height="56"><br><code>characters.squirrel(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Bear</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/bear.png" alt="Bear, idle pose" height="56"><br><code>characters.bear(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bear/ready.png" alt="Bear, ready pose" height="56"><br><code>characters.bear(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bear/move.png" alt="Bear, move pose" height="56"><br><code>characters.bear(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/bear/jump.png" alt="Bear, jump pose" height="56"><br><code>characters.bear(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bear/celebrate.png" alt="Bear, celebrate pose" height="56"><br><code>characters.bear(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bear/surprised.png" alt="Bear, surprised pose" height="56"><br><code>characters.bear(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/bear/tired.png" alt="Bear, tired pose" height="56"><br><code>characters.bear(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bear/sleep.png" alt="Bear, sleep pose" height="56"><br><code>characters.bear(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Duck</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/duck.png" alt="Duck, idle pose" height="56"><br><code>characters.duck(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/duck/ready.png" alt="Duck, ready pose" height="56"><br><code>characters.duck(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/duck/move.png" alt="Duck, move pose" height="56"><br><code>characters.duck(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/duck/jump.png" alt="Duck, jump pose" height="56"><br><code>characters.duck(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/duck/celebrate.png" alt="Duck, celebrate pose" height="56"><br><code>characters.duck(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/duck/surprised.png" alt="Duck, surprised pose" height="56"><br><code>characters.duck(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/duck/tired.png" alt="Duck, tired pose" height="56"><br><code>characters.duck(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/duck/sleep.png" alt="Duck, sleep pose" height="56"><br><code>characters.duck(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Penguin</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/penguin.png" alt="Penguin, idle pose" height="56"><br><code>characters.penguin(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/penguin/ready.png" alt="Penguin, ready pose" height="56"><br><code>characters.penguin(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/penguin/move.png" alt="Penguin, move pose" height="56"><br><code>characters.penguin(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/penguin/jump.png" alt="Penguin, jump pose" height="56"><br><code>characters.penguin(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/penguin/celebrate.png" alt="Penguin, celebrate pose" height="56"><br><code>characters.penguin(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/penguin/surprised.png" alt="Penguin, surprised pose" height="56"><br><code>characters.penguin(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/penguin/tired.png" alt="Penguin, tired pose" height="56"><br><code>characters.penguin(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/penguin/sleep.png" alt="Penguin, sleep pose" height="56"><br><code>characters.penguin(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Dragon</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/dragon.png" alt="Dragon, idle pose" height="56"><br><code>characters.dragon(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/dragon/ready.png" alt="Dragon, ready pose" height="56"><br><code>characters.dragon(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/dragon/move.png" alt="Dragon, move pose" height="56"><br><code>characters.dragon(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/dragon/jump.png" alt="Dragon, jump pose" height="56"><br><code>characters.dragon(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/dragon/celebrate.png" alt="Dragon, celebrate pose" height="56"><br><code>characters.dragon(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/dragon/surprised.png" alt="Dragon, surprised pose" height="56"><br><code>characters.dragon(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/dragon/tired.png" alt="Dragon, tired pose" height="56"><br><code>characters.dragon(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/dragon/sleep.png" alt="Dragon, sleep pose" height="56"><br><code>characters.dragon(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Octopus</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/octopus.png" alt="Octopus, idle pose" height="56"><br><code>characters.octopus(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/octopus/ready.png" alt="Octopus, ready pose" height="56"><br><code>characters.octopus(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/octopus/move.png" alt="Octopus, move pose" height="56"><br><code>characters.octopus(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/octopus/jump.png" alt="Octopus, jump pose" height="56"><br><code>characters.octopus(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/octopus/celebrate.png" alt="Octopus, celebrate pose" height="56"><br><code>characters.octopus(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/octopus/surprised.png" alt="Octopus, surprised pose" height="56"><br><code>characters.octopus(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/octopus/tired.png" alt="Octopus, tired pose" height="56"><br><code>characters.octopus(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/octopus/sleep.png" alt="Octopus, sleep pose" height="56"><br><code>characters.octopus(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Owl</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/owl.png" alt="Owl, idle pose" height="56"><br><code>characters.owl(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/owl/ready.png" alt="Owl, ready pose" height="56"><br><code>characters.owl(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/owl/move.png" alt="Owl, move pose" height="56"><br><code>characters.owl(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/owl/jump.png" alt="Owl, jump pose" height="56"><br><code>characters.owl(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/owl/celebrate.png" alt="Owl, celebrate pose" height="56"><br><code>characters.owl(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/owl/surprised.png" alt="Owl, surprised pose" height="56"><br><code>characters.owl(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/owl/tired.png" alt="Owl, tired pose" height="56"><br><code>characters.owl(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/owl/sleep.png" alt="Owl, sleep pose" height="56"><br><code>characters.owl(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Axolotl</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/axolotl.png" alt="Axolotl, idle pose" height="56"><br><code>characters.axolotl(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/axolotl/ready.png" alt="Axolotl, ready pose" height="56"><br><code>characters.axolotl(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/axolotl/move.png" alt="Axolotl, move pose" height="56"><br><code>characters.axolotl(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/axolotl/jump.png" alt="Axolotl, jump pose" height="56"><br><code>characters.axolotl(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/axolotl/celebrate.png" alt="Axolotl, celebrate pose" height="56"><br><code>characters.axolotl(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/axolotl/surprised.png" alt="Axolotl, surprised pose" height="56"><br><code>characters.axolotl(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/axolotl/tired.png" alt="Axolotl, tired pose" height="56"><br><code>characters.axolotl(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/axolotl/sleep.png" alt="Axolotl, sleep pose" height="56"><br><code>characters.axolotl(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Cat</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/cat.png" alt="Cat, idle pose" height="56"><br><code>characters.cat(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/cat/ready.png" alt="Cat, ready pose" height="56"><br><code>characters.cat(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/cat/move.png" alt="Cat, move pose" height="56"><br><code>characters.cat(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/cat/jump.png" alt="Cat, jump pose" height="56"><br><code>characters.cat(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/cat/celebrate.png" alt="Cat, celebrate pose" height="56"><br><code>characters.cat(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/cat/surprised.png" alt="Cat, surprised pose" height="56"><br><code>characters.cat(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/cat/tired.png" alt="Cat, tired pose" height="56"><br><code>characters.cat(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/cat/sleep.png" alt="Cat, sleep pose" height="56"><br><code>characters.cat(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Puppy</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/puppy.png" alt="Puppy, idle pose" height="56"><br><code>characters.puppy(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/puppy/ready.png" alt="Puppy, ready pose" height="56"><br><code>characters.puppy(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/puppy/move.png" alt="Puppy, move pose" height="56"><br><code>characters.puppy(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/puppy/jump.png" alt="Puppy, jump pose" height="56"><br><code>characters.puppy(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/puppy/celebrate.png" alt="Puppy, celebrate pose" height="56"><br><code>characters.puppy(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/puppy/surprised.png" alt="Puppy, surprised pose" height="56"><br><code>characters.puppy(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/puppy/tired.png" alt="Puppy, tired pose" height="56"><br><code>characters.puppy(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/puppy/sleep.png" alt="Puppy, sleep pose" height="56"><br><code>characters.puppy(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Whale</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/whale.png" alt="Whale, idle pose" height="56"><br><code>characters.whale(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/whale/ready.png" alt="Whale, ready pose" height="56"><br><code>characters.whale(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/whale/move.png" alt="Whale, move pose" height="56"><br><code>characters.whale(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/whale/jump.png" alt="Whale, jump pose" height="56"><br><code>characters.whale(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/whale/celebrate.png" alt="Whale, celebrate pose" height="56"><br><code>characters.whale(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/whale/surprised.png" alt="Whale, surprised pose" height="56"><br><code>characters.whale(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/whale/tired.png" alt="Whale, tired pose" height="56"><br><code>characters.whale(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/whale/sleep.png" alt="Whale, sleep pose" height="56"><br><code>characters.whale(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Seal</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/seal.png" alt="Seal, idle pose" height="56"><br><code>characters.seal(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/seal/ready.png" alt="Seal, ready pose" height="56"><br><code>characters.seal(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/seal/move.png" alt="Seal, move pose" height="56"><br><code>characters.seal(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/seal/jump.png" alt="Seal, jump pose" height="56"><br><code>characters.seal(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/seal/celebrate.png" alt="Seal, celebrate pose" height="56"><br><code>characters.seal(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/seal/surprised.png" alt="Seal, surprised pose" height="56"><br><code>characters.seal(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/seal/tired.png" alt="Seal, tired pose" height="56"><br><code>characters.seal(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/seal/sleep.png" alt="Seal, sleep pose" height="56"><br><code>characters.seal(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Ladybug</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/ladybug.png" alt="Ladybug, idle pose" height="56"><br><code>characters.ladybug(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/ladybug/ready.png" alt="Ladybug, ready pose" height="56"><br><code>characters.ladybug(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/ladybug/move.png" alt="Ladybug, move pose" height="56"><br><code>characters.ladybug(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/ladybug/jump.png" alt="Ladybug, jump pose" height="56"><br><code>characters.ladybug(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/ladybug/celebrate.png" alt="Ladybug, celebrate pose" height="56"><br><code>characters.ladybug(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/ladybug/surprised.png" alt="Ladybug, surprised pose" height="56"><br><code>characters.ladybug(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/ladybug/tired.png" alt="Ladybug, tired pose" height="56"><br><code>characters.ladybug(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/ladybug/sleep.png" alt="Ladybug, sleep pose" height="56"><br><code>characters.ladybug(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Bee</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/bee.png" alt="Bee, idle pose" height="56"><br><code>characters.bee(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bee/ready.png" alt="Bee, ready pose" height="56"><br><code>characters.bee(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bee/move.png" alt="Bee, move pose" height="56"><br><code>characters.bee(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/bee/jump.png" alt="Bee, jump pose" height="56"><br><code>characters.bee(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bee/celebrate.png" alt="Bee, celebrate pose" height="56"><br><code>characters.bee(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bee/surprised.png" alt="Bee, surprised pose" height="56"><br><code>characters.bee(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/bee/tired.png" alt="Bee, tired pose" height="56"><br><code>characters.bee(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/bee/sleep.png" alt="Bee, sleep pose" height="56"><br><code>characters.bee(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Butterfly</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/butterfly.png" alt="Butterfly, idle pose" height="56"><br><code>characters.butterfly(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/butterfly/ready.png" alt="Butterfly, ready pose" height="56"><br><code>characters.butterfly(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/butterfly/move.png" alt="Butterfly, move pose" height="56"><br><code>characters.butterfly(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/butterfly/jump.png" alt="Butterfly, jump pose" height="56"><br><code>characters.butterfly(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/butterfly/celebrate.png" alt="Butterfly, celebrate pose" height="56"><br><code>characters.butterfly(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/butterfly/surprised.png" alt="Butterfly, surprised pose" height="56"><br><code>characters.butterfly(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/butterfly/tired.png" alt="Butterfly, tired pose" height="56"><br><code>characters.butterfly(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/butterfly/sleep.png" alt="Butterfly, sleep pose" height="56"><br><code>characters.butterfly(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Astronaut</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/astronaut.png" alt="Astronaut, idle pose" height="56"><br><code>characters.astronaut(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/astronaut/ready.png" alt="Astronaut, ready pose" height="56"><br><code>characters.astronaut(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/astronaut/move.png" alt="Astronaut, move pose" height="56"><br><code>characters.astronaut(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/astronaut/jump.png" alt="Astronaut, jump pose" height="56"><br><code>characters.astronaut(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/astronaut/celebrate.png" alt="Astronaut, celebrate pose" height="56"><br><code>characters.astronaut(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/astronaut/surprised.png" alt="Astronaut, surprised pose" height="56"><br><code>characters.astronaut(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/astronaut/tired.png" alt="Astronaut, tired pose" height="56"><br><code>characters.astronaut(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/astronaut/sleep.png" alt="Astronaut, sleep pose" height="56"><br><code>characters.astronaut(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Gardener</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/gardener.png" alt="Gardener, idle pose" height="56"><br><code>characters.gardener(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/gardener/ready.png" alt="Gardener, ready pose" height="56"><br><code>characters.gardener(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/gardener/move.png" alt="Gardener, move pose" height="56"><br><code>characters.gardener(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/gardener/jump.png" alt="Gardener, jump pose" height="56"><br><code>characters.gardener(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/gardener/celebrate.png" alt="Gardener, celebrate pose" height="56"><br><code>characters.gardener(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/gardener/surprised.png" alt="Gardener, surprised pose" height="56"><br><code>characters.gardener(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/gardener/tired.png" alt="Gardener, tired pose" height="56"><br><code>characters.gardener(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/gardener/sleep.png" alt="Gardener, sleep pose" height="56"><br><code>characters.gardener(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Chef</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/chef.png" alt="Chef, idle pose" height="56"><br><code>characters.chef(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/chef/ready.png" alt="Chef, ready pose" height="56"><br><code>characters.chef(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/chef/move.png" alt="Chef, move pose" height="56"><br><code>characters.chef(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/chef/jump.png" alt="Chef, jump pose" height="56"><br><code>characters.chef(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/chef/celebrate.png" alt="Chef, celebrate pose" height="56"><br><code>characters.chef(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/chef/surprised.png" alt="Chef, surprised pose" height="56"><br><code>characters.chef(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/chef/tired.png" alt="Chef, tired pose" height="56"><br><code>characters.chef(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/chef/sleep.png" alt="Chef, sleep pose" height="56"><br><code>characters.chef(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Wizard</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/wizard.png" alt="Wizard, idle pose" height="56"><br><code>characters.wizard(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/wizard/ready.png" alt="Wizard, ready pose" height="56"><br><code>characters.wizard(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/wizard/move.png" alt="Wizard, move pose" height="56"><br><code>characters.wizard(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/wizard/jump.png" alt="Wizard, jump pose" height="56"><br><code>characters.wizard(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/wizard/celebrate.png" alt="Wizard, celebrate pose" height="56"><br><code>characters.wizard(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/wizard/surprised.png" alt="Wizard, surprised pose" height="56"><br><code>characters.wizard(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/wizard/tired.png" alt="Wizard, tired pose" height="56"><br><code>characters.wizard(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/wizard/sleep.png" alt="Wizard, sleep pose" height="56"><br><code>characters.wizard(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Knight</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/knight.png" alt="Knight, idle pose" height="56"><br><code>characters.knight(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/knight/ready.png" alt="Knight, ready pose" height="56"><br><code>characters.knight(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/knight/move.png" alt="Knight, move pose" height="56"><br><code>characters.knight(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/knight/jump.png" alt="Knight, jump pose" height="56"><br><code>characters.knight(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/knight/celebrate.png" alt="Knight, celebrate pose" height="56"><br><code>characters.knight(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/knight/surprised.png" alt="Knight, surprised pose" height="56"><br><code>characters.knight(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/knight/tired.png" alt="Knight, tired pose" height="56"><br><code>characters.knight(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/knight/sleep.png" alt="Knight, sleep pose" height="56"><br><code>characters.knight(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Pirate</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/pirate.png" alt="Pirate, idle pose" height="56"><br><code>characters.pirate(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/pirate/ready.png" alt="Pirate, ready pose" height="56"><br><code>characters.pirate(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/pirate/move.png" alt="Pirate, move pose" height="56"><br><code>characters.pirate(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/pirate/jump.png" alt="Pirate, jump pose" height="56"><br><code>characters.pirate(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/pirate/celebrate.png" alt="Pirate, celebrate pose" height="56"><br><code>characters.pirate(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/pirate/surprised.png" alt="Pirate, surprised pose" height="56"><br><code>characters.pirate(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/pirate/tired.png" alt="Pirate, tired pose" height="56"><br><code>characters.pirate(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/pirate/sleep.png" alt="Pirate, sleep pose" height="56"><br><code>characters.pirate(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Firefighter</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/firefighter.png" alt="Firefighter, idle pose" height="56"><br><code>characters.firefighter(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/firefighter/ready.png" alt="Firefighter, ready pose" height="56"><br><code>characters.firefighter(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/firefighter/move.png" alt="Firefighter, move pose" height="56"><br><code>characters.firefighter(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/firefighter/jump.png" alt="Firefighter, jump pose" height="56"><br><code>characters.firefighter(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/firefighter/celebrate.png" alt="Firefighter, celebrate pose" height="56"><br><code>characters.firefighter(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/firefighter/surprised.png" alt="Firefighter, surprised pose" height="56"><br><code>characters.firefighter(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/firefighter/tired.png" alt="Firefighter, tired pose" height="56"><br><code>characters.firefighter(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/firefighter/sleep.png" alt="Firefighter, sleep pose" height="56"><br><code>characters.firefighter(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Alien</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/alien.png" alt="Alien, idle pose" height="56"><br><code>characters.alien(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/alien/ready.png" alt="Alien, ready pose" height="56"><br><code>characters.alien(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/alien/move.png" alt="Alien, move pose" height="56"><br><code>characters.alien(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/alien/jump.png" alt="Alien, jump pose" height="56"><br><code>characters.alien(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/alien/celebrate.png" alt="Alien, celebrate pose" height="56"><br><code>characters.alien(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/alien/surprised.png" alt="Alien, surprised pose" height="56"><br><code>characters.alien(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/alien/tired.png" alt="Alien, tired pose" height="56"><br><code>characters.alien(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/alien/sleep.png" alt="Alien, sleep pose" height="56"><br><code>characters.alien(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Yeti</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/yeti.png" alt="Yeti, idle pose" height="56"><br><code>characters.yeti(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/yeti/ready.png" alt="Yeti, ready pose" height="56"><br><code>characters.yeti(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/yeti/move.png" alt="Yeti, move pose" height="56"><br><code>characters.yeti(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/yeti/jump.png" alt="Yeti, jump pose" height="56"><br><code>characters.yeti(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/yeti/celebrate.png" alt="Yeti, celebrate pose" height="56"><br><code>characters.yeti(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/yeti/surprised.png" alt="Yeti, surprised pose" height="56"><br><code>characters.yeti(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/yeti/tired.png" alt="Yeti, tired pose" height="56"><br><code>characters.yeti(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/yeti/sleep.png" alt="Yeti, sleep pose" height="56"><br><code>characters.yeti(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Pumpkin Monster</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/pumpkin_monster.png" alt="Pumpkin Monster, idle pose" height="56"><br><code>characters.pumpkin_monster(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/pumpkin_monster/ready.png" alt="Pumpkin Monster, ready pose" height="56"><br><code>characters.pumpkin_monster(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/pumpkin_monster/move.png" alt="Pumpkin Monster, move pose" height="56"><br><code>characters.pumpkin_monster(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/pumpkin_monster/jump.png" alt="Pumpkin Monster, jump pose" height="56"><br><code>characters.pumpkin_monster(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/pumpkin_monster/celebrate.png" alt="Pumpkin Monster, celebrate pose" height="56"><br><code>characters.pumpkin_monster(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/pumpkin_monster/surprised.png" alt="Pumpkin Monster, surprised pose" height="56"><br><code>characters.pumpkin_monster(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/pumpkin_monster/tired.png" alt="Pumpkin Monster, tired pose" height="56"><br><code>characters.pumpkin_monster(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/pumpkin_monster/sleep.png" alt="Pumpkin Monster, sleep pose" height="56"><br><code>characters.pumpkin_monster(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Walking Cactus</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/walking_cactus.png" alt="Walking Cactus, idle pose" height="56"><br><code>characters.walking_cactus(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/walking_cactus/ready.png" alt="Walking Cactus, ready pose" height="56"><br><code>characters.walking_cactus(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/walking_cactus/move.png" alt="Walking Cactus, move pose" height="56"><br><code>characters.walking_cactus(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/walking_cactus/jump.png" alt="Walking Cactus, jump pose" height="56"><br><code>characters.walking_cactus(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/walking_cactus/celebrate.png" alt="Walking Cactus, celebrate pose" height="56"><br><code>characters.walking_cactus(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/walking_cactus/surprised.png" alt="Walking Cactus, surprised pose" height="56"><br><code>characters.walking_cactus(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/walking_cactus/tired.png" alt="Walking Cactus, tired pose" height="56"><br><code>characters.walking_cactus(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/walking_cactus/sleep.png" alt="Walking Cactus, sleep pose" height="56"><br><code>characters.walking_cactus(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Snail</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/snail.png" alt="Snail, idle pose" height="56"><br><code>characters.snail(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/snail/ready.png" alt="Snail, ready pose" height="56"><br><code>characters.snail(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/snail/move.png" alt="Snail, move pose" height="56"><br><code>characters.snail(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/snail/jump.png" alt="Snail, jump pose" height="56"><br><code>characters.snail(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/snail/celebrate.png" alt="Snail, celebrate pose" height="56"><br><code>characters.snail(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/snail/surprised.png" alt="Snail, surprised pose" height="56"><br><code>characters.snail(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/snail/tired.png" alt="Snail, tired pose" height="56"><br><code>characters.snail(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/snail/sleep.png" alt="Snail, sleep pose" height="56"><br><code>characters.snail(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

<details>
<summary>Shark</summary>

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/shark.png" alt="Shark, idle pose" height="56"><br><code>characters.shark(pose="idle")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/shark/ready.png" alt="Shark, ready pose" height="56"><br><code>characters.shark(pose="ready")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/shark/move.png" alt="Shark, move pose" height="56"><br><code>characters.shark(pose="move")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/shark/jump.png" alt="Shark, jump pose" height="56"><br><code>characters.shark(pose="jump")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/shark/celebrate.png" alt="Shark, celebrate pose" height="56"><br><code>characters.shark(pose="celebrate")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/shark/surprised.png" alt="Shark, surprised pose" height="56"><br><code>characters.shark(pose="surprised")</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/characters/shark/tired.png" alt="Shark, tired pose" height="56"><br><code>characters.shark(pose="tired")</code></td>
<td><img src="../../src/plocks/art/_pictures/characters/shark/sleep.png" alt="Shark, sleep pose" height="56"><br><code>characters.shark(pose="sleep")</code></td>
</tr>
</tbody>
</table>

</details>

[Back to collections](#plocks-art-gallery)

## Items

Pick something to collect, carry, or put in your game.

```python
from plocks.art import items
```

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/items/coin.png" alt="Coin" height="56"><br><code>items.coin()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/key.png" alt="Key" height="56"><br><code>items.key()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/gem.png" alt="Gem" height="56"><br><code>items.gem()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/items/heart.png" alt="Heart" height="56"><br><code>items.heart()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/flag.png" alt="Flag" height="56"><br><code>items.flag()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/crate.png" alt="Crate" height="56"><br><code>items.crate()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/items/potion.png" alt="Potion" height="56"><br><code>items.potion()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/apple.png" alt="Apple" height="56"><br><code>items.apple()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/star.png" alt="Star" height="56"><br><code>items.star()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/items/treasure_chest.png" alt="Treasure chest" height="56"><br><code>items.treasure_chest()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/lantern.png" alt="Lantern" height="56"><br><code>items.lantern()</code></td>
<td><img src="../../src/plocks/assets/icon.png" alt="Plocks logo" height="56"><br><code>items.plocks_logo()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/items/magnifying_glass.png" alt="Magnifying glass" height="56"><br><code>items.magnifying_glass()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/compass.png" alt="Compass" height="56"><br><code>items.compass()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/treasure_map.png" alt="Treasure map" height="56"><br><code>items.treasure_map()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/items/shield.png" alt="Shield" height="56"><br><code>items.shield()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/crown.png" alt="Crown" height="56"><br><code>items.crown()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/magnet.png" alt="Magnet" height="56"><br><code>items.magnet()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/items/candy.png" alt="Candy" height="56"><br><code>items.candy()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/cupcake.png" alt="Cupcake" height="56"><br><code>items.cupcake()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/carrot.png" alt="Carrot" height="56"><br><code>items.carrot()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/items/pear.png" alt="Pear" height="56"><br><code>items.pear()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/backpack.png" alt="Backpack" height="56"><br><code>items.backpack()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/rubber_duck.png" alt="Rubber duck" height="56"><br><code>items.rubber_duck()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/items/hourglass.png" alt="Hourglass" height="56"><br><code>items.hourglass()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/scroll.png" alt="Scroll" height="56"><br><code>items.scroll()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/trophy.png" alt="Trophy" height="56"><br><code>items.trophy()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/items/soccer_ball.png" alt="Soccer ball" height="56"><br><code>items.soccer_ball()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/kite.png" alt="Kite" height="56"><br><code>items.kite()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/balloon.png" alt="Balloon" height="56"><br><code>items.balloon()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/items/medal.png" alt="Medal" height="56"><br><code>items.medal()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/life_ring.png" alt="Life ring" height="56"><br><code>items.life_ring()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/puzzle_piece.png" alt="Puzzle piece" height="56"><br><code>items.puzzle_piece()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/items/honey_jar.png" alt="Honey jar" height="56"><br><code>items.honey_jar()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/ice_cream.png" alt="Ice cream" height="56"><br><code>items.ice_cream()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/mushroom.png" alt="Mushroom" height="56"><br><code>items.mushroom()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/items/blue_shell.png" alt="Blue shell" height="56"><br><code>items.blue_shell()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/crystal_shard.png" alt="Crystal shard" height="56"><br><code>items.crystal_shard()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/binoculars.png" alt="Binoculars" height="56"><br><code>items.binoculars()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/items/parachute.png" alt="Parachute" height="56"><br><code>items.parachute()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/tent.png" alt="Tent" height="56"><br><code>items.tent()</code></td>
<td><img src="../../src/plocks/art/_pictures/items/canteen.png" alt="Canteen" height="56"><br><code>items.canteen()</code></td>
</tr>
</tbody>
</table>

[Back to collections](#plocks-art-gallery)

## Tiles

Build a floor, wall, or path. Every tile is 32 × 32 pixels and fits in a `TileMap` palette.

```python
from plocks.art import tiles
```

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/tiles/grass.png" alt="Grass" height="56"><br><code>tiles.grass()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/dirt.png" alt="Dirt" height="56"><br><code>tiles.dirt()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/stone.png" alt="Stone" height="56"><br><code>tiles.stone()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/tiles/brick.png" alt="Brick" height="56"><br><code>tiles.brick()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/sand.png" alt="Sand" height="56"><br><code>tiles.sand()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/water.png" alt="Water" height="56"><br><code>tiles.water()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/tiles/ice.png" alt="Ice" height="56"><br><code>tiles.ice()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/platform.png" alt="Platform" height="56"><br><code>tiles.platform()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/crystal.png" alt="Crystal" height="56"><br><code>tiles.crystal()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/tiles/cobblestone.png" alt="Cobblestone" height="56"><br><code>tiles.cobblestone()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/moss.png" alt="Moss" height="56"><br><code>tiles.moss()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/cavern.png" alt="Cavern" height="56"><br><code>tiles.cavern()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/tiles/marble.png" alt="Marble" height="56"><br><code>tiles.marble()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/red_shingles.png" alt="Red shingles" height="56"><br><code>tiles.red_shingles()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/blue_shingles.png" alt="Blue shingles" height="56"><br><code>tiles.blue_shingles()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/tiles/hex_pavers.png" alt="Hex pavers" height="56"><br><code>tiles.hex_pavers()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/blue_mosaic.png" alt="Blue mosaic" height="56"><br><code>tiles.blue_mosaic()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/white_tile.png" alt="White tile" height="56"><br><code>tiles.white_tile()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/tiles/snow.png" alt="Snow" height="56"><br><code>tiles.snow()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/asphalt.png" alt="Asphalt" height="56"><br><code>tiles.asphalt()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/concrete.png" alt="Concrete" height="56"><br><code>tiles.concrete()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/tiles/checkerboard.png" alt="Checkerboard" height="56"><br><code>tiles.checkerboard()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/copper_grate.png" alt="Copper grate" height="56"><br><code>tiles.copper_grate()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/rusted_metal.png" alt="Rusted metal" height="56"><br><code>tiles.rusted_metal()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/tiles/lava.png" alt="Lava" height="56"><br><code>tiles.lava()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/sandstone.png" alt="Sandstone" height="56"><br><code>tiles.sandstone()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/glass.png" alt="Glass" height="56"><br><code>tiles.glass()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/tiles/pebbles.png" alt="Pebbles" height="56"><br><code>tiles.pebbles()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/forest_roots.png" alt="Forest roots" height="56"><br><code>tiles.forest_roots()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/autumn_leaves.png" alt="Autumn leaves" height="56"><br><code>tiles.autumn_leaves()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/tiles/seagrass.png" alt="Seagrass" height="56"><br><code>tiles.seagrass()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/mud.png" alt="Mud" height="56"><br><code>tiles.mud()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/alien_gravel.png" alt="Alien gravel" height="56"><br><code>tiles.alien_gravel()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/tiles/gold_ore.png" alt="Gold ore" height="56"><br><code>tiles.gold_ore()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/silver_ore.png" alt="Silver ore" height="56"><br><code>tiles.silver_ore()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/parquet.png" alt="Parquet" height="56"><br><code>tiles.parquet()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/tiles/straw_mat.png" alt="Straw mat" height="56"><br><code>tiles.straw_mat()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/red_rug.png" alt="Red rug" height="56"><br><code>tiles.red_rug()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/granite.png" alt="Granite" height="56"><br><code>tiles.granite()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/tiles/slate.png" alt="Slate" height="56"><br><code>tiles.slate()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/jade.png" alt="Jade" height="56"><br><code>tiles.jade()</code></td>
<td><img src="../../src/plocks/art/_pictures/tiles/galaxy.png" alt="Galaxy" height="56"><br><code>tiles.galaxy()</code></td>
</tr>
</tbody>
</table>

[Back to collections](#plocks-art-gallery)

## Scenery

Place trees, buildings, and other decorations. Use the desert as a backdrop with `TiledBackground(scenery.desert())`.

```python
from plocks.art import scenery
```

<table>
<tbody>
<tr>
<td><img src="../../src/plocks/art/_pictures/scenery/cloud.png" alt="Cloud" height="56"><br><code>scenery.cloud()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/tree.png" alt="Tree" height="56"><br><code>scenery.tree()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/bush.png" alt="Bush" height="56"><br><code>scenery.bush()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/scenery/cactus.png" alt="Cactus" height="56"><br><code>scenery.cactus()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/boulder.png" alt="Boulder" height="56"><br><code>scenery.boulder()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/daisies.png" alt="Daisies" height="56"><br><code>scenery.daisies()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/scenery/mushroom.png" alt="Mushroom" height="56"><br><code>scenery.mushroom()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/fir_tree.png" alt="Fir tree" height="56"><br><code>scenery.fir_tree()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/signpost.png" alt="Signpost" height="56"><br><code>scenery.signpost()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/scenery/stone_arch.png" alt="Stone arch" height="56"><br><code>scenery.stone_arch()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/snowy_tree.png" alt="Snowy tree" height="56"><br><code>scenery.snowy_tree()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/desert.png" alt="Desert" height="56"><br><code>scenery.desert()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/scenery/palm_tree.png" alt="Palm tree" height="56"><br><code>scenery.palm_tree()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/autumn_tree.png" alt="Autumn tree" height="56"><br><code>scenery.autumn_tree()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/willow.png" alt="Willow" height="56"><br><code>scenery.willow()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/scenery/dead_tree.png" alt="Dead tree" height="56"><br><code>scenery.dead_tree()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/birch.png" alt="Birch" height="56"><br><code>scenery.birch()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/rosebush.png" alt="Rosebush" height="56"><br><code>scenery.rosebush()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/scenery/reeds.png" alt="Reeds" height="56"><br><code>scenery.reeds()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/lavender.png" alt="Lavender" height="56"><br><code>scenery.lavender()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/sunflower.png" alt="Sunflower" height="56"><br><code>scenery.sunflower()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/scenery/fern.png" alt="Fern" height="56"><br><code>scenery.fern()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/coral.png" alt="Coral" height="56"><br><code>scenery.coral()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/seaweed.png" alt="Seaweed" height="56"><br><code>scenery.seaweed()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/scenery/tide_pool.png" alt="Tide pool" height="56"><br><code>scenery.tide_pool()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/stalagmite.png" alt="Stalagmite" height="56"><br><code>scenery.stalagmite()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/icicles.png" alt="Icicles" height="56"><br><code>scenery.icicles()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/scenery/bridge.png" alt="Bridge" height="56"><br><code>scenery.bridge()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/ruin_column.png" alt="Ruin column" height="56"><br><code>scenery.ruin_column()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/broken_wall.png" alt="Broken wall" height="56"><br><code>scenery.broken_wall()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/scenery/fence.png" alt="Fence" height="56"><br><code>scenery.fence()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/lantern_post.png" alt="Lantern post" height="56"><br><code>scenery.lantern_post()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/mailbox.png" alt="Mailbox" height="56"><br><code>scenery.mailbox()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/scenery/market_stall.png" alt="Market stall" height="56"><br><code>scenery.market_stall()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/bench.png" alt="Bench" height="56"><br><code>scenery.bench()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/wishing_well.png" alt="Wishing well" height="56"><br><code>scenery.wishing_well()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/scenery/stone_totem.png" alt="Stone totem" height="56"><br><code>scenery.stone_totem()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/campfire.png" alt="Campfire" height="56"><br><code>scenery.campfire()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/hay_bale.png" alt="Hay bale" height="56"><br><code>scenery.hay_bale()</code></td>
</tr>
<tr>
<td><img src="../../src/plocks/art/_pictures/scenery/waterfall.png" alt="Waterfall" height="56"><br><code>scenery.waterfall()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/cottage.png" alt="Cottage" height="56"><br><code>scenery.cottage()</code></td>
<td><img src="../../src/plocks/art/_pictures/scenery/lighthouse.png" alt="Lighthouse" height="56"><br><code>scenery.lighthouse()</code></td>
</tr>
</tbody>
</table>

[Back to collections](#plocks-art-gallery)
