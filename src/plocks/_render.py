"""Stateless rendering of stage-owned members; all scratch is frame-local."""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil, floor
from operator import attrgetter
from typing import TYPE_CHECKING

import pygame

from ._bubbles import _draw_bubble
from ._effects import _apply
from .canvas import Canvas
from .geometry import Bounds, Point, _Placement, _rotate
from .imaging import Image
from .motion import _mirrored, _visual_direction
from .puppets import Puppet
from .rigging import _pivots
from .sprites import Sprite
from .tiling import TiledBackground, TileMap
from .ui import Button, Label, Panel, ProgressBar

if TYPE_CHECKING:
    from pygame._sdl2.video import Renderer

    from .stage import Stage, _StageObject


@dataclass(frozen=True, slots=True)
class _AcceleratedDisplay:
    """Borrow the display module's SDL window and renderer for the open stage."""

    window: pygame.Window
    renderer: Renderer


def _open_accelerated(width: int, height: int) -> _AcceleratedDisplay | None:
    """Ask SDL for a renderer-backed window, retaining the ordinary display ownership guard."""
    from warnings import catch_warnings, filterwarnings

    try:
        from pygame._sdl2.sdl2 import error as SDLError
        from pygame._sdl2.video import Renderer
    except ImportError:
        return None
    try:
        with catch_warnings():
            # pygame-ce warns on a software SCALED renderer and on borrowing its window.
            filterwarnings("ignore", message="no fast renderer available")
            filterwarnings(
                "ignore", message="Please use Window.get_surface", category=DeprecationWarning
            )
            pygame.display.set_mode((width, height), pygame.SCALED, vsync=0)
            info = pygame.display._get_renderer_info()  # type: ignore[attr-defined]
            if info is None or not info[1] & 2:  # SDL_RENDERER_ACCELERATED
                return None
            # Borrow the one window shared with pygame.display.flip and event polling.
            window = pygame.Window.from_display_module()  # pyright: ignore[reportDeprecated]
            window.size = (width, height)
            return _AcceleratedDisplay(window, Renderer.from_window(window))
    except (pygame.error, SDLError, AttributeError):
        return None


def _gpu_frame(stage: Stage, display: _AcceleratedDisplay, members: list[_StageObject]) -> bool:
    """Draw a complete simple-sprite frame, or let software redraw the whole scene."""
    from pygame._sdl2.video import Texture

    if stage._draws or stage._alert is not None or pygame.Color(stage.background).a != 255:
        return False
    renderer = display.renderer
    renderer.draw_color = pygame.Color(stage.background)
    renderer.clear()
    textures: dict[pygame.Surface, Texture] = {}
    last_pixels = texture = None
    width, height = stage.width, stage.height
    origin_x, origin_y = width / 2, height / 2
    cx, cy = stage.camera
    for actor in members:
        if not actor.visible:
            continue
        if type(actor) is not Sprite or actor._bubble or actor._effects or actor._scale != 1:
            return False
        transform = actor._transform
        if not isinstance(transform, _Placement) or transform.direction != 90:
            return False
        image = actor.image
        pixels = image._pixels
        w, h = pixels.get_size()
        ax, ay = image.anchor
        x, y = transform.position
        left = floor((origin_x + x - cx + (w / 2 - ax)) - w / 2 + 0.5)
        top = floor((origin_y - y + cy - (ay - h / 2)) - h / 2 + 0.5)
        if -w < left < width and -h < top < height:
            if pixels is not last_pixels or texture is None:
                texture = textures.get(pixels)
                if texture is None:
                    texture = Texture.from_surface(renderer, pixels)
                    textures[pixels] = texture
                last_pixels = pixels
            texture.draw(dstrect=(left, top, w, h))
    return True


def _image(
    stage: Stage,
    target: pygame.Surface,
    asset: Image,
    position: Point,
    direction: float,
    scale: float,
    mirrored: bool,
    pixels: pygame.Surface | None = None,
) -> None:
    """Place transformed pixel art by its source anchor; scratch surfaces stay local."""
    _blit(
        target,
        asset._pixels if pixels is None else pixels,
        asset.anchor,
        stage.to_screen(position),
        direction,
        scale,
        mirrored,
    )


def _blit(
    target: pygame.Surface,
    source: pygame.Surface,
    anchor: Point,
    position: Point,
    direction: float,
    scale: float,
    mirrored: bool,
) -> None:
    """Paint source pixels around their anchor at a supplied screen-coordinate point."""
    width, height = source.get_size()
    if mirrored:
        source = pygame.transform.flip(source, True, False)
    if scale != 1:
        source = pygame.transform.scale(
            source, (max(1, round(width * scale)), max(1, round(height * scale)))
        )
    image = source if direction == 90 else pygame.transform.rotate(source, 90 - direction)
    ax, ay = anchor
    local_x = width / 2 - ax
    dx, dy = _rotate((-local_x if mirrored else local_x, ay - height / 2), direction, scale)
    center = position[0] + dx, position[1] - dy
    target.blit(
        image, (floor(center[0] - image.width / 2 + 0.5), floor(center[1] - image.height / 2 + 0.5))
    )


