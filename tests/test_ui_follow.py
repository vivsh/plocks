"""Live widget placement shares one camera transform between painting and input."""

from dataclasses import fields

import pygame
import pytest

from plocks import (
    Anchor,
    Button,
    Image,
    Label,
    MouseButton,
    Panel,
    ProgressBar,
    Puppet,
    Sprite,
    Stage,
    StageError,
)
from plocks._render import frame
from plocks._runtime import advance, close, dispatch
from plocks._ui import _hit
from plocks._ui_layout import _control_rect, _rect
from plocks.ui import _UIFollow


def test_centered_coordinate_conversion() -> None:
    stage = Stage(241, 181)
    stage.camera = (500.25, -160.5)
    screen = stage.world_to_screen((530, -200))
    assert screen == (29.75, -39.5)
    assert stage.screen_to_world(screen) == (530, -200)
    assert stage.to_screen(screen, world=False) == stage.to_screen((530, -200))
    assert stage.world_to_screen(stage.camera) == (0, 0)
    with pytest.raises(ValueError):
        stage.world_to_screen((float("nan"), 0))
    with pytest.raises(ValueError):
        stage.screen_to_world((0, float("inf")))


def test_health_bar_keeps_up_with_physics_camera_and_rendering() -> None:
    stage = Stage(240, 180, physics=True)
    stage._target = pygame.display.set_mode((240, 180))
    stage._state, stage._last_wall = "running", 0
    hero = Sprite(Image.rectangle(50, 54, color="orange"))
    health = ProgressBar(value=100, width=50, height=8, color="lime")
    stage.add(hero)
    stage.add(health)
    stage.follow(hero, offset=(-30, 15), smoothing=0.08)
    health.follow(hero, offset=(0, 35))
    hero.body.velocity = (800, 560)
    try:
        for tick in range(1, 9):
            advance(stage, tick / stage.tick_rate)
            frame(stage)
            x, y = stage.world_to_screen(hero.position)
            assert health.position == (x, y + 35)
            sx, sy = stage.to_screen(health.position, world=False)
            assert stage._target.get_at((round(sx), round(sy)))[:3] == (0, 255, 0)
        assert hero.x > 90 and hero.y > 40
    finally:
        close(stage)


@pytest.mark.parametrize("kind", ["label", "button", "meter", "panel"])
def test_follow_uses_one_position_and_preserves_anchor(kind: str) -> None:
    stage = Stage()
    hero = Puppet.stick_figure()
    label = Label("Name", anchor=Anchor.TOP_LEFT)
    button = Button("Go", anchor=Anchor.TOP_LEFT)
    meter = ProgressBar(anchor=Anchor.TOP_LEFT)
    panel = Panel(anchor=Anchor.TOP_LEFT)
    widgets: dict[str, Label | Button | ProgressBar | Panel] = {
        "label": label,
        "button": button,
        "meter": meter,
        "panel": panel,
    }
    widget = widgets[kind]
    stage.add(hero)
    try:
        with pytest.raises(StageError):
            widget.follow(hero)
        stage.add(widget)
        hero.position = (100, 60)
        stage.camera = (25, 15)
        widget.follow(hero, offset=(8, 20))
        assert widget.position == (83, 65)
        binding = widget._position
        assert isinstance(binding, _UIFollow)
        assert tuple(field.name for field in fields(_UIFollow)) == ("actor", "offset")
        with pytest.raises(ValueError):
            widget.follow(hero, offset=(float("nan"), 0))
        assert id(widget._position) == id(binding)
        with pytest.raises(ValueError):
            widget.position = (0, float("nan"))
        assert id(widget._position) == id(binding)
        hero.x += 15
        stage.camera = (35, -5)
        assert widget.position == (88, 85)
        assert _control_rect(stage, widget).topleft == (328, 95)
        widget.unfollow()
        assert widget._position == (88, 85)
        hero.position = (0, 0)
        assert widget.position == (88, 85)
        widget.follow(hero)
        widget.position = (12, 13)
        assert widget._position == (12, 13)
        widget.follow(hero)
        stage.remove(widget)
        assert widget._position == (-35, 5)
        stage.add(widget)
        hero.position = (10, 20)
        assert widget.position == (-35, 5)
    finally:
        close(stage)


