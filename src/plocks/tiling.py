"""Editable finite tile worlds and repeating stage-coordinate backgrounds."""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal, TypedDict, Unpack, cast

if TYPE_CHECKING:
    from ._commands import Actor
    from .stage import Stage

from collections.abc import Iterable, Mapping, Sequence
from math import ceil, floor
from types import MappingProxyType

from .contacts import Contact, _contact_map, _named_group
from .geometry import Bounds, Point, _integer, _number, _point
from .imaging import Image, ImageSource, _image

type TileRows = Sequence[str] | Sequence[Sequence[str | None]]
type _TileCollision = Literal["solid", "one_way", "passable"]
type _TileFilters = Mapping[str, Iterable[str] | None]


class _TileUpdate(TypedDict, total=False):
    """Optional settings for a single tile-definition edit."""

    collision: _TileCollision
    body_group: str | None
    contact_with: Mapping[str, Contact] | None
    collides_with: Iterable[str] | None


def _tile_physics(
    palette: Mapping[str, Image],
    solid: Iterable[str],
    one_way: Iterable[str],
    body_groups: Mapping[str, str] | None,
    contact_with: Mapping[str, Mapping[str, Contact]] | None,
    collides_with: _TileFilters | None,
) -> tuple[
    frozenset[str],
    frozenset[str],
    Mapping[str, str],
    Mapping[str, Mapping[str, Contact]],
    Mapping[str, frozenset[str]],
]:
    """Validate and snapshot the physical configuration before changing terrain."""
    from ._combat import _groups

    solid_keys, one_way_keys = frozenset(solid), frozenset(one_way)
    if not solid_keys <= palette.keys():
        raise KeyError("Every solid tile key must exist in the palette")
    if not one_way_keys <= palette.keys():
        raise KeyError("Every one-way tile key must exist in the palette")
    if solid_keys & one_way_keys:
        raise ValueError("A tile key cannot be both solid and one-way")
    if body_groups is not None and not isinstance(body_groups, Mapping):
        raise TypeError("body_groups must map tile keys to group names")
    if contact_with is not None and not isinstance(contact_with, Mapping):
        raise TypeError("contact_with must map tile keys to contact rules")
    if collides_with is not None and not isinstance(collides_with, Mapping):
        raise TypeError("collides_with must map tile keys to accepted group names")
    groups = {} if body_groups is None else dict(body_groups)
    contacts = {} if contact_with is None else dict(contact_with)
    filters = {} if collides_with is None else dict(collides_with)
    if not (groups.keys() | contacts.keys()) <= (solid_keys | one_way_keys):
        raise KeyError("Body groups and contact rules require solid or one-way tile keys")
    if not filters.keys() <= (solid_keys | one_way_keys):
        raise KeyError("Collision filters require solid or one-way tile keys")
    if any(not isinstance(rules, Mapping) for rules in contacts.values()):
        raise TypeError("Tile contact rules must map group names to Contact definitions")
    return (
        solid_keys,
        one_way_keys,
        MappingProxyType({key: _named_group(group) for key, group in groups.items()}),
        MappingProxyType({key: _contact_map(rules) for key, rules in contacts.items()}),
        MappingProxyType(
            {
                key: accepted
                for key, value in filters.items()
                if (accepted := _groups(value)) is not None
            }
        ),
    )


