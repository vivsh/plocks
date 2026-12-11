"""Exercise the accelerated SDL drawing API, frame fallback and display ownership."""

from operator import attrgetter
from unittest.mock import patch

import pygame
import pytest

from plocks import Canvas, Image, Sprite, Stage, _render, _runtime
from plocks.stage import _StageObject


def test_unavailable_renderer_opens_software_display() -> None:
    stage = Stage(64, 48)
    set_mode = pygame.display.set_mode

    def reject_scaled(size: tuple[int, int], flags: int = 0, *, vsync: int = 0) -> pygame.Surface:
        if flags & pygame.SCALED:
            raise pygame.error("accelerated mode unavailable")
        return set_mode(size, flags, vsync=vsync)

    with patch.object(pygame.display, "set_mode", side_effect=reject_scaled):
        _runtime._acquire(stage, accelerated=True)
    try:
        assert stage._accelerated_display is None
        assert stage._target is pygame.display.get_surface()
        _render.frame(stage)
    finally:
        _runtime.close(stage)
    assert pygame.display.get_surface() is None


def test_error_during_software_overlay_releases_accelerated_window() -> None:
    stage = Stage()

    @stage.on_draw
    def overlay(canvas: Canvas) -> None:
        canvas.circle((0, 0), 5)
        raise ValueError("overlay failed")

    with pytest.raises(ValueError, match="overlay failed"):
        stage.run(accelerated=True)
    assert stage._accelerated_display is None and pygame.display.get_surface() is None


def test_sdl_draws_and_software_frames_share_window(monkeypatch: pytest.MonkeyPatch) -> None:
    stage = Stage(80, 60, background=(13, 38, 57))
    stage.camera = (2.5, -1.25)
    circle = Image.circle(9, color=(210, 50, 22, 170), anchor=(1.25, 2.5))
    top = Sprite(circle, x=-1.5, layer=2)
    lower = Sprite(Image.rectangle(20, 20, color="green"), layer=1)
    for actor in (top, lower, Sprite(circle, x=-44, y=12), Sprite(circle, x=99)):
        stage.add(actor)

    # Exercise real SDL textures even on CI's software-only dummy display.
    pygame.display.init()
    if pygame.display.get_driver() == "dummy":
        monkeypatch.setattr(pygame.display, "_get_renderer_info", lambda: ("test", 2))
    _runtime._acquire(stage, accelerated=True)
    display = stage._accelerated_display
    if display is None:
        _runtime.close(stage)
        pytest.skip("SDL texture renderer unavailable")
    window_id = display.window.id
    target = stage._target
    assert target is not None
    paths: list[bool] = []
    original = _render._gpu_frame

    def expected() -> pygame.Surface:
        result = target.copy()
        result.fill(stage.background)
        for actor in sorted(stage.objects, key=attrgetter("layer")):
            if isinstance(actor, Sprite) and actor.visible:
                _render._sprite(stage, result, actor)
        return result

    def capture(s: Stage, d: _render._AcceleratedDisplay, members: list[_StageObject]) -> bool:
        accelerated = original(s, d, members)
        paths.append(accelerated)
        if accelerated:
            actual = pygame.image.tobytes(d.renderer.to_surface(), "RGB")
            reference = pygame.image.tobytes(expected(), "RGB")
            assert len(actual) == len(reference)
            assert max(abs(a - b) for a, b in zip(actual, reference, strict=True)) <= 2
        return accelerated

    monkeypatch.setattr(_render, "_gpu_frame", capture)
    try:
        _render.frame(stage)
        top.direction = 55
        _render.frame(stage)
        assert pygame.image.tobytes(target, "RGB") == pygame.image.tobytes(expected(), "RGB")
        top.direction = 90
        top.x += 3
        _render.frame(stage)
        assert paths == [True, False, True]
        with patch.object(_render, "_gpu_frame", side_effect=pygame.error("upload failed")):
            top.x -= 5
            _render.frame(stage)
        assert pygame.image.tobytes(target, "RGB") == pygame.image.tobytes(expected(), "RGB")
        assert display.window.id == window_id and pygame.display.get_surface() is target
    finally:
        _runtime.close(stage)
    assert stage._target is None and stage._accelerated_display is None
