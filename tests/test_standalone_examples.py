"""Run the new single-file games from an unrelated folder."""

import ast
from collections.abc import Callable, Iterator
from pathlib import Path
from runpy import run_path
from typing import cast

import pygame
import pytest

from plocks import (
    Button,
    GamepadButton,
    GamepadPress,
    Label,
    MouseButton,
    Point,
    Puppet,
    Sprite,
    Stage,
    TileMap,
)
from plocks._render import frame
from plocks._runtime import _key, advance, close
from plocks._scripts import _trigger

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
NAMES = (
    "clone_blaster",
    "frog_hop",
    "maze_quest",
    "mural",
    "orchard",
    "platformer",
    "puppet_parade",
    "signal_station",
    "sky_mail",
    "swing_lab",
    "tide_pool",
    "village_builder",
)


def tick(stage: Stage, count: int = 1) -> None:
    for _ in range(count):
        advance(stage, (stage._last_wall or 0) + 1 / 60)


def click(stage: Stage, position: Point) -> None:
    stage._pending.append((position, MouseButton.LEFT))
    tick(stage, 2)


@pytest.fixture
def play(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[Callable[[str], dict[str, object]]]:
    monkeypatch.chdir(tmp_path)
    open_stages: list[Stage] = []

    def open_game(name: str) -> dict[str, object]:
        game = run_path(str(EXAMPLES / f"{name}.py"))
        stage = cast(Stage, game["stage"])
        open_stages.append(stage)
        stage._state = "running"
        stage._last_wall = 0
        for handler in tuple(stage._starts):
            _trigger(stage, handler)
        return game

    yield open_game
    for stage in open_stages:
        close(stage)


@pytest.mark.parametrize("name", NAMES)
def test_example_renders_without_external_art(
    name: str, play: Callable[[str], dict[str, object]]
) -> None:
    source = EXAMPLES / f"{name}.py"
    tree = ast.parse(source.read_text())
    modules = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
    assert modules <= {"plocks", "plocks.art", "random"}
    assert "plocks.art" in modules
    stage = cast(Stage, play(name)["stage"])
    stage._target = pygame.display.set_mode((stage.width, stage.height))
    tick(stage, 45)
    frame(stage)
    assert stage._target.get_bounding_rect().size == (stage.width, stage.height)


def test_platformer_route_reaches_flag(play: Callable[[str], dict[str, object]]) -> None:
    game = play("platformer")
    stage, hero = cast(Stage, game["stage"]), cast(Sprite, game["hero"])
    _key(stage, pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT))
    jumping = False
    for _ in range(450):
        should_jump = hero.body.grounded and (
            -197 < hero.x < -145 or -35 < hero.x < 82 or 220 < hero.x < 310
        )
        if should_jump != jumping:
            kind = pygame.KEYDOWN if should_jump else pygame.KEYUP
            _key(stage, pygame.event.Event(kind, key=pygame.K_SPACE))
            jumping = should_jump
        tick(stage)
        if stage.paused:
            break
    assert stage.paused and hero.x > 690


def test_maze_clicks_collect_all_lanterns(play: Callable[[str], dict[str, object]]) -> None:
    game = play("maze_quest")
    stage = cast(Stage, game["stage"])
    lanterns = cast(list[Sprite], game["lanterns"])
    for lantern in tuple(lanterns):
        click(stage, lantern.position)
        tick(stage, 300)
        assert lantern not in stage.objects
    assert not lanterns


def test_meteor_mail_clone_hits_and_is_removed(play: Callable[[str], dict[str, object]]) -> None:
    game = play("clone_blaster")
    stage = cast(Stage, game["stage"])
    ship, shot = cast(Sprite, game["ship"]), cast(Sprite, game["shot"])
    rocks = cast(list[Sprite], game["rocks"])
    ship.x = rocks[0].x
    stage._pending.append(GamepadPress(stage.gamepads[0], GamepadButton.B))
    tick(stage, 70)
    assert len(rocks) == 4 and shot.clone_count == 0


def test_lighthouse_delivery_can_land_on_the_pier(play: Callable[[str], dict[str, object]]) -> None:
    game = play("swing_lab")
    stage, hint = cast(Stage, game["stage"]), cast(Label, game["hint"])
    tick(stage, 65)
    click(stage, cast(Button, game["cut"]).position)
    tick(stage, 90)
    assert "delivered" in hint.text


def test_mural_brush_paints_and_clear_erases(play: Callable[[str], dict[str, object]]) -> None:
    game = play("mural")
    stage, map_ = cast(Stage, game["stage"]), cast(TileMap, game["world"])
    first_cell = map_.cell_center(row=0, column=0)
    click(stage, first_cell)
    assert map_.get_tile(row=0, column=0) == "w"
    click(stage, cast(Button, game["choose"]).position)
    click(stage, first_cell)
    assert map_.get_tile(row=0, column=0) == "g"
    stage._pending.append((first_cell, MouseButton.RIGHT))
    tick(stage, 2)
    assert map_.get_tile(row=0, column=0) == "s"
    click(stage, map_.cell_center(row=0, column=1))
    click(stage, cast(Button, game["clear"]).position)
    assert map_.get_tile(row=0, column=1) == "s"


