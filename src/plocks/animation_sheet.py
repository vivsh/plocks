"""Neutral PNG/JSON animation sheets loaded from files or game artwork ZIPs."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType

from ._asset_files import _asset_image, _asset_path, _reference
from ._asset_json import _array, _document, _float, _int, _object, _text
from .errors import AssetError
from .geometry import Point
from .imaging import Anchor, Image, ImageGrid, _anchor
from .physics import Box, Circle
from .scripts import Script
from .sprites import Sprite


@dataclass(frozen=True, slots=True, init=False, eq=False)
class AnimationSheet:
    """Load immutable frames, authored anchors and named clips with step durations.

    Pass a PNG with its sibling JSON (or explicit metadata), or a game artwork
    ZIP. Use sprite= with the export name to select one of several ZIP sprites.
    The loaded images and clips remain usable after the source file is closed.
    Invalid data and mismatched atlas digests raise AssetError.
    """

    _frames: Mapping[str, Image]
    _clips: Mapping[str, tuple[tuple[int, float], ...]]
    _shape: Box | Circle | None

    def __init__(
        self,
        image: str | Path,
        *,
        sprite: str | None = None,
        metadata: str | Path | None = None,
        anchor: Anchor | Point | None = None,
    ) -> None:
        path = Path(image)
        try:
            with _asset_path(path, "assets/sprites", ".png", sprite) as source:
                if source.suffix.lower() != ".png":
                    raise AssetError("An animation sheet requires a PNG atlas")
                if (path.is_dir() or path.suffix.lower() == ".zip") and metadata is not None:
                    raise AssetError("ZIP animation metadata is paired with its exported atlas")
                sidecar = (
                    _reference(source, source.stem + ".json", root=path if path.is_dir() else None)
                    if metadata is None
                    else Path(metadata)
                )
                data = _document(sidecar)
                if (
                    data.get("format")
                    not in ("plocks.animation-sheet", "spriteshed.animation-sheet")
                    or _int(data.get("version"), "version") != 1
                ):
                    raise AssetError(
                        "Use spriteshed.animation-sheet version 1 or legacy plocks.animation-sheet version 1"
                    )
                digest = _text(data.get("atlas_sha256"), "atlas SHA-256")
                atlas = _asset_image(source, digest=digest, format="PNG")
                frames = _frames(atlas, data, anchor)
                clips = _clips(data, len(frames))
                shape = _shape(data, next(iter(frames.values())).anchor)
            object.__setattr__(self, "_frames", MappingProxyType(frames))
            object.__setattr__(self, "_clips", MappingProxyType(clips))
            object.__setattr__(self, "_shape", shape)
        except (AssetError, TypeError, ValueError, OverflowError) as error:
            raise AssetError(f"Cannot import animation sheet {path}: {error}") from error

    @property
    def frames(self) -> tuple[Image, ...]:
        """Immutable images in authored frame order, including each frame's anchor."""
        return tuple(self._frames.values())

    @property
    def frame_names(self) -> tuple[str, ...]:
        """Authored names in frame order."""
        return tuple(self._frames)

    def frame(self, name: str | int = 0) -> Image:
        """Select an image by exact name or nonnegative zero-based index."""
        if isinstance(name, str):
            return self._frames[name]
        if isinstance(name, bool) or not isinstance(name, int):
            raise TypeError("Frame name must be a string or integer")
        if name < 0:
            raise IndexError(name)
        return self.frames[name]

    @property
    def shape(self) -> Box | Circle | None:
        """Authored fixed shape relative to the effective anchor, or None for automatic sizing.

        Pass it explicitly as Sprite(shape=...). Dimensions are unscaled image pixels.
        """
        return self._shape

    @property
    def animations(self) -> tuple[str, ...]:
        """Clip names in authored order."""
        return tuple(self._clips)

    def animation(self, name: str | None = None) -> Script[Sprite]:
        """Create a fresh Sprite script for a named clip, defaulting to the first.

        Unknown names raise KeyError. Repeated frames and per-step durations
        are preserved exactly; use Script.repeat() for looping.
        """
        steps = self._clips[next(iter(self._clips)) if name is None else name]
        frames = self.frames
        return Script(Sprite).images(
            tuple(frames[index] for index, _ in steps),
            durations=tuple(duration for _, duration in steps),
        )


