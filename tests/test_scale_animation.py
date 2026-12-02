"""Scale actions use the normal clock and update actual actor geometry."""

from collections.abc import Iterator

import pytest

from plocks import Effect, Image, Sprite, Stage
from plocks._runtime import close
from plocks._scripts import _sample, _step


@pytest.fixture
def stage() -> Iterator[Stage]:
    owner = Stage()
    owner._state = "running"
    yield owner
    close(owner)


def tick(stage: Stage, count: int = 1) -> None:
    for _ in range(count):
        if stage.running and not stage.paused:
            _step(stage)
            stage._tick += 1
            _sample(stage)


def test_grow_while_another_actor_moves(stage: Stage) -> None:
    hero = Sprite(Image.rectangle(10, 10, color="red"))
    friend = Sprite(Image.rectangle(10, 10, color="blue"))
    stage.add(hero)
    stage.add(friend)
    action = hero.animate_effect(Effect.SCALE, to=2, seconds=1)
    friend.glide_by(x=60, seconds=1)
    tick(stage, 30)
    assert hero.scale == pytest.approx(1.5)
    assert hero.bounds.width == pytest.approx(15)
    assert friend.x == pytest.approx(30)
    tick(stage, 31)
    assert action.done and hero.scale == 2


def test_sequence_repeat_and_zero_duration(stage: Stage) -> None:
    hero = Sprite(Image.rectangle(10, 10, color="red"))
    stage.add(hero)
    action = hero.act(
        hero.repeat(2)
        .animate_effect(Effect.SCALE, to=2, seconds=0.1)
        .animate_effect(Effect.SCALE, to=1, seconds=0.1)
    )
    tick(stage, 25)
    assert action.done and hero.scale == pytest.approx(1)
    immediate = hero.animate_effect(Effect.SCALE, to=3, seconds=0)
    tick(stage)
    assert hero.scale == 3 and not immediate.done
    tick(stage)
    assert immediate.done


def test_pause_cancel_and_direct_replacement(stage: Stage) -> None:
    hero = Sprite(Image.rectangle(10, 10, color="red"))
    stage.add(hero)
    action = hero.animate_effect(Effect.SCALE, to=3, seconds=1)
    tick(stage, 15)
    stage.pause()
    tick(stage, 20)
    assert hero.scale == pytest.approx(1.5)
    stage.resume()
    hero.scale = 0.75
    assert action.cancelled and hero.scale == 0.75
    tick(stage, 30)
    assert hero.scale == 0.75


def test_new_writer_and_validation(stage: Stage) -> None:
    hero = Sprite(Image.rectangle(10, 10, color="red"))
    stage.add(hero)
    first = hero.act(hero.sequence().animate_effect(Effect.SCALE, to=2, seconds=1).move(20))
    tick(stage, 15)
    with pytest.raises(ValueError):
        hero.animate_effect(Effect.SCALE, to=0, seconds=1)
    with pytest.raises(ValueError):
        hero.scale = -1
    assert not first.done
    second = hero.animate_effect(Effect.SCALE, to=0.5, seconds=0.5)
    tick(stage)
    assert first.cancelled and not second.done
    tick(stage, 31)
    assert hero.scale == 0.5 and hero.x == 0


def test_puppet_clone_and_removal(stage: Stage) -> None:
    from plocks import Puppet

    puppet = Puppet.stick_figure()
    stage.add(puppet)
    action = puppet.animate_effect(Effect.SCALE, to=2, seconds=1)
    tick(stage, 30)
    clone = puppet.clone()
    assert clone.scale == pytest.approx(1.5)
    puppet.remove()
    assert action.cancelled and puppet.scale == pytest.approx(1.5)
    tick(stage, 31)
    assert clone.scale == pytest.approx(1.5)


def test_physics_shape_changes_with_scale() -> None:
    from plocks.physics import _native

    stage = Stage(physics=True)
    stage._state = "running"
    try:
        hero = Sprite(Image.rectangle(10, 20, color="red"))
        stage.add(hero)
        action = hero.animate_effect(Effect.SCALE, to=2, seconds=1)
        tick(stage, 30)
        native = _native(hero.body)
        shape = next(iter(native.shapes))
        assert shape.bb.right - shape.bb.left == pytest.approx(15)
        assert shape.bb.top - shape.bb.bottom == pytest.approx(30)
        tick(stage, 31)
        assert action.done and hero.scale == 2
    finally:
        close(stage)


def test_after_and_easing(stage: Stage) -> None:
    from plocks import Ease

    hero = Sprite(Image.rectangle(10, 10, color="red"))
    stage.add(hero)
    first = hero.animate_effect(Effect.SCALE, to=2, seconds=0.5)
    second = hero.animate_effect(Effect.SCALE, to=1, seconds=0.5, easing=Ease.IN, after=first)
    tick(stage, 45)
    assert first.done and not second.done
    assert hero.scale == pytest.approx(1.75)
    tick(stage, 16)
    assert second.done and hero.scale == 1