class TileMap:
    """A rectangular character grid or explicit key matrix, placed by world top-left x/y.

    Cells select a shared image palette. Tile dimensions and palette stay fixed;
    edit cells with set_cell or restore the original layout with reset_tiles.
    Use update_tile to change physical properties of all cells with a key.
    Solid cells participate in overlap queries and the stage's lazy physics world.
    one_way keys support landing from above, allowing jumps through from below.
    Solid and one-way keys must be disjoint. Nonphysical movement is never resolved
    automatically. Empty cells return None.

    Args:
        rows: Equal-length rows of tile keys; empty cells use the empty key.
        palette: Pictures for each tile key.
        tile_size: Width and height of each tile in pixels.
        solid: Keys for tiles that block physical actors.
        one_way: Keys for platforms that physical actors can jump through from below.
        body_groups: Group names by solid or one-way tile key; defaults to 'terrain'.
        contact_with: Contact rules by tile key and other body group ('*' matches all).
        collides_with: Accepted body groups by tile key; missing keys or None accept all.
        empty: The empty-cell character for text rows; default is ".".
        x: World x coordinate of the map's top-left corner.
        y: World y coordinate of the map's top-left corner.
        visible: Whether to draw the map.
        layer: Drawing order; larger numbers appear in front.
        opacity: How visible the map is, from 0 to 1.
        parallax: How quickly the map moves with the camera on each axis.
        parallax_origin: The camera position where the map is at its original position.
    """

    __slots__ = (
        "_body_groups",
        "_cells",
        "_collides_with",
        "_contact_with",
        "_initial_cells",
        "_layer",
        "_one_way",
        "_opacity",
        "_palette",
        "_parallax",
        "_parallax_origin",
        "_solid",
        "_stage",
        "_tile_size",
        "_visible",
        "_x",
        "_y",
    )

    def __init__(
        self,
        rows: TileRows,
        palette: Mapping[str, ImageSource],
        *,
        tile_size: tuple[int, int],
        solid: Iterable[str] = (),
        one_way: Iterable[str] = (),
        body_groups: Mapping[str, str] | None = None,
        contact_with: Mapping[str, Mapping[str, Contact]] | None = None,
        collides_with: _TileFilters | None = None,
        empty: str = ".",
        x: float = 0,
        y: float = 0,
        visible: bool = True,
        layer: int = 0,
        opacity: float = 1.0,
        parallax: Point = (1.0, 1.0),
        parallax_origin: Point = (0.0, 0.0),
    ) -> None:
        if not isinstance(empty, str) or len(empty) != 1:
            raise ValueError("empty must be one character")
        if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
            raise ValueError("TileMap requires nonempty rows of equal length")
        character_rows = all(isinstance(row, str) for row in rows)
        if not character_rows and (any(isinstance(row, str) for row in rows) or empty != "."):
            raise ValueError(
                "Use either character rows or explicit matrix rows with None for empty"
            )
        if any(
            not isinstance(key, str)
            or not key
            or (character_rows and (len(key) != 1 or key == empty))
            for key in palette
        ):
            raise ValueError(
                "Palette keys must be nonempty strings; character grids require single characters"
            )
        self._palette: Mapping[str, Image] = MappingProxyType(
            {key: _image(value) for key, value in palette.items()}
        )
        (
            self._solid,
            self._one_way,
            self._body_groups,
            self._contact_with,
            self._collides_with,
        ) = _tile_physics(self._palette, solid, one_way, body_groups, contact_with, collides_with)
        cells = (
            [[None if key == empty else key for key in row] for row in cast(Sequence[str], rows)]
            if character_rows
            else [list(row) for row in rows]
        )
        for row in cells:
            if any(
                key is not None and (not isinstance(key, str) or key not in self._palette)
                for key in row
            ):
                raise KeyError("The map contains a key absent from the palette")
        self.opacity = opacity
        self.parallax = parallax
        self.parallax_origin = parallax_origin
        self._stage: Stage | None = None
        self._cells = cells
        self._tile_size = (
            _integer(tile_size[0], "tile width", minimum=1),
            _integer(tile_size[1], "tile height", minimum=1),
        )
        self._x = _number(x, "x")
        self._y = _number(y, "y")
        self._visible = visible
        self._layer = _integer(layer, "layer")
        self._initial_cells: tuple[tuple[str | None, ...], ...] = tuple(tuple(row) for row in cells)

    @property
    def opacity(self) -> float:
        """Drawing alpha in [0, 1]; transparent cells still collide when solid."""
        return self._opacity

    @opacity.setter
    def opacity(self, value: float) -> None:
        value = _number(value, "opacity", minimum=0)
        if value > 1:
            raise ValueError("opacity must be at most 1")
        self._opacity = value

    @property
    def parallax(self) -> Point:
        """Nonnegative camera factors; solid maps and one-way maps require (1, 1)."""
        return self._parallax

    @parallax.setter
    def parallax(self, value: Point) -> None:
        x, y = _point(value, "parallax")
        if x < 0 or y < 0 or ((self.solid or self.one_way) and (x, y) != (1, 1)):
            raise ValueError(
                "Parallax must be nonnegative; solid maps and one-way maps require (1, 1)"
            )
        self._parallax = (x, y)

    @property
    def parallax_origin(self) -> Point:
        """World-coordinate origin used to derive the effective drawing camera."""
        return self._parallax_origin

    @parallax_origin.setter
    def parallax_origin(self, value: Point) -> None:
        self._parallax_origin = _point(value, "parallax_origin")

    @property
    def rows(self) -> int:
        """Fixed number of rows, increasing downward."""
        return len(self._cells)

    @property
    def columns(self) -> int:
        """Fixed number of columns, increasing rightward."""
        return len(self._cells[0])

    @property
    def tile_size(self) -> tuple[int, int]:
        """Fixed logical cell width and height; images are fitted to these dimensions."""
        return self._tile_size

    @property
    def palette(self) -> Mapping[str, Image]:
        """Read-only shared images addressed by nonempty string keys."""
        return self._palette

    @property
    def solid(self) -> frozenset[str]:
        """Read-only tile keys that block physical actors from every side."""
        return self._solid

    @property
    def one_way(self) -> frozenset[str]:
        """Read-only keys for platforms that support falling actors from above only.

        Geometric overlap queries include
        these cells from either side; body contacts include accepted landings only.
        Keys must exist in the palette and cannot also appear in solid.
        """
        return self._one_way

    @property
    def body_groups(self) -> Mapping[str, str]:
        """Immutable group overrides for physical tile keys; other keys use 'terrain'."""
        return self._body_groups

    @property
    def contact_with(self) -> Mapping[str, Mapping[str, Contact]]:
        """Immutable contact rules for each configured physical tile key."""
        return self._contact_with

    @property
    def collides_with(self) -> Mapping[str, frozenset[str]]:
        """Accepted body groups by physical tile key; absent keys accept all."""
        return self._collides_with

    @property
    def cells(self) -> tuple[tuple[str | None, ...], ...]:
        """A snapshot for inspection; edit the authoritative grid through set_cell."""
        return tuple(tuple(row) for row in self._cells)

    @property
    def x(self) -> float:
        """World x of the map's left edge."""
        return self._x

    @x.setter
    def x(self, value: float) -> None:
        value = _number(value, "x")
        if self._stage is not None and self._stage._physics is not None:
            from ._physics import _terrain

            _terrain(self._stage._physics, self, position=(value, self.y))
        self._x = value

    @property
    def y(self) -> float:
        """World y of the map's top edge; rows extend downward from it."""
        return self._y

    @y.setter
    def y(self, value: float) -> None:
        value = _number(value, "y")
        if self._stage is not None and self._stage._physics is not None:
            from ._physics import _terrain

            _terrain(self._stage._physics, self, position=(self.x, value))
        self._y = value

    @property
    def position(self) -> Point:
        """The map's top-left world position, equivalent to (x, y)."""
        return self.x, self.y

    @position.setter
    def position(self, value: Point) -> None:
        point = _point(value)
        if self._stage is not None and self._stage._physics is not None:
            from ._physics import _terrain

            _terrain(self._stage._physics, self, position=point)
        self._x, self._y = point

    @property
    def visible(self) -> bool:
        """Whether cells are drawn; solid queries remain active when hidden."""
        return self._visible

    @visible.setter
    def visible(self, value: bool) -> None:
        self._visible = value

    @property
    def layer(self) -> int:
        """Draw order relative to other stage objects, with insertion-order ties."""
        return self._layer

    @layer.setter
    def layer(self, value: int) -> None:
        self._layer = _integer(value, "layer")

    @property
    def bounds(self) -> Bounds:
        """Bounds of the complete grid, including empty cells."""
        width, height = self.tile_size
        return Bounds(self.x, self.y - self.rows * height, self.x + self.columns * width, self.y)

    def _check_cell(self, row: int, column: int) -> None:
        _integer(row, "row")
        _integer(column, "column")
        if not 0 <= row < self.rows or not 0 <= column < self.columns:
            raise IndexError(f"Cell ({row}, {column}) is outside {self.rows}x{self.columns}")

    def cell_center(self, *, row: int, column: int) -> Point:
        """Return a cell's world center. Rows/columns are zero-based from top-left."""
        self._check_cell(row, column)
        w, h = self.tile_size
        return _point((self.x + (column + 0.5) * w, self.y - (row + 0.5) * h))

    def find_path(
        self, *, start: Point, goal: Point, actor: Actor | None = None, max_nodes: int = 10_000
    ) -> tuple[Point, ...] | None:
        """Find a four-direction route around solid/one-way tiles in world coordinates.

        Supply actor to check its current visual footprint; otherwise plan for a
        point. Returns immutable waypoints or None when unreachable. Outside or
        invalid endpoints raise ValueError; budget exhaustion raises NavigationError.
        Map edits/moving actors do not update a returned route. No stage is needed.
        """
        from ._navigation import _find

        return _find(self, start, goal, actor, max_nodes)

    def join(self, other: TileMap, *, direction: Literal["right", "down"]) -> TileMap:
        """Make a new map by joining another section to the right or below.

        Right requires equal row counts; down requires equal column counts.
        Tile sizes must match. Shared palette keys must have identical RGBA
        pixels and matching solid/one-way behavior. Disjoint keys are combined.
        The new map takes its position, visibility, layer, opacity and parallax
        from this map; other.position and drawing settings do not affect it.
        Both originals stay unchanged and the result is not added to a stage.
        Invalid directions, sizes or conflicting keys raise ValueError.
        Example: level = start.join(middle, direction="right").
        """
        if not isinstance(other, TileMap):
            raise TypeError("Join another TileMap")
        if direction not in ("right", "down"):
            raise ValueError("direction must be 'right' or 'down'")
        if self.tile_size != other.tile_size:
            raise ValueError("Joined maps must use the same tile size")
        if direction == "right" and self.rows != other.rows:
            raise ValueError("Maps joined to the right must have the same number of rows")
        if direction == "down" and self.columns != other.columns:
            raise ValueError("Maps joined down must have the same number of columns")
        palette = dict(self.palette)
        for key, image in other.palette.items():
            if key in palette:
                original = palette[key]
                if (original.width, original.height) != (image.width, image.height) or (
                    original is not image
                    and original.to_pillow().tobytes() != image.to_pillow().tobytes()
                ):
                    raise ValueError(f"Conflicting images for tile key {key!r}")
                if (key in self.solid) != (key in other.solid) or (
                    (key in self.one_way) != (key in other.one_way)
                ):
                    raise ValueError(f"Conflicting collision settings for tile key {key!r}")
                if self.body_groups.get(key, "terrain") != other.body_groups.get(
                    key, "terrain"
                ) or self.contact_with.get(key, {}) != other.contact_with.get(key, {}):
                    raise ValueError(f"Conflicting contact settings for tile key {key!r}")
                if self.collides_with.get(key) != other.collides_with.get(key):
                    raise ValueError(f"Conflicting collision filters for tile key {key!r}")
            else:
                palette[key] = image
        rows = (
            [first + second for first, second in zip(self._cells, other._cells)]
            if direction == "right"
            else [*self._cells, *other._cells]
        )
        return TileMap(
            rows,
            palette,
            tile_size=self.tile_size,
            solid=self.solid | other.solid,
            one_way=self.one_way | other.one_way,
            body_groups={**self.body_groups, **other.body_groups},
            contact_with={**self.contact_with, **other.contact_with},
            collides_with={**self.collides_with, **other.collides_with},
            x=self.x,
            y=self.y,
            visible=self.visible,
            layer=self.layer,
            opacity=self.opacity,
            parallax=self.parallax,
            parallax_origin=self.parallax_origin,
        )

    def extend(
        self,
        rows: TileRows,
        *,
        direction: Literal["right", "down"] = "down",
        empty: str = ".",
    ) -> TileMap:
        """Return a new map by adding rows below or to the right.

        Down requires equal column counts; right requires equal row counts.
        Use strings with '.' for empty cells, or explicit tile-key rows with
        None. The optional empty character changes the marker for string rows.
        Unknown keys raise KeyError; empty, uneven or mismatched rows and
        invalid directions raise ValueError. Position, drawing settings, palette
        and collision rules are preserved. The original remains unchanged.
        Example: taller = level.extend(["...", "###"]).
        """
        if rows and all(isinstance(row, str) for row in rows):
            if not isinstance(empty, str) or len(empty) != 1:
                raise ValueError("empty must be one character")
            rows = [
                [None if key == empty else key for key in row] for row in cast(Sequence[str], rows)
            ]
            empty = "."
        section = TileMap(
            rows,
            self.palette,
            tile_size=self.tile_size,
            solid=self.solid,
            one_way=self.one_way,
            body_groups=self.body_groups,
            contact_with=self.contact_with,
            collides_with=self.collides_with,
            empty=empty,
        )
        return self.join(section, direction=direction)

    def get_tile(self, *, row: int, column: int) -> str | None:
        """Read a palette key or None. Negative/outside indices raise IndexError."""
        self._check_cell(row, column)
        return self._cells[row][column]

    def set_cell(self, *, row: int, column: int, tile: str | None) -> None:
        """Replace one cell. None clears it; unknown palette keys raise KeyError."""
        self._check_cell(row, column)
        if tile is not None and tile not in self.palette:
            raise KeyError(f"Unknown tile key: {tile}")
        if self._stage is not None and self._stage._physics is not None:
            from ._physics import _terrain

            cells = [line.copy() for line in self._cells]
            cells[row][column] = tile
            _terrain(self._stage._physics, self, cells=cells)
        self._cells[row][column] = tile

    def update_tile(self, tile: str, **changes: Unpack[_TileUpdate]) -> None:
        """Change physical properties of a palette key wherever it is used.

        collision is "solid", "one_way" or "passable". Pass body_group,
        contact_with (group to Contact rules), or collides_with (group names)
        to change individual settings. Omitted settings stay unchanged. None
        restores the default 'terrain' group, clears contact rules or allows all groups.
        Supplied contact rules and accepted groups replace the previous values.
        Passable tiles clear all physical settings. Existing cells and images
        are preserved. Collision mode changes rebuild terrain before committing;
        material and group changes wake existing bodies.
        """
        self._update_tiles((tile,), changes)

    def _update_tiles(self, tiles: tuple[str, ...], changes: _TileUpdate) -> None:
        unknown = changes.keys() - {"collision", "body_group", "contact_with", "collides_with"}
        if unknown:
            raise TypeError(f"Unknown tile settings: {', '.join(sorted(unknown))}")
        for tile in tiles:
            if tile not in self.palette:
                raise KeyError(f"Unknown tile key: {tile}")
        if "collision" in changes and changes["collision"] not in ("solid", "one_way", "passable"):
            raise ValueError("collision must be 'solid', 'one_way' or 'passable'")

        solid, one_way = set(self.solid), set(self.one_way)
        if "collision" in changes:
            solid.difference_update(tiles)
            one_way.difference_update(tiles)
            if changes["collision"] == "solid":
                solid.update(tiles)
            elif changes["collision"] == "one_way":
                one_way.update(tiles)
        groups = dict(self.body_groups)
        contacts = dict(self.contact_with)
        filters: dict[str, Iterable[str] | None] = dict(self.collides_with)
        from ._combat import _groups

        # One iterable may be shared by several imported flipped variants.
        accepted = _groups(changes.get("collides_with"))
        for tile in tiles:
            if tile not in solid and tile not in one_way:
                if (
                    changes.get("body_group") is not None
                    or changes.get("contact_with") is not None
                    or changes.get("collides_with") is not None
                ):
                    raise ValueError("Physical settings require a solid or one-way tile")
                groups.pop(tile, None)
                contacts.pop(tile, None)
                filters.pop(tile, None)
                continue
            if "body_group" in changes:
                if changes["body_group"] is None:
                    groups.pop(tile, None)
                else:
                    groups[tile] = changes["body_group"]
            if "contact_with" in changes:
                if changes["contact_with"] is None:
                    contacts.pop(tile, None)
                else:
                    contacts[tile] = changes["contact_with"]
            if "collides_with" in changes:
                if accepted is None:
                    filters.pop(tile, None)
                else:
                    filters[tile] = accepted

        prospective = _tile_physics(self.palette, solid, one_way, groups, contacts, filters)
        new_solid, new_one_way, _, _, _ = prospective
        if (new_solid or new_one_way) and self.parallax != (1, 1):
            raise ValueError("Solid maps and one-way maps require parallax (1, 1)")
        if prospective == (
            self.solid,
            self.one_way,
            self.body_groups,
            self.contact_with,
            self.collides_with,
        ):
            return
        world = self._stage._physics if self._stage is not None else None
        if world is not None and (new_solid != self.solid or new_one_way != self.one_way):
            from ._physics import _terrain

            _terrain(world, self, solid=new_solid, one_way=new_one_way)
        (
            self._solid,
            self._one_way,
            self._body_groups,
            self._contact_with,
            self._collides_with,
        ) = prospective
        if world is not None:
            from ._combat import _wake

            _wake(world)

    def reset_tiles(self) -> None:
        """Restore the original cell layout, whether attached or detached.

        Attached physics maps rebuild their collision terrain. If that rebuild
        is rejected, the current cells and terrain remain in use.
        """
        cells = [list(row) for row in self._initial_cells]
        if cells == self._cells:
            return
        if self._stage is not None and self._stage._physics is not None:
            from ._physics import _terrain

            _terrain(self._stage._physics, self, cells=cells)
        self._cells = cells

    def cell_at(self, *, x: float, y: float) -> tuple[int, int] | None:
        """Find (row, column) under a world point; right/bottom outer edges are outside."""
        x, y = _point((x, y))
        width, height = self.tile_size
        row, column = floor((self.y - y) / height), floor((x - self.x) / width)
        return (row, column) if 0 <= row < self.rows and 0 <= column < self.columns else None

    def tiles_touching(
        self, bounds: Bounds, *, solid_only: bool = True
    ) -> tuple[tuple[int, int], ...]:
        """Return overlapping cells; solid_only includes solid and one-way keys.

        This is geometric overlap, not directional physical contact. Row-major
        order is stable; edge-only contact is not an overlap.
        """
        if not self.bounds.intersects(bounds):
            return ()
        width, height = self.tile_size
        left = max(0, floor((bounds.left - self.x) / width))
        right = min(self.columns, ceil((bounds.right - self.x) / width))
        top = max(0, floor((self.y - bounds.top) / height))
        bottom = min(self.rows, ceil((self.y - bounds.bottom) / height))
        return tuple(
            (row, column)
            for row in range(top, bottom)
            for column in range(left, right)
            if (key := self._cells[row][column]) is not None
            and (not solid_only or key in self.solid or key in self.one_way)
        )


