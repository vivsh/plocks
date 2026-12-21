"""Operation-local validation and extraction of supported Tiled JSON exports."""

from __future__ import annotations

import base64
import binascii
import struct
import zlib
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Literal, cast

from PIL import Image as PillowImage

from ._asset_files import AssetPath, _asset_image, _reference
from ._asset_json import _array, _bool, _document, _float, _int, _object, _text
from .errors import AssetError
from .geometry import Bounds, Color, Point
from .imaging import Image, ImageGrid
from .tiling import TileMap

_GID_MASK = 0x0FFFFFFF


def _boolean_property(properties: object, name: str) -> bool | None:
    result = None
    found = False
    for raw in _array(properties, "properties"):
        item = _object(raw, "property")
        if item.get("name") == name:
            if found or item.get("type") != "bool":
                raise AssetError(f"{name} must be a unique Boolean property")
            found, result = True, _bool(item.get("value"), name)
    return result


type _CollisionMode = Literal["solid", "one_way", "passable"]


def _collision_mode(properties: object) -> _CollisionMode | None:
    solid = _boolean_property(properties, "solid")
    one_way = _boolean_property(properties, "one_way")
    if solid and one_way:
        raise AssetError("A tile or layer cannot be both solid and one-way")
    if solid is None and one_way is None:
        return None
    return "solid" if solid else "one_way" if one_way else "passable"


