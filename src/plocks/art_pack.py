"""A local catalog of portable game artwork."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from ._asset_files import _candidates, _pack_paths
from .animation_sheet import AnimationSheet
from .errors import AssetError
from .geometry import Point
from .imaging import Anchor, Image
from .tiled import TiledMap


@dataclass(frozen=True, slots=True, init=False, eq=False)
class ArtPack:
    """Open a ZIP or unpacked artwork directory by its local path.

    Load named images, sheets and maps on demand. Every map has independent
    editable layers. Loaded assets remain usable after the source is closed.
    Invalid artwork and ambiguous selections raise AssetError.
    """

    _path: Path

    def __init__(self, path: str | Path) -> None:
        source = Path(path).absolute()
        if source.is_symlink() or source.is_junction():
            raise AssetError(f"Use a local artwork path without symlinks or junctions: {source}")
        source = source.resolve()
        with _pack_paths(source) as (_, members):
            if not (
                _candidates(members, "assets/sprites", ".png")
                or _candidates(members, "assets/maps", ".tmj")
            ):
                raise AssetError(f"No exported sheets or maps in artwork: {source}")
        object.__setattr__(self, "_path", source)

    @property
    def sheets(self) -> tuple[str, ...]:
        """Available sprite sheet export names, in sorted order."""
        with _pack_paths(self._path) as (_, members):
            return tuple(
                sorted(member.stem for member in _candidates(members, "assets/sprites", ".png"))
            )

    @property
    def maps(self) -> tuple[str, ...]:
        """Available map export names, in sorted order."""
        with _pack_paths(self._path) as (_, members):
            return tuple(
                sorted(member.stem for member in _candidates(members, "assets/maps", ".tmj"))
            )

    def sheet(
        self, name: str | None = None, *, anchor: Anchor | Point | None = None
    ) -> AnimationSheet:
        """Load a named sheet; omit the name if the pack has only one."""
        return AnimationSheet(self._path, sprite=name, anchor=anchor)

    def image(
        self,
        name: str | None = None,
        *,
        frame: str | int = 0,
        anchor: Anchor | Point | None = None,
    ) -> Image:
        """Load one immutable image by sheet and frame name or zero-based index."""
        return self.sheet(name, anchor=anchor).frame(frame)

    def map(
        self,
        name: str | None = None,
        *,
        x: float = 0,
        y: float = 0,
        layer: int | None = None,
    ) -> TiledMap:
        """Load editable map layers. By default they appear behind ordinary sprites.

        x/y locate the top-left of the map in world pixels. Set layer to choose
        the first layer number explicitly. Omit name for a single-map pack.
        """
        return TiledMap(self._path, map=name, x=x, y=y, layer=layer)
