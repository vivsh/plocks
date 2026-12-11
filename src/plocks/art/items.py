"""Built-in items for Plocks games."""

from ..imaging import Image
from ._resources import _load

__all__ = (  # noqa: RUF022 -- gallery order puts starter pictures first
    "coin",
    "key",
    "gem",
    "heart",
    "flag",
    "crate",
    "potion",
    "apple",
    "star",
    "treasure_chest",
    "lantern",
    "plocks_logo",
    "magnifying_glass",
    "compass",
    "treasure_map",
    "shield",
    "crown",
    "magnet",
    "candy",
    "cupcake",
    "carrot",
    "pear",
    "backpack",
    "rubber_duck",
    "hourglass",
    "scroll",
    "trophy",
    "soccer_ball",
    "kite",
    "balloon",
    "medal",
    "life_ring",
    "puzzle_piece",
    "honey_jar",
    "ice_cream",
    "mushroom",
    "blue_shell",
    "crystal_shard",
    "binoculars",
    "parachute",
    "tent",
    "canteen",
)


def coin() -> Image:
    """Load the coin to place in your game."""
    return _load("art", "_pictures", "items", "coin.png")


def key() -> Image:
    """Load the key to place in your game."""
    return _load("art", "_pictures", "items", "key.png")


def gem() -> Image:
    """Load the gem to place in your game."""
    return _load("art", "_pictures", "items", "gem.png")


def heart() -> Image:
    """Load the heart to place in your game."""
    return _load("art", "_pictures", "items", "heart.png")


def flag() -> Image:
    """Load the flag to place in your game."""
    return _load("art", "_pictures", "items", "flag.png")


def crate() -> Image:
    """Load the crate to place in your game."""
    return _load("art", "_pictures", "items", "crate.png")


def potion() -> Image:
    """Load the potion to place in your game."""
    return _load("art", "_pictures", "items", "potion.png")


def apple() -> Image:
    """Load the apple to place in your game."""
    return _load("art", "_pictures", "items", "apple.png")


def star() -> Image:
    """Load the star to place in your game."""
    return _load("art", "_pictures", "items", "star.png")


def treasure_chest() -> Image:
    """Load the treasure chest to place in your game."""
    return _load("art", "_pictures", "items", "treasure_chest.png")


def lantern() -> Image:
    """Load the lantern to place in your game."""
    return _load("art", "_pictures", "items", "lantern.png")


def plocks_logo() -> Image:
    """Load the Plocks logo to place in your game."""
    return _load("assets", "icon.png").resized(48, 48)


def magnifying_glass() -> Image:
    """Load the magnifying glass to place in your game."""
    return _load("art", "_pictures", "items", "magnifying_glass.png")


def compass() -> Image:
    """Load the compass to place in your game."""
    return _load("art", "_pictures", "items", "compass.png")


def treasure_map() -> Image:
    """Load the treasure map to place in your game."""
    return _load("art", "_pictures", "items", "treasure_map.png")


def shield() -> Image:
    """Load the shield to place in your game."""
    return _load("art", "_pictures", "items", "shield.png")


def crown() -> Image:
    """Load the crown to place in your game."""
    return _load("art", "_pictures", "items", "crown.png")


def magnet() -> Image:
    """Load the magnet to place in your game."""
    return _load("art", "_pictures", "items", "magnet.png")


def candy() -> Image:
    """Load the candy to place in your game."""
    return _load("art", "_pictures", "items", "candy.png")


def cupcake() -> Image:
    """Load the cupcake to place in your game."""
    return _load("art", "_pictures", "items", "cupcake.png")


def carrot() -> Image:
    """Load the carrot to place in your game."""
    return _load("art", "_pictures", "items", "carrot.png")


def pear() -> Image:
    """Load the pear to place in your game."""
    return _load("art", "_pictures", "items", "pear.png")


def backpack() -> Image:
    """Load the backpack to place in your game."""
    return _load("art", "_pictures", "items", "backpack.png")


def rubber_duck() -> Image:
    """Load the rubber duck to place in your game."""
    return _load("art", "_pictures", "items", "rubber_duck.png")


def hourglass() -> Image:
    """Load the hourglass to place in your game."""
    return _load("art", "_pictures", "items", "hourglass.png")


def scroll() -> Image:
    """Load the scroll to place in your game."""
    return _load("art", "_pictures", "items", "scroll.png")


def trophy() -> Image:
    """Load the trophy to place in your game."""
    return _load("art", "_pictures", "items", "trophy.png")


def soccer_ball() -> Image:
    """Load the soccer ball to place in your game."""
    return _load("art", "_pictures", "items", "soccer_ball.png")


def kite() -> Image:
    """Load the kite to place in your game."""
    return _load("art", "_pictures", "items", "kite.png")


def balloon() -> Image:
    """Load the balloon to place in your game."""
    return _load("art", "_pictures", "items", "balloon.png")


def medal() -> Image:
    """Load the medal to place in your game."""
    return _load("art", "_pictures", "items", "medal.png")


def life_ring() -> Image:
    """Load the life ring to place in your game."""
    return _load("art", "_pictures", "items", "life_ring.png")


def puzzle_piece() -> Image:
    """Load the puzzle piece to place in your game."""
    return _load("art", "_pictures", "items", "puzzle_piece.png")


def honey_jar() -> Image:
    """Load the honey jar to place in your game."""
    return _load("art", "_pictures", "items", "honey_jar.png")


def ice_cream() -> Image:
    """Load the ice cream to place in your game."""
    return _load("art", "_pictures", "items", "ice_cream.png")


def mushroom() -> Image:
    """Load the mushroom to place in your game."""
    return _load("art", "_pictures", "items", "mushroom.png")


def blue_shell() -> Image:
    """Load the blue shell to place in your game."""
    return _load("art", "_pictures", "items", "blue_shell.png")


def crystal_shard() -> Image:
    """Load the crystal shard to place in your game."""
    return _load("art", "_pictures", "items", "crystal_shard.png")


def binoculars() -> Image:
    """Load the binoculars to place in your game."""
    return _load("art", "_pictures", "items", "binoculars.png")


def parachute() -> Image:
    """Load the parachute to place in your game."""
    return _load("art", "_pictures", "items", "parachute.png")


def tent() -> Image:
    """Load the tent to place in your game."""
    return _load("art", "_pictures", "items", "tent.png")


def canteen() -> Image:
    """Load the canteen to place in your game."""
    return _load("art", "_pictures", "items", "canteen.png")