def _sprite(stage: Stage, target: pygame.Surface, sprite: Sprite) -> None:
    asset = sprite.image
    x, y = stage.to_screen(sprite.position)
    scale = sprite.scale
    direction = sprite.direction
    style = sprite.rotation_style
    width, height = target.get_size()
    if x < 0 or x >= width or y < 0 or y >= height:
        # Any rotation or reflection stays within this distance of the anchor.
        # Allow for rounding the scaled surface, rotated dimensions and blit position.
        ax, ay = asset.anchor
        reach = (
            scale * (max(abs(ax), abs(asset.width - ax)) + max(abs(ay), abs(asset.height - ay))) + 3
        )
        if x + reach < 0 or x - reach > width or y + reach < 0 or y - reach > height:
            return
    pixels = _apply(asset._pixels, sprite) if sprite._effects else asset._pixels
    _blit(
        target,
        pixels,
        asset.anchor,
        (x, y),
        _visual_direction(direction, style),
        scale,
        _mirrored(direction, style),
    )


def frame(stage: Stage) -> None:
    """Clear, draw in stable layer order, then invoke overlay callbacks."""
    target = stage._target
    if target is None:
        return
    if stage._ui_focus is not None:
        from .ui import _check_focus

        _check_focus(stage._ui_focus)
    members = sorted(stage._members, key=attrgetter("layer"))
    display = stage._accelerated_display
    if display is not None:
        from pygame._sdl2.sdl2 import error as SDLError

        try:
            if _gpu_frame(stage, display, members):
                display.renderer.present()
                return
        except (pygame.error, SDLError):
            # A failed upload/draw can still present the software surface in this window.
            pass
    target.fill(stage.background)
    batch: list[tuple[pygame.Surface, tuple[int, int]]] = []
    width, height = target.get_size()
    half_width, half_height = stage.width / 2, stage.height / 2
    camera_x, camera_y = stage.camera
    previous_pixels: pygame.Surface | None = None
    prepared: pygame.Surface | None = None
    # The two pixel formats round destination alpha differently on translucent
    # surfaces. An opaque clear followed by normal sprite blits stays opaque.
    masks = target.get_masks()
    opaque_clear = pygame.Color(stage.background).a == 255
    convert_shared = (
        masks[:3] == (0xFF0000, 0xFF00, 0xFF)
        and (not masks[3] or opaque_clear)
        and target.get_bitsize() == 32
        and pygame.display.get_surface() is not None
    )
    overlays = False
    for obj in members:
        if type(obj) is Sprite:
            if obj._bubble is not None:
                overlays = True
            if not obj._visible:
                continue
            transform = obj._transform
            image = obj._visual
            if (
                isinstance(transform, _Placement)
                and transform.direction == 90
                and obj._scale == 1
                and not obj._effects
                and type(image) is Image
            ):
                x, y = transform.position
                ax, ay = image._anchor
                pixels = image._pixels
                w, h = pixels.get_size()
                # Keep _blit's center and anchor rounding, including fractional anchors.
                x = half_width + x - camera_x + (w / 2 - ax)
                y = half_height - y + camera_y - (ay - h / 2)
                left, top = floor(x - w / 2 + 0.5), floor(y - h / 2 + 0.5)
                if -w < left < width and -h < top < height:
                    # Convert once for a run of shared costumes. A unique image
                    # passes through without allocating a converted surface.
                    if convert_shared:
                        if pixels is not previous_pixels:
                            previous_pixels, prepared = pixels, None
                        elif prepared is None:
                            prepared = pixels.convert_alpha()
                        if prepared is not None:
                            pixels = prepared
                    batch.append((pixels, (left, top)))
                    if len(batch) == 256:
                        target.fblits(batch)
                        batch.clear()
                continue
        else:
            overlays = True
        if obj.visible:
            if batch:
                target.fblits(batch)
                batch.clear()
            if masks[3]:
                convert_shared = False
            if isinstance(obj, Sprite):
                _sprite(stage, target, obj)
            elif isinstance(obj, Puppet):
                _puppet(stage, target, obj)
            elif isinstance(obj, TileMap):
                _tiles(stage, target, obj)
            elif isinstance(obj, TiledBackground):
                _background(stage, target, obj)
    if batch:
        target.fblits(batch)
    if overlays:
        from ._ui import _draw as draw_ui

        for obj in members:
            if isinstance(obj, (Sprite, Puppet)) and obj._bubble is not None:
                _draw_bubble(stage, target, obj)
        for obj in members:
            if isinstance(obj, (Button, Label, ProgressBar, Panel)) and obj.visible:
                draw_ui(stage, target, obj)
    for callback in tuple(stage._draws):
        canvas = Canvas(target, stage)
        try:
            from .stage import _check_callback_result

            _check_callback_result(callback(canvas), "draw")
        finally:
            canvas._surface = None
    from ._alerts import _draw as draw_alert

    draw_alert(stage, target)
    pygame.display.flip()


