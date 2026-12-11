"""Built-in tiles for Plocks games."""

from ..imaging import Image
from ._resources import _load

__all__ = (  # noqa: RUF022 -- gallery order puts starter pictures first
    "grass",
    "dirt",
    "stone",
    "brick",
    "sand",
    "water",
    "ice",
    "platform",
    "crystal",
    "cobblestone",
    "moss",
    "cavern",
    "marble",
    "red_shingles",
    "blue_shingles",
    "hex_pavers",
    "blue_mosaic",
    "white_tile",
    "snow",
    "asphalt",
    "concrete",
    "checkerboard",
    "copper_grate",
    "rusted_metal",
    "lava",
    "sandstone",
    "glass",
    "pebbles",
    "forest_roots",
    "autumn_leaves",
    "seagrass",
    "mud",
    "alien_gravel",
    "gold_ore",
    "silver_ore",
    "parquet",
    "straw_mat",
    "red_rug",
    "granite",
    "slate",
    "jade",
    "galaxy",
)


def grass() -> Image:
    """Load the grass tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "grass.png")


def dirt() -> Image:
    """Load the dirt tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "dirt.png")


def stone() -> Image:
    """Load the stone tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "stone.png")


def brick() -> Image:
    """Load the brick tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "brick.png")


def sand() -> Image:
    """Load the sand tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "sand.png")


def water() -> Image:
    """Load the water tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "water.png")


def ice() -> Image:
    """Load the ice tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "ice.png")


def platform() -> Image:
    """Load the platform tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "platform.png")


def crystal() -> Image:
    """Load the crystal tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "crystal.png")


def cobblestone() -> Image:
    """Load the cobblestone tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "cobblestone.png")


def moss() -> Image:
    """Load the moss tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "moss.png")


def cavern() -> Image:
    """Load the cavern tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "cavern.png")


def marble() -> Image:
    """Load the marble tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "marble.png")


def red_shingles() -> Image:
    """Load the red shingles tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "red_shingles.png")


def blue_shingles() -> Image:
    """Load the blue shingles tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "blue_shingles.png")


def hex_pavers() -> Image:
    """Load the hex pavers tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "hex_pavers.png")


def blue_mosaic() -> Image:
    """Load the blue mosaic tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "blue_mosaic.png")


def white_tile() -> Image:
    """Load the white tile tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "white_tile.png")


def snow() -> Image:
    """Load the snow tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "snow.png")


def asphalt() -> Image:
    """Load the asphalt tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "asphalt.png")


def concrete() -> Image:
    """Load the concrete tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "concrete.png")


def checkerboard() -> Image:
    """Load the checkerboard tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "checkerboard.png")


def copper_grate() -> Image:
    """Load the copper grate tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "copper_grate.png")


def rusted_metal() -> Image:
    """Load the rusted metal tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "rusted_metal.png")


def lava() -> Image:
    """Load the lava tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "lava.png")


def sandstone() -> Image:
    """Load the sandstone tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "sandstone.png")


def glass() -> Image:
    """Load the glass tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "glass.png")


def pebbles() -> Image:
    """Load the pebbles tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "pebbles.png")


def forest_roots() -> Image:
    """Load the forest roots tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "forest_roots.png")


def autumn_leaves() -> Image:
    """Load the autumn leaves tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "autumn_leaves.png")


def seagrass() -> Image:
    """Load the seagrass tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "seagrass.png")


def mud() -> Image:
    """Load the mud tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "mud.png")


def alien_gravel() -> Image:
    """Load the alien gravel tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "alien_gravel.png")


def gold_ore() -> Image:
    """Load the gold ore tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "gold_ore.png")


def silver_ore() -> Image:
    """Load the silver ore tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "silver_ore.png")


def parquet() -> Image:
    """Load the parquet tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "parquet.png")


def straw_mat() -> Image:
    """Load the straw mat tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "straw_mat.png")


def red_rug() -> Image:
    """Load the red rug tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "red_rug.png")


def granite() -> Image:
    """Load the granite tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "granite.png")


def slate() -> Image:
    """Load the slate tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "slate.png")


def jade() -> Image:
    """Load the jade tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "jade.png")


def galaxy() -> Image:
    """Load the galaxy tile (32 × 32 pixels)."""
    return _load("art", "_pictures", "tiles", "galaxy.png")
