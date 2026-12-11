"""Exercise the packaged catalog, gallery command and actual first-game guide."""

import runpy
import sys
from collections.abc import Callable
from pathlib import Path
from re import DOTALL, findall
from typing import cast

import pygame
import pytest

from plocks import Image, MouseButton, Sprite, Stage, TileMap
from plocks._runtime import advance, close
from plocks.art import characters, items, scenery, tiles
from plocks.art.characters import _POSES, _STILL_CHARACTERS, _Pose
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


def test_living_character_poses_share_a_canvas_and_anchor() -> None:
    assert len(_POSES) == 8
    living = set(characters.__all__) - set(_STILL_CHARACTERS)
    assert len(living) == 38
    for name in living:
        load_pose = getattr(characters, name)
        idle: Image = load_pose()
        images = set()
        for pose in _POSES:
            image: Image = load_pose(pose=pose)
            pixels = image.to_pillow()
            assert pixels.getbbox()
            if pose != "idle":
                assert pixels.getchannel("A").getextrema()[0] == 0, (name, pose)
            assert (image.width, image.height) == (idle.width, idle.height)
            assert image.anchor == idle.anchor
            images.add(pixels.tobytes())
        assert len(images) == 8
    with pytest.raises(ValueError, match="Choose a pose"):
        characters.frog(pose=cast(_Pose, "wave"))


def test_gallery_copies_a_pose_and_returns_to_characters(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    copied: list[str] = []
    events = iter(
        (
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(401, 187)),
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(280, 488)),
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(608, 185)),
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN),
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE),
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN),
            pygame.event.Event(pygame.QUIT),
        )
    )
    monkeypatch.setattr(sys, "argv", ["plocks", "art"])
    monkeypatch.setattr(pygame.event, "wait", lambda: next(events))
    monkeypatch.setattr(pygame.scrap, "put_text", copied.append)
    assert main() == 0
    assert copied == ['characters.frog(pose="jump")', "characters.frog()"]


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


@pytest.mark.parametrize("with_floor", [False, True])
def test_first_game_hops_on_click_from_an_empty_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, with_floor: bool
) -> None:
    root = Path(__file__).parents[1]
    guide = root / "docs/start/from-scratch.md"
    program, floor_code = findall(r"```python\n(.*?)```", guide.read_text(), DOTALL)
    assert (root / "examples/frog_hop.py").read_text() == program
    if with_floor:
        after_add = "stage.add(frog)\n"
        program = program.replace(after_add, f"{after_add}\n{floor_code}", 1)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(Stage, "run", lambda self: None)
    script = tmp_path / "hop.py"
    script.write_text(program)
    game = runpy.run_path(str(script), run_name="__main__")
    stage = cast(Stage, game["stage"])
    frog = cast(Sprite, game["frog"])
    try:
        start_y = frog.y
        if with_floor:
            floor = cast(TileMap, game["floor"])
            assert start_y == floor.bounds.top
            assert floor.palette["g"].width == 32
        else:
            assert frog.position == (0, 0)

        stage._state = "running"
        stage._last_wall = 0
        stage._pending.append((frog.bounds.center, MouseButton.LEFT))
        for tick in range(1, 14):
            advance(stage, tick / 60)
        assert frog.y > start_y + 25
        assert (
            frog.image.to_pillow().tobytes() == characters.frog(pose="jump").to_pillow().tobytes()
        )
        for tick in range(14, 50):
            advance(stage, tick / 60)
        assert frog.y == pytest.approx(start_y)
        assert frog.image.to_pillow().tobytes() == characters.frog().to_pillow().tobytes()
    finally:
        close(stage)
