"""Tiled JSON exports load into ordinary editable TileMaps and authored markers."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Unpack

from ._asset_files import _asset_path
from ._tiled import _GID_MASK, _load_map
from .errors import AssetError
from .geometry import Bounds, Color, Point, _integer, _number
from .tiling import TileMap, _TileUpdate


def _marker[T](markers: Mapping[str, T], name: str) -> T:
    if name in markers:
        return markers[name]
    matches = [key for key in markers if "/" not in name and key.rsplit("/", 1)[-1] == name]
    if len(matches) == 1:
        return markers[matches[0]]
    raise KeyError(f"Select a marker {name!r}; available: {', '.join(matches or markers)}")


class TiledMap:
    """Import a finite orthogonal JSON map without opening a window or adding objects.

    Load a TMJ file or a game ZIP. For ZIPs with several maps, pass the
    exported map name as map=.

    x/y place the map's top-left in world coordinates. layers contains editable
    TileMaps; points and regions are authored world coordinates, not live parents.
    Unsupported export features raise AssetError instead of changing the artwork.
    """

    __slots__ = ("_background", "_layers", "_points", "_regions", "_tile_names")

    def __init__(
        self,
        path: str | Path,
        *,
        map: str | None = None,
        x: float = 0,
        y: float = 0,
        layer: int | None = 0,
    ) -> None:
        path = Path(path)
        x, y = _number(x, "x"), _number(y, "y")
        if layer is not None:
            layer = _integer(layer, "layer")
        try:
            with _asset_path(path, "assets/maps", ".tmj", map) as source:
                layers, points, regions, background, tile_names = _load_map(
                    source, x, y, layer, root=path if path.is_dir() else None
                )
            self._layers: Mapping[str, TileMap] = MappingProxyType(layers)
            self._points: Mapping[str, Point] = MappingProxyType(points)
            self._regions: Mapping[str, Bounds] = MappingProxyType(regions)
            self._tile_names: Mapping[str, str] = MappingProxyType(tile_names)
            self._background = background
        except (AssetError, ValueError, TypeError, KeyError) as error:
            raise AssetError(f"Cannot import Tiled map {path}: {error}") from error

    @property
    def layers(self) -> Mapping[str, TileMap]:
        """TileMaps in authored painting order; add the level or individual layers to a Stage."""
        return self._layers

    @property
    def points(self) -> Mapping[str, Point]:
        """Named spawn/waypoint positions with qualified layer/name keys."""
        return self._points

    @property
    def regions(self) -> Mapping[str, Bounds]:
        """Named authored rectangles in world coordinates, not automatic colliders."""
        return self._regions

    @property
    def tile_names(self) -> Mapping[str, str]:
        """Authored names by palette key, including imported flipped variants."""
        return self._tile_names

    def tile_keys(self, name: str) -> tuple[str, ...]:
        """Return every untransformed palette key with the exact authored name."""
        return tuple(
            key
            for key, value in self._tile_names.items()
            if value == name and int(key) <= _GID_MASK
        )

    def tile_key(self, name: str) -> str:
        """Resolve an exact tile name to its unique base key, or raise KeyError."""
        keys = self.tile_keys(name)
        if len(keys) == 1:
            return keys[0]
        if keys:
            raise KeyError(f"Multiple tiles named {name!r}: {', '.join(keys)}")
        raise KeyError(f"No tile named {name!r}")

    def update_tile(self, name: str, *, layer: str, **changes: Unpack[_TileUpdate]) -> None:
        """Update a uniquely named tile and its flipped variants in one layer.

        Select a layer explicitly so decorative and physical layers remain
        independent. Use TileMap.update_tile with a palette key for unnamed
        or ambiguous tile names. Settings match TileMap.update_tile.
        """
        tilemap = self.layers[layer]
        base = self.tile_key(name)
        keys = tuple(key for key in tilemap.palette if str(int(key) & _GID_MASK) == base)
        tilemap._update_tiles(keys, changes)

    def point(self, name: str) -> Point:
        """Find an imported world position by qualified or unique short name."""
        return _marker(self._points, name)

    def region(self, name: str) -> Bounds:
        """Find an imported rectangle by qualified or unique short name."""
        return _marker(self._regions, name)

    @property
    def background(self) -> Color | None:
        """Optional authored color; loading never changes a Stage implicitly."""
        return self._background

    @property
    def bounds(self) -> Bounds:
        """Union of the current imported layers' world bounds, derived on access."""
        bounds = tuple(layer.bounds for layer in self.layers.values())
        return Bounds(
            min(b.left for b in bounds),
            min(b.bottom for b in bounds),
            max(b.right for b in bounds),
            max(b.top for b in bounds),
        )
