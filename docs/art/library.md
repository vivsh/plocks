# Plocks art gallery

[Home](../../README.md) · [Make your first hop](../start/from-scratch.md)

Pick a picture for your game. All 168 pictures come with Plocks.

[Characters](#characters) · [Items](#items) · [Tiles](#tiles) · [Scenery](#scenery)

Copy the import for your section, then use the code under a picture.
For example, `Sprite(characters.frog())` makes a frog sprite.

To browse the same pictures on your computer, run `plocks art`.
Pick a picture and click **Copy code**. The desktop gallery works offline.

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