def test_during_rejects_two_scale_writers(stage: Stage) -> None:
    from plocks import StageError

    hero = Sprite(Image.rectangle(10, 10, color="red"))
    stage.add(hero)
    hero.act(
        hero.sequence().during(
            hero.sequence().animate_effect(Effect.SCALE, to=2, seconds=1),
            meanwhile=hero.sequence().animate_effect(Effect.SCALE, to=3, seconds=1),
        )
    )
    with pytest.raises(StageError, match="same property"):
        tick(stage)


def test_effect_scale_shares_real_scale_with_animation(stage: Stage) -> None:
    hero = Sprite(Image.rectangle(10, 10, color="red"))
    friend = Sprite(Image.rectangle(10, 10, color="blue"))
    stage.add(hero)
    stage.add(friend)
    action = hero.animate_effect(Effect.SCALE, to=2, seconds=1)
    friend.glide_by(x=60, seconds=1)
    tick(stage, 30)
    assert hero.scale == pytest.approx(1.5)
    assert hero.bounds.width == pytest.approx(15)
    assert friend.x == pytest.approx(30)
    tick(stage, 31)
    assert action.done and hero.scale == 2
    assert Effect.SCALE not in hero._effects


def test_effect_set_change_clear_and_script(stage: Stage) -> None:
    hero = Sprite(Image.rectangle(10, 10, color="red"))
    stage.add(hero)
    action = hero.act(
        hero.sequence()
        .set_effect(Effect.SCALE, 2)
        .change_effect(Effect.SCALE, by=-0.5)
        .animate_effect(Effect.SCALE, to=3, seconds=0.1)
    )
    tick(stage, 7)
    assert action.done and hero.scale == 3
    hero.clear_effects()
    tick(stage)
    assert hero.scale == 1 and not hero._effects


def test_scale_effect_writers_interrupt_each_other(stage: Stage) -> None:
    hero = Sprite(Image.rectangle(10, 10, color="red"))
    stage.add(hero)
    first = hero.animate_effect(Effect.SCALE, to=2, seconds=1)
    tick(stage, 15)
    second = hero.animate_effect(Effect.SCALE, to=3, seconds=1)
    tick(stage)
    assert first.cancelled and not second.done
    hero.scale = 0.5
    assert second.cancelled
    third = hero.animate_effect(Effect.SCALE, to=3, seconds=1)
    tick(stage, 15)
    reset = hero.clear_effects()
    tick(stage)
    assert third.cancelled and reset.done and hero.scale == 1


def test_scale_effect_validation_preserves_writer(stage: Stage) -> None:
    hero = Sprite(Image.rectangle(10, 10, color="red"))
    stage.add(hero)
    action = hero.animate_effect(Effect.SCALE, to=2, seconds=1)
    tick(stage, 10)
    with pytest.raises(ValueError):
        hero.set_effect(Effect.SCALE, 0)
    with pytest.raises(ValueError):
        hero.animate_effect(Effect.SCALE, to=-1, seconds=1)
    assert not action.done
    hero.change_effect(Effect.SCALE, by=-5)
    with pytest.raises(ValueError, match="scale"):
        tick(stage)
    assert not action.done


def test_scale_effect_puppet_and_clone(stage: Stage) -> None:
    from plocks import Puppet

    puppet = Puppet.stick_figure()
    stage.add(puppet)
    puppet.set_effect(Effect.SCALE, 2)
    tick(stage)
    clone = puppet.clone()
    clone.change_effect(Effect.SCALE, by=-0.5)
    tick(stage)
    assert puppet.scale == 2 and clone.scale == 1.5
    assert Effect.SCALE not in clone._effects


def test_scale_effect_updates_physics() -> None:
    from plocks import Effect
    from plocks.physics import _native

    stage = Stage(physics=True)
    stage._state = "running"
    try:
        hero = Sprite(Image.rectangle(10, 20, color="red"))
        stage.add(hero)
        hero.set_effect(Effect.SCALE, 2)
        tick(stage)
        shape = next(iter(_native(hero.body).shapes))
        assert shape.bb.right - shape.bb.left == pytest.approx(20)
        assert shape.bb.top - shape.bb.bottom == pytest.approx(40)
        hero.clear_effects()
        tick(stage)
        shape = next(iter(_native(hero.body).shapes))
        assert shape.bb.right - shape.bb.left == pytest.approx(10)
    finally:
        close(stage)


def test_clear_effects_conflicts_with_scale_inside_during(stage: Stage) -> None:
    from plocks import StageError

    hero = Sprite(Image.rectangle(10, 10, color="red"))
    stage.add(hero)
    hero.act(
        hero.sequence().during(
            hero.sequence().animate_effect(Effect.SCALE, to=2, seconds=1),
            meanwhile=hero.sequence().clear_effects(),
        )
    )
    with pytest.raises(StageError, match="same property"):
        tick(stage)


def test_scale_has_one_public_animation_api(stage: Stage) -> None:
    from plocks import Puppet

    hero = Sprite(Image.rectangle(10, 10, color="red"))
    puppet = Puppet.stick_figure()
    assert not hasattr(hero, "animate_scale")
    assert not hasattr(puppet, "animate_scale")
    assert not hasattr(hero.sequence(), "animate_scale")