class TiledBackground:
    """Repeat an image endlessly, with optional camera-relative scrolling.

    area=None fills the viewport; an explicit area stays in stage coordinates.
    parallax=(0, 0) stays fixed on screen (default); (1, 1) scrolls with the
    world. Smaller positive factors suggest distant scenery. Offset adds a
    logical-pixel shift, with positive y upward. Factors must be finite and
    nonnegative; invalid values raise ValueError before changing the pattern.

    Example: TiledBackground("mountains.png", parallax=(0.2, 0)).
    """

    __slots__ = ("_area", "_image", "_layer", "_offset", "_opacity", "_parallax", "_visible")

    def __init__(
        self,
        source: ImageSource,
        *,
        area: Bounds | None = None,
        offset: Point = (0, 0),
        parallax: Point = (0, 0),
        opacity: float = 1.0,
        visible: bool = True,
        layer: int = -100,
    ) -> None:
        """Repeat a picture to make scenery that never runs out.

        Args:
            source: The picture or filename to repeat.
            area: The screen area to fill; leave out to fill the window.
            offset: Extra pattern movement in (x, y) pixels; y goes up.
            parallax: How much to follow the camera on each axis. 0 stays
                still on screen; 1 moves with the world. Default: (0, 0).
            opacity: Visibility from 0 (transparent) to 1 (opaque); default 1.
            visible: Whether to draw the background; default is True.
            layer: Drawing order; smaller numbers are behind. Default: -100.
        """
        self._image = _image(source)
        self._area = area
        self._offset = _point(offset, "offset")
        self.parallax = parallax
        self.opacity = opacity
        self._visible = visible
        self._layer = _integer(layer, "layer")

    @property
    def image(self) -> Image:
        """The immutable repeated image."""
        return self._image

    @image.setter
    def image(self, value: ImageSource) -> None:
        self._image = _image(value)

    @property
    def area(self) -> Bounds | None:
        """Stage-coordinate fill area; None follows viewport bounds."""
        return self._area

    @area.setter
    def area(self, value: Bounds | None) -> None:
        self._area = value

    @property
    def offset(self) -> Point:
        """Pattern shift; positive x moves right, positive y moves up."""
        return self._offset

    @offset.setter
    def offset(self, value: Point) -> None:
        self._offset = _point(value, "offset")

    @property
    def parallax(self) -> Point:
        """Nonnegative camera factors: 0 stays on screen; 1 scrolls with the world.

        Each axis is independent. Offset remains an additional pattern shift.
        Assignment validates both finite factors before changing this setting.
        """
        return self._parallax

    @parallax.setter
    def parallax(self, value: Point) -> None:
        x, y = _point(value, "parallax")
        if x < 0 or y < 0:
            raise ValueError("Parallax must be nonnegative")
        self._parallax = (x, y)

    @property
    def opacity(self) -> float:
        """Layer opacity from 0 to 1, multiplied by the image's own alpha."""
        return self._opacity

    @opacity.setter
    def opacity(self, value: float) -> None:
        value = _number(value, "opacity", minimum=0)
        if value > 1:
            raise ValueError("opacity must be at most 1")
        self._opacity = value

    @property
    def visible(self) -> bool:
        """Whether this repeating layer is drawn."""
        return self._visible

    @visible.setter
    def visible(self, value: bool) -> None:
        self._visible = value

    @property
    def layer(self) -> int:
        """Drawing layer; defaults to -100, behind ordinary objects."""
        return self._layer

    @layer.setter
    def layer(self, value: int) -> None:
        self._layer = _integer(value, "layer")