def _tilesets(
    path: AssetPath, definitions: list[object], size: tuple[int, int], *, root: Path | None = None
) -> tuple[dict[str, Image], dict[int, _CollisionMode], dict[int, str], dict[str, str]]:
    palette: dict[str, Image] = {}
    overrides: dict[int, _CollisionMode] = {}
    groups: dict[int, str] = {}
    names: dict[str, str] = {}
    for raw in definitions:
        item = _object(raw, "tileset")
        first = _int(item.get("firstgid"), "firstgid", 1)
        source = (
            path
            if "source" not in item
            else _reference(path, _text(item["source"], "tileset source"), root=root)
        )
        if source.suffix.lower() in {".tsx", ".tmx"}:
            raise AssetError(f"{source}: export the tileset as JSON (.tsj)")
        data = item if "source" not in item else _document(source)
        try:
            if (
                _int(data.get("tilewidth"), "tilewidth", 1),
                _int(data.get("tileheight"), "tileheight", 1),
            ) != size:
                raise AssetError("Tiles must match the map cell dimensions")
            offset = _object(data.get("tileoffset", {}), "tileoffset")
            if _float(offset.get("x", 0), "tile offset x") or _float(
                offset.get("y", 0), "tile offset y"
            ):
                raise AssetError("Tile offsets are not supported")
            image = _reference(
                source,
                _text(data.get("image"), "atlas image (image collections are unsupported)"),
                root=root,
            )
            margin, gap = (
                _int(data.get("margin", 0), "margin"),
                _int(data.get("spacing", 0), "spacing"),
            )
            sheet = ImageGrid(
                _asset_image(image), frame_size=size, margin=(margin, margin), spacing=(gap, gap)
            )
            count = _int(data.get("tilecount"), "tilecount", 1)
            if (
                _int(data.get("columns"), "columns", 1) != sheet.columns
                or count > sheet.rows * sheet.columns
            ):
                raise AssetError("Tileset counts do not match its atlas grid")
            if first + count - 1 > _GID_MASK:
                raise AssetError("Tile IDs overlap reserved transform flags")
            for index in range(count):
                key = str(first + index)
                if key in palette:
                    raise AssetError("Overlapping tileset GID ranges")
                palette[key] = sheet.frame(row=index // sheet.columns, column=index % sheet.columns)
            defined: set[int] = set()
            for raw_tile in _array(data.get("tiles", []), "tile definitions"):
                tile = _object(raw_tile, "tile")
                index = _int(tile.get("id"), "tile id")
                if index in defined or index >= count:
                    raise AssetError("Duplicate tile definition or tile outside its atlas")
                defined.add(index)
                if any(key in tile for key in ("animation", "image", "objectgroup")):
                    raise AssetError(
                        "Animated tiles, per-tile images and tile collision shapes are unsupported; use Boolean solid"
                    )
                properties = tile.get("properties", [])
                value = _collision_mode(properties)
                if value is not None:
                    overrides[first + index] = value
                from .contacts import _named_group

                gid = first + index
                seen: set[str] = set()
                for raw_property in _array(properties, "tile properties"):
                    prop = _object(raw_property, "property")
                    field = prop.get("name")
                    if not isinstance(field, str) or field not in ("body_group", "name"):
                        continue
                    if field in seen or prop.get("type") != "string":
                        raise AssetError(f"{field} must be a unique string property")
                    seen.add(field)
                    text_value = _text(prop.get("value"), field)
                    if field == "body_group":
                        groups[gid] = _named_group(text_value)
                    else:
                        names[str(gid)] = text_value
        except (AssetError, ValueError, TypeError) as error:
            raise AssetError(f"Tileset {source}: {error}") from error
    return palette, overrides, groups, names


def _visual(item: dict[str, object]) -> None:
    if item.get("mode", "normal") != "normal" or _text(
        item.get("tintcolor", "#ffffffff"), "tintcolor"
    ).lower() not in {
        "#ffffffff",
        "#ffffff",
    }:
        raise AssetError("Tint and nonnormal blend modes are unsupported")


def _flatten(
    layers: list[object],
    prefix: str = "",
    offset: Point = (0, 0),
    visible: bool = True,
    opacity: float = 1,
    parallax: Point = (1, 1),
    depth: int = 0,
) -> Iterator[tuple[str, dict[str, object]]]:
    if depth >= 32:
        raise AssetError("Tiled groups may nest at most 32 levels")
    names: set[str] = set()
    for raw in layers:
        item = _object(raw, "layer").copy()
        name = _text(item.get("name"), "layer name")
        if "/" in name or name in names:
            raise AssetError(f"Duplicate layer name or '/' in name: {name!r}")
        names.add(name)
        key = prefix + name
        _visual(item)
        own_opacity = _float(item.get("opacity", 1), "opacity", 0)
        if own_opacity > 1:
            raise AssetError("Opacity must be in [0, 1]")
        x, y = (
            offset[0] + _float(item.get("offsetx", 0), "offsetx"),
            offset[1] + _float(item.get("offsety", 0), "offsety"),
        )
        px, py = (
            parallax[0] * _float(item.get("parallaxx", 1), "parallaxx", 0),
            parallax[1] * _float(item.get("parallaxy", 1), "parallaxy", 0),
        )
        alpha = opacity * own_opacity
        shown = visible and _bool(item.get("visible", True), "visible")
        if item.get("type") == "group":
            yield from _flatten(
                _array(item.get("layers"), "group layers"),
                key + "/",
                (x, y),
                shown,
                alpha,
                (px, py),
                depth + 1,
            )
        else:
            item.update(
                offsetx=x, offsety=y, visible=shown, opacity=alpha, parallaxx=px, parallaxy=py
            )
            yield key, item


def _gids(item: dict[str, object], count: int) -> tuple[int, ...]:
    data = item.get("data")
    if isinstance(data, list):
        if item.get("compression", "") or item.get("encoding", "csv") != "csv":
            raise AssetError("Array tile data must be uncompressed integer data")
        numbers = tuple(_int(n, "GID") for n in cast(list[object], data))
    elif isinstance(data, str):
        if item.get("encoding") != "base64":
            raise AssetError("Encoded tile data requires base64")
        try:
            raw = base64.b64decode(data, validate=True)
            compression = item.get("compression", "")
            if compression in {"zlib", "gzip"}:
                decoder = zlib.decompressobj(
                    zlib.MAX_WBITS if compression == "zlib" else zlib.MAX_WBITS | 16
                )
                raw = decoder.decompress(raw, count * 4 + 1)
                if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
                    raise AssetError(
                        "Compressed tile data exceeds or does not match its declared size"
                    )
            elif compression:
                raise AssetError("Use uncompressed, zlib or gzip data, not zstd")
            if len(raw) != count * 4:
                raise AssetError("Tile data byte count does not match layer dimensions")
            numbers = tuple(value[0] for value in struct.iter_unpack("<I", raw))
        except (ValueError, binascii.Error, zlib.error) as error:
            raise AssetError(f"Invalid encoded tile data: {error}") from error
    else:
        raise AssetError("Tile data must be an integer array or base64 string")
    if len(numbers) != count or any(n > 0xFFFFFFFF for n in numbers):
        raise AssetError("Tile count or unsigned GID range is invalid")
    return tuple(n & ~0x10000000 for n in numbers)


def _variant(
    gid: int, base: Mapping[str, Image], variants: dict[str, Image], size: tuple[int, int]
) -> Image:
    key = str(gid)
    if key in base:
        return base[key]
    if key in variants:
        return variants[key]
    original = str(gid & _GID_MASK)
    if original not in base:
        raise AssetError(f"Unknown GID {gid} (base {original})")
    image = base[original].to_pillow()
    if gid & 0x20000000:
        if size[0] != size[1]:
            raise AssetError("Diagonal GID transforms currently require square tiles")
        image = image.transpose(PillowImage.Transpose.TRANSPOSE)
    if gid & 0x80000000:
        image = image.transpose(PillowImage.Transpose.FLIP_LEFT_RIGHT)
    if gid & 0x40000000:
        image = image.transpose(PillowImage.Transpose.FLIP_TOP_BOTTOM)
    result = Image(image)
    variants[key] = result
    return result


def _tile_layer(
    item: dict[str, object],
    base: dict[str, Image],
    overrides: dict[int, _CollisionMode],
    groups: dict[int, str],
    variants: dict[str, Image],
    dimensions: tuple[int, int],
    size: tuple[int, int],
    position: Point,
    origin: Point,
    layer: int,
) -> TileMap:
    width, height = dimensions
    if (
        "chunks" in item
        or (_int(item.get("width"), "layer width", 1), _int(item.get("height"), "layer height", 1))
        != dimensions
    ):
        raise AssetError("Finite layer dimensions must match the map")
    if _float(item.get("x", 0), "layer x") or _float(item.get("y", 0), "layer y"):
        raise AssetError("Use pixel layer offsets rather than legacy tile offsets")
    gids = _gids(item, width * height)
    palette = base.copy()
    for gid in set(gids) - {0}:
        palette[str(gid)] = _variant(gid, base, variants, size)
    properties = item.get("properties", [])
    default = _collision_mode(properties) or "passable"
    decorative = _boolean_property(properties, "decorative")
    if decorative and default != "passable":
        raise AssetError("A decorative layer cannot have a solid or one-way default")
    solid: set[str] = set()
    one_way: set[str] = set()
    if not decorative:
        for key in palette:
            mode = overrides.get(int(key) & _GID_MASK, default)
            if mode == "solid":
                solid.add(key)
            elif mode == "one_way":
                one_way.add(key)
    rows = [
        [None if gid == 0 else str(gid) for gid in gids[start : start + width]]
        for start in range(0, len(gids), width)
    ]
    return TileMap(
        rows,
        palette,
        tile_size=size,
        solid=solid,
        one_way=one_way,
        body_groups={
            key: groups[int(key) & _GID_MASK]
            for key in solid | one_way
            if int(key) & _GID_MASK in groups
        },
        x=position[0],
        y=position[1],
        layer=layer,
        visible=_bool(item["visible"], "visible"),
        opacity=_float(item["opacity"], "opacity"),
        parallax=(_float(item["parallaxx"], "parallaxx"), _float(item["parallaxy"], "parallaxy")),
        parallax_origin=origin,
    )


def _markers(
    group: str,
    item: dict[str, object],
    position: Point,
    points: dict[str, Point],
    regions: dict[str, Bounds],
) -> None:
    for raw in _array(item.get("objects"), "objects"):
        obj = _object(raw, "object")
        name = _text(obj.get("name"), "object name")
        if "/" in name:
            raise AssetError("Object names cannot contain '/'")
        key = group + "/" + name
        if any(
            field in obj
            for field in ("gid", "template", "ellipse", "polygon", "polyline", "text", "capsule")
        ) or _float(obj.get("rotation", 0), "rotation"):
            raise AssetError(f"{key}: use a point or unrotated rectangle marker")
        x, y = position[0] + _float(obj.get("x"), "x"), position[1] - _float(obj.get("y"), "y")
        if _bool(obj.get("point", False), "point"):
            if key in points:
                raise AssetError(f"Duplicate point {key}")
            points[key] = (x, y)
        else:
            if key in regions:
                raise AssetError(f"Duplicate region {key}")
            width, height = (
                _float(obj.get("width"), "width", 0),
                _float(obj.get("height"), "height", 0),
            )
            regions[key] = Bounds(x, y - height, x + width, y)


def _color(value: object) -> Color:
    text = _text(value, "background color")
    if not text.startswith("#") or len(text) not in (7, 9):
        raise AssetError("Tiled colors must be #RRGGBB or #AARRGGBB")
    try:
        channels = tuple(int(text[i : i + 2], 16) for i in range(1, len(text), 2))
    except ValueError as error:
        raise AssetError("Invalid Tiled color") from error
    return (
        (channels[1], channels[2], channels[3], channels[0])
        if len(channels) == 4
        else (channels[0], channels[1], channels[2])
    )


def _load_map(
    source: AssetPath, x: float, y: float, layer: int | None, *, root: Path | None = None
) -> tuple[dict[str, TileMap], dict[str, Point], dict[str, Bounds], Color | None, dict[str, str]]:
    """Read and normalize one map, using the selected source for all references."""
    data = _document(source)
    if (
        data.get("orientation") != "orthogonal"
        or _bool(data.get("infinite", False), "infinite")
        or data.get("renderorder", "right-down") != "right-down"
    ):
        raise AssetError("Use a finite orthogonal right-down Tiled JSON map")
    width, height = (
        _int(data.get("width"), "width", 1),
        _int(data.get("height"), "height", 1),
    )
    size = (
        _int(data.get("tilewidth"), "tilewidth", 1),
        _int(data.get("tileheight"), "tileheight", 1),
    )
    palette, overrides, groups, names = _tilesets(
        source, _array(data.get("tilesets"), "tilesets"), size, root=root
    )
    layers: dict[str, TileMap] = {}
    points: dict[str, Point] = {}
    regions: dict[str, Bounds] = {}
    variants: dict[str, Image] = {}
    origin = (
        x + _float(data.get("parallaxoriginx", 0), "parallax origin x"),
        y - _float(data.get("parallaxoriginy", 0), "parallax origin y"),
    )
    flattened = tuple(_flatten(_array(data.get("layers"), "layers")))
    if layer is None:
        layer = -sum(item.get("type") == "tilelayer" for _, item in flattened)
    for name, item in flattened:
        try:
            position = (
                x + _float(item.get("offsetx", 0), "offset x"),
                y - _float(item.get("offsety", 0), "offset y"),
            )
            if item.get("type") == "tilelayer":
                if name in layers:
                    raise AssetError("Duplicate qualified layer name")
                layers[name] = _tile_layer(
                    item,
                    palette,
                    overrides,
                    groups,
                    variants,
                    (width, height),
                    size,
                    position,
                    origin,
                    layer + len(layers),
                )
            elif item.get("type") == "objectgroup":
                _markers(name, item, position, points, regions)
            else:
                raise AssetError(
                    "Only tile layers, groups and point/rectangle object layers are supported"
                )
        except (AssetError, ValueError, TypeError, KeyError) as error:
            raise AssetError(f"Layer {name}: {error}") from error
    if not layers:
        raise AssetError("At least one tile layer is required")
    for key in variants:
        original = str(int(key) & _GID_MASK)
        if original in names:
            names[key] = names[original]
    background = _color(data["backgroundcolor"]) if "backgroundcolor" in data else None
    return layers, points, regions, background, names
