"""Exercise the packaged catalog, gallery command and actual first-game guide."""

import runpy
import sys
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pygame
import pytest

from plocks import Image, Sprite, Stage, TileMap
from plocks._runtime import _key, advance, close
from plocks.art import characters, items, scenery, tiles
from plocks.cli import main


def test_catalog_contains_playable_images(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    for collection in (characters, items, tiles, scenery):
        assert len(set(collection.__all__)) >= 42
        for name in collection.__all__:
            image = cast(Callable[[], Image], getattr(collection, name))()
            assert image.to_pillow().getbbox()
            if collection is tiles:
                assert (image.width, image.height) == (32, 32)
            if collection is characters:
                assert image.anchor == (image.width / 2, image.height)
    assert (items.plocks_logo().width, items.plocks_logo().height) == (48, 48)


def test_gallery_selects_and_copies_from_multiple_pages(monkeypatch: pytest.MonkeyPatch) -> None:
    copied: list[str] = []
    rendered: list[tuple[int, int]] = []
    events = iter(
        (
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN),
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_2),
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(222, 394)),
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(620, 546)),
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_PAGEDOWN),
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN),
            pygame.event.Event(pygame.QUIT),
        )
    )

    def wait() -> pygame.event.Event:
        display = pygame.display.get_surface()
        assert display is not None
        rendered.append(display.get_size())
        return next(events)

    monkeypatch.setattr(sys, "argv", ["plocks", "art"])
    monkeypatch.setattr(pygame.event, "wait", wait)
    monkeypatch.setattr(pygame.scrap, "put_text", copied.append)
    assert main() == 0
    assert copied == ["characters.dinosaur()", "items.treasure_chest()", "items.magnifying_glass()"]
    assert rendered and pygame.display.get_surface() is None


def test_first_game_hops_on_space_from_an_empty_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    guide = Path(__file__).parents[1] / "docs/start/from-scratch.md"
    program = guide.read_text().split("```python\n", 1)[1].split("```", 1)[0]
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(Stage, "run", lambda self: None)
    script = tmp_path / "hop.py"
    script.write_text(program)
    game = runpy.run_path(str(script), run_name="__main__")
    stage = cast(Stage, game["stage"])
    hero = cast(Sprite, game["hero"])
    floor = cast(TileMap, game["floor"])
    try:
        assert hero.y == floor.bounds.top == -100
        assert floor.palette["g"].width == 32
        stage._state = "running"
        stage._last_wall = 0
        _key(stage, pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
        for tick in range(1, 14):
            advance(stage, tick / 60)
        assert hero.y > -75
        for tick in range(14, 50):
            advance(stage, tick / 60)
        assert hero.y == pytest.approx(floor.bounds.top)
    finally:
        close(stage)