def _frames(
    atlas: Image, data: dict[str, object], anchor: Anchor | Point | None
) -> dict[str, Image]:
    size = _array(data.get("frame_size"), "frame size")
    authored = _array(data.get("anchor"), "anchor")
    if len(size) != 2 or len(authored) != 2:
        raise AssetError("Frame size and anchor must each contain two numbers")
    width, height = _int(size[0], "frame width", 1), _int(size[1], "frame height", 1)
    authored_anchor = _float(authored[0], "anchor x"), _float(authored[1], "anchor y")
    point = _anchor(authored_anchor if anchor is None else anchor, width, height)
    grid = ImageGrid(atlas, frame_size=(width, height))
    cells: set[tuple[int, int]] = set()
    frames: dict[str, Image] = {}
    for raw in _array(data.get("frames"), "frames"):
        frame = _object(raw, "frame")
        name = _text(frame.get("name"), "frame name")
        rect = _array(frame.get("rect"), "frame rectangle")
        if len(rect) != 4:
            raise AssetError(f"Frame {name}: expected four rectangle values")
        x, y, w, h = (_int(value, "frame rectangle") for value in rect)
        if (w, h) != (width, height) or x % width or y % height:
            raise AssetError(f"Frame {name}: rectangle must match an atlas grid cell")
        column, row = x // width, y // height
        if row >= grid.rows or column >= grid.columns:
            raise AssetError(f"Frame {name}: rectangle is outside the atlas")
        if name in frames or (column, row) in cells:
            raise AssetError(f"Frame {name}: duplicate name or rectangle")
        cells.add((column, row))
        frames[name] = grid.frame(row=row, column=column, anchor=point)
    if not frames:
        raise AssetError("An animation sheet must contain at least one frame")
    return frames


def _clips(data: dict[str, object], frame_count: int) -> dict[str, tuple[tuple[int, float], ...]]:
    clips: dict[str, tuple[tuple[int, float], ...]] = {}
    for raw in _array(data.get("animations"), "animations"):
        clip = _object(raw, "animation")
        name = _text(clip.get("name"), "animation name")
        steps: list[tuple[int, float]] = []
        for raw_step in _array(clip.get("steps"), "animation steps"):
            step = _object(raw_step, "animation step")
            index = _int(step.get("frame"), "frame index")
            duration = _float(_int(step.get("duration_ms"), "duration_ms", 1) / 1000, "duration")
            if index >= frame_count:
                raise AssetError(f"Animation {name}: frame index {index} is outside the sheet")
            steps.append((index, duration))
        if not steps or name in clips:
            raise AssetError(f"Duplicate or empty animation {name!r}")
        _float(sum(duration for _, duration in steps), "total animation duration")
        clips[name] = tuple(steps)
    if not clips:
        raise AssetError("An animation sheet must contain at least one animation")
    return clips


def _shape(data: dict[str, object], anchor: Point) -> Box | Circle | None:
    if "hitbox" not in data:
        return None
    if data["format"] != "spriteshed.animation-sheet":
        raise AssetError("Hitbox requires spriteshed.animation-sheet")
    hitbox = _object(data["hitbox"], "hitbox")
    center = _array(hitbox.get("center"), "hitbox center")
    if len(center) != 2:
        raise AssetError("Hitbox center must contain two coordinates")
    x = _float(center[0], "hitbox center x") - anchor[0]
    y = anchor[1] - _float(center[1], "hitbox center y")
    if hitbox.get("kind") == "box" and hitbox.keys() == {"kind", "center", "width", "height"}:
        return Box(
            _float(hitbox["width"], "hitbox width"),
            _float(hitbox["height"], "hitbox height"),
            center=(x, y),
        )
    if hitbox.get("kind") == "circle" and hitbox.keys() == {"kind", "center", "radius"}:
        return Circle(_float(hitbox["radius"], "hitbox radius"), center=(x, y))
    raise AssetError("Use a box or circle hitbox with its exact geometry fields")