def _puppet(stage: Stage, target: pygame.Surface, actor: Puppet) -> None:
    from ._effects import _apply, _settings

    if _settings(actor):
        source, anchor = _assembled(actor)
        _blit(
            target,
            _apply(source, actor),
            anchor,
            stage.to_screen(actor.position),
            _visual_direction(actor.direction, actor.rotation_style),
            actor.scale,
            _mirrored(actor.direction, actor.rotation_style),
        )
        return
    pivots = _pivots(actor.pose)
    direction = _visual_direction(actor.direction, actor.rotation_style)
    mirrored = _mirrored(actor.direction, actor.rotation_style)
    for name, image in actor._parts.items():
        (px, py), angle = pivots[name]
        dx, dy = _rotate((-px if mirrored else px, py), direction, actor.scale)
        _image(
            stage,
            target,
            image,
            (actor.x + dx, actor.y + dy),
            direction - angle if mirrored else direction + angle,
            actor.scale,
            mirrored,
        )


def _assembled(actor: Puppet) -> tuple[pygame.Surface, Point]:
    """Compose the current rig once in local coordinates; return pixels and its pivot anchor."""
    pivots = _pivots(actor.pose)
    points: list[Point] = []
    for name, image in actor._parts.items():
        (px, py), angle = pivots[name]
        ax, ay = image.anchor
        for x in (0, image.width):
            for y in (0, image.height):
                dx, dy = _rotate((x - ax, ay - y), angle + 90)
                points.append((px + dx, py + dy))
    left, right = floor(min(x for x, _ in points)), ceil(max(x for x, _ in points))
    bottom, top = floor(min(y for _, y in points)), ceil(max(y for _, y in points))
    source = pygame.Surface((max(1, right - left), max(1, top - bottom)), pygame.SRCALPHA)
    for name, image in actor._parts.items():
        (px, py), angle = pivots[name]
        _blit(source, image._pixels, image.anchor, (px - left, top - py), angle + 90, 1, False)
    return source, (-float(left), float(top))


def _tiles(stage: Stage, target: pygame.Surface, tiles: TileMap) -> None:
    """Cull by visible cells. Scaled images are scratch for this draw call only."""
    if tiles.opacity == 0:
        return
    scaled: dict[str, pygame.Surface] = {}
    width, height = tiles.tile_size
    cx, cy = tuple(
        origin + (camera - origin) * factor
        for origin, camera, factor in zip(tiles.parallax_origin, stage.camera, tiles.parallax)
    )
    viewport = Bounds(
        cx - stage.width / 2, cy - stage.height / 2, cx + stage.width / 2, cy + stage.height / 2
    )
    for row, column in tiles.tiles_touching(viewport, solid_only=False):
        key = tiles.get_tile(row=row, column=column)
        if key is None:
            continue
        if key not in scaled:
            image = pygame.transform.scale(tiles.palette[key]._pixels, tiles.tile_size)
            if tiles.opacity < 1:
                image = image.copy()
                image.set_alpha(round(tiles.opacity * 255))
            scaled[key] = image
        x = stage.width / 2 + tiles.x + column * width - cx
        y = stage.height / 2 - tiles.y + row * height + cy
        target.blit(scaled[key], (round(x), round(y)))


def _background(stage: Stage, target: pygame.Surface, background: TiledBackground) -> None:
    """Repeat into a temporary clip, restoring the render target before overlays."""
    if background.opacity == 0:
        return
    area = background.area or stage.bounds
    x, y = stage.to_screen((area.left, area.top), world=False)
    previous = target.get_clip()
    viewport = stage.bounds
    left, right = max(area.left, viewport.left), min(area.right, viewport.right)
    bottom, top = max(area.bottom, viewport.bottom), min(area.top, viewport.top)
    if left >= right or bottom >= top:
        return
    clip_x, clip_y = stage.to_screen((left, top), world=False)
    clip = previous.clip(
        pygame.Rect(round(clip_x), round(clip_y), round(right - left), round(top - bottom))
    )
    if clip.width == 0 or clip.height == 0:
        return
    image = background.image
    pixels = image._pixels
    if background.opacity < 1:
        pixels = pixels.copy()
        pixels.set_alpha(round(background.opacity * 255))
    target.set_clip(clip)
    dx = background.offset[0] - stage.camera[0] * background.parallax[0]
    dy = background.offset[1] - stage.camera[1] * background.parallax[1]
    phase_x = (x % image.width + dx % image.width) % image.width
    phase_y = (y % image.height - dy % image.height) % image.height
    start_x = clip.left - (clip.left - round(phase_x)) % image.width
    start_y = clip.top - (clip.top - round(phase_y)) % image.height
    try:
        for top in range(start_y, clip.bottom, image.height):
            for left in range(start_x, clip.right, image.width):
                target.blit(pixels, (left, top))
    finally:
        target.set_clip(previous)