def test_following_panel_and_child_share_live_hit_geometry() -> None:
    stage = Stage(241, 181)
    stage._target = pygame.display.set_mode((241, 181))
    stage._state = "running"
    hero = Sprite(Image.rectangle(20, 20), x=25)
    friend = Sprite(hero.image, x=45)
    panel = Panel(width=100, height=80, anchor=Anchor.TOP_LEFT, color="darkgray")
    button = Button("Go", width=20, height=18)
    label = Label("Name", position=(0, 20))
    panel.add(button)
    panel.add(label)
    for obj in (hero, friend, panel):
        stage.add(obj)
    try:
        panel.follow(hero, offset=(-30, 40))
        button.follow(friend, offset=(0, 5))
        stage.camera = (15.5, 10.5)
        friend.x += 5
        sx, sy = stage.world_to_screen(friend.position)
        expected = _rect(stage, (sx, sy + 5), 20, 18)
        assert _control_rect(stage, button) == expected
        panel_rect = _control_rect(stage, panel)
        assert _control_rect(stage, label).centerx == panel_rect.centerx
        # Odd-sized viewports retain the existing half-pixel anchor rounding.
        assert abs(_control_rect(stage, label).centery - (panel_rect.centery - 20)) <= 1
        frame(stage)
        assert (
            stage._target.get_at((expected.left + 3, expected.top + 3))[:3]
            == pygame.Color(stage.ui_theme.button_color)[:3]
        )
        called: list[str] = []
        button.on_click(lambda event: called.append("clicked"))
        click = stage.from_screen(expected.center, world=False)
        assert _hit(stage, click) is button
        stage._pending.append((click, MouseButton.LEFT))
        dispatch(stage)
        assert called == ["clicked"]
        friend.x += 500
        frame(stage)
        assert stage.focused_button is None
        assert _hit(stage, click) is panel
        assert (
            _hit(stage, stage.from_screen(_control_rect(stage, button).center, world=False)) is None
        )
        old = button.position
        panel.remove(button)
        assert button._position == old and button._stage is None
    finally:
        close(stage)


def test_cross_stage_follow_and_actor_removal_clear_bindings() -> None:
    stage, other = Stage(), Stage()
    sprite = Sprite(Image.rectangle(10, 10))
    unrelated = Sprite(sprite.image)
    stage.add(sprite)
    other.add(unrelated)
    clone = sprite.clone()
    panel = Panel(width=120, height=80)
    bar = ProgressBar(width=40)
    button = Button("Go", width=50, height=20)
    panel.add(bar)
    stage.add(panel)
    stage.add(button)
    try:
        panel.follow(clone)
        bar.follow(clone, offset=(0, 10))
        button.follow(clone)
        with pytest.raises(StageError):
            button.follow(unrelated)
        stage.focus(button)
        captured = [(widget, widget.position) for widget in (panel, bar, button)]
        clone.remove()
        for widget, position in captured:
            assert not widget.visible
            assert widget._position == position
        assert stage.focused_button is None
        assert sprite in stage.objects
        # A removed clone does not keep its widgets bound.
        clone = sprite.clone()
        button.visible = True
        button.follow(clone)
        stage.remove(button)
        assert button.visible and not isinstance(button._position, _UIFollow)
        stage.add(button)
        clone.x += 10
        assert button.position != clone.position
    finally:
        close(stage)
        close(other)


def test_detaching_following_panel_freezes_child_and_parent_settings() -> None:
    stage = Stage()
    hero = Sprite(Image.rectangle(20, 20), x=40, y=10)
    panel = Panel(width=140, height=80)
    label = Label("Name")
    panel.add(label)
    stage.add(hero)
    stage.add(panel)
    try:
        stage.camera = (15, 25)
        panel.follow(hero, offset=(0, 30))
        label.follow(hero, offset=(0, 20))
        panel_position, label_position = panel.position, label.position
        stage.remove(panel)
        assert panel._stage is None and label._stage is None
        assert panel._position == panel_position and label._position == label_position
        assert label in panel.children and label._panel is panel
        stage.add(panel)
        hero.position = (100, 100)
        assert panel.position == panel_position and label.position == label_position
    finally:
        close(stage)