def test_orchard_answers_six_orders(play: Callable[[str], dict[str, object]]) -> None:
    game = play("orchard")
    stage = cast(Stage, game["stage"])
    scoreboard = cast(Label, game["scoreboard"])
    pictures = cast(dict[Sprite, str], game["pictures"])
    # The next order is chosen after every correct guess.
    state = cast(Callable[..., object], game["pick"]).__globals__
    for _ in range(6):
        basket = next(actor for actor, picture in pictures.items() if picture == state["order"])
        click(stage, basket.position)
    assert scoreboard.text == "6 / 6"
    click(stage, cast(Button, game["again"]).position)
    assert scoreboard.text == "0 / 6"


def test_sky_post_delivers_and_returns(play: Callable[[str], dict[str, object]]) -> None:
    game = play("sky_mail")
    stage, bird = cast(Stage, game["stage"]), cast(Sprite, game["bird"])
    mailbox = cast(Sprite, game["mailbox"])
    home = bird.position
    click(stage, mailbox.bounds.center)
    tick(stage, 67)
    assert bird.x == pytest.approx(mailbox.x)
    tick(stage, 120)
    assert bird.position == pytest.approx(home)


def test_signal_station_accepts_typed_messages_from_buttons(
    play: Callable[[str], dict[str, object]],
) -> None:
    game = play("signal_station")
    stage, status = cast(Stage, game["stage"]), cast(Label, game["status"])
    click(stage, cast(Button, game["start"]).position)
    tick(stage, 151)
    for color in cast(list[str], game["sequence"]):
        button = next(
            obj for obj in stage.objects if isinstance(obj, Button) and obj.text == color.title()
        )
        click(stage, button.position)
    assert "got all three" in status.text


def test_kite_parade_interpolates_a_puppet(play: Callable[[str], dict[str, object]]) -> None:
    game = play("puppet_parade")
    stage, performer = cast(Stage, game["stage"]), cast(Puppet, game["performer"])
    tick(stage, 120)
    click(stage, cast(Button, game["bow"]).position)
    tick(stage, 28)
    assert performer.pose.angles["body"] > 10


def test_tide_pool_uses_both_keyboard_sticks(play: Callable[[str], dict[str, object]]) -> None:
    game = play("tide_pool")
    stage = cast(Stage, game["stage"])
    crab, turtle, shell = (cast(Sprite, game[key]) for key in ("crab", "turtle", "shell"))
    _key(stage, pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d))
    _key(stage, pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT))
    tick(stage, 25)
    assert crab.x > -270 and turtle.x < 270
    shell.position = crab.position
    _key(stage, pygame.event.Event(pygame.KEYUP, key=pygame.K_d))
    _key(stage, pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a))
    tick(stage, 100)
    assert cast(dict[Sprite, int], game["points"])[crab] == 1


def test_village_builder_progress_and_construction(
    play: Callable[[str], dict[str, object]],
) -> None:
    from plocks import Action, Button, Panel, ProgressBar

    game = play("village_builder")
    stage = cast(Stage, game["stage"])
    one = cast(Sprite, game["worker_one"])
    two = cast(Sprite, game["worker_two"])
    tree = cast(Sprite, game["tree"])
    rock = cast(Sprite, game["rock"])
    jobs = cast(dict[Sprite, tuple[str, Action]], game["jobs"])
    resources = cast(dict[str, int], game["resources"])
    meters = cast(dict[Sprite, ProgressBar], game["meters"])
    building_meter = cast(ProgressBar, game["building_meter"])
    cottage = cast(Sprite, game["cottage_plot"])
    market = cast(Sprite, game["market_plot"])
    build = cast(Button, game["build"])
    bottom = cast(Panel, game["bottom"])

    def actor_click(actor: Sprite) -> None:
        click(stage, (actor.x, actor.y + actor.image.height / 2))

    def build_click() -> None:
        click(
            stage, (bottom.position[0] + build.position[0], bottom.position[1] + build.position[1])
        )

    assert not build.enabled and not building_meter.visible
    build_click()
    assert resources == {"wood": 0, "stone": 0}

    actor_click(tree)
    first_trip = jobs[one][1]
    actor_click(rock)
    assert first_trip.cancelled
    actor_click(tree)
    actor_click(two)
    actor_click(rock)
    tick(stage, 25)
    for worker in (one, two):
        meter = meters[worker]
        assert meter.visible and meter.position == (worker.x, worker.y + worker.image.height + 9)
        assert meter.value == 0

    tick(stage, 55)
    assert all(0 < meters[worker].value < meters[worker].maximum for worker in (one, two))
    tick(stage, 370)
    assert resources["wood"] >= 4 and resources["stone"] >= 2 and build.enabled
    before = dict(resources)
    build_click()
    assert resources["wood"] == before["wood"] - 4 and resources["stone"] == before["stone"] - 2
    tick(stage, 90)
    assert building_meter.visible and 0 < building_meter.value < building_meter.maximum
    assert building_meter.position == (cottage.x, cottage.y + cottage.image.height + 12)
    tick(stage, 100)
    assert not building_meter.visible and cottage.image.width == 104
    assert build.text.startswith("Market")

    for _ in range(12):
        if build.enabled:
            break
        tick(stage, 120)
    assert build.enabled
    build_click()
    tick(stage, 30)
    assert building_meter.visible and building_meter.position[0] == market.x
    tick(stage, 165)
    assert market.image.width == 108 and stage.paused and build.text == "Village complete!"
    assert (
        not jobs and not building_meter.visible and not any(bar.visible for bar in meters.values())
    )
