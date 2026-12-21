"""Portable art from the real SpriteShed export pipeline and stage membership."""

import json
from pathlib import Path
from typing import cast
from zipfile import ZipFile

import pytest

from plocks import ArtPack, AssetError, BodyType, Box, Sprite, Stage, StageError
from plocks._runtime import advance, close

FIXTURE = Path(__file__).parent / "fixtures/editors/artpack-legacy.zip"


def test_real_export_and_independent_layers(tmp_path: Path) -> None:
    with ZipFile(FIXTURE) as archive:
        archive.extractall(tmp_path)
    packed, loose = ArtPack(FIXTURE), ArtPack(tmp_path)
    assert packed.sheets == loose.sheets == ("knight",)
    assert packed.maps == loose.maps == ("village",)
    sheet = packed.sheet()
    assert sheet.frame_names == ("idle", "step")
    assert sheet.frame(1) is sheet.frame("step")
    assert sheet.frame().to_pillow().getpixel((0, 0)) == (255, 100, 0, 255)
    assert loose.image("knight", frame="step").to_pillow().getpixel((0, 0)) == (0, 100, 255, 255)
    with pytest.raises(IndexError):
        sheet.frame(-1)
    with pytest.raises(KeyError):
        sheet.frame("walk")
    with pytest.raises(AssetError, match="available"):
        packed.sheet("missing")
    level, other = packed.map(), loose.map()
    assert level.point("player_start") == level.points["Markers/player_start"] == (40, -72)
    assert tuple(layer.layer for layer in level.layers.values()) == (-2, -1)
    assert level.bounds == other.bounds
    assert all(a is not b for a, b in zip(level.layers.values(), other.layers.values()))
    assert packed.map(layer=5).layers["Ground"].layer == 5
    stage = Stage()
    hero = Sprite(sheet.frame())
    hero.position = level.point("player_start")
    stage.add(level, hero)
    assert stage.objects == (*level.layers.values(), hero)
    stage.follow(hero, bounds=level.bounds)
    with pytest.raises(ValueError):
        stage.add(other, hero)
    assert all(layer not in stage.objects for layer in other.layers.values())
    with pytest.raises(StageError):
        Stage().add(level)
    stage.remove(level, hero)
    assert not stage.objects
    stage.add(level)
    stage.remove(level.layers["Ground"])
    with pytest.raises(ValueError):
        stage.remove(level)
    assert stage.objects == (level.layers["Scenery"],)
    stage.clear()


def test_pack_source_lifetime(tmp_path: Path) -> None:
    path = tmp_path / "art.zip"
    path.write_bytes(FIXTURE.read_bytes())
    art = ArtPack(path)
    sheet, level = art.sheet(), art.map()
    path.unlink()
    assert sheet.frame_names == ("idle", "step")
    assert level.layers["Ground"].get_tile(row=11, column=0) == "1"


def test_exported_one_way_and_decorative_parallax() -> None:
    art = ArtPack(FIXTURE.with_name("artpack-parallax.zip"))
    level = art.map()
    ground, scenery = level.layers.values()
    assert ground.one_way == {"1"} and ground.body_groups["1"] == "platform"
    assert not ground.solid and not scenery.solid and not scenery.one_way
    assert not scenery.body_groups and scenery.parallax == (0.5, 0)
    stage = Stage()
    stage.add(level)
    hero = Sprite(art.image(), x=40, y=-112, body_type=BodyType.DYNAMIC)
    stage.add(hero)
    hero.body.rotation_locked = True
    stage.physics.gravity = (0, -400)
    hero.body.velocity = (0, 180)
    stage._state, stage._last_wall = "running", 0.0
    try:
        peak = hero.y
        for _ in range(120):
            advance(stage, (stage._last_wall or 0) + 1 / stage.tick_rate)
            peak = max(peak, hero.y)
        assert peak > -80
        assert hero.body.grounded and hero.y == pytest.approx(-88, abs=0.5)
    finally:
        close(stage)


def test_authored_hitbox_relative_to_anchor_and_fixed_during_images() -> None:
    art = ArtPack(FIXTURE.with_name("artpack-hitbox.zip"))
    sheet = art.sheet()
    assert sheet.shape == Box(6, 6, center=(0, 3))
    assert art.sheet(anchor=(0, 0)).shape == Box(6, 6, center=(4, -5))
    assert ArtPack(FIXTURE).sheet().shape is None
    stage = Stage()
    actor = Sprite(sheet.frame(), body_type=BodyType.DYNAMIC, shape=sheet.shape)
    stage.add(actor)
    try:
        actor.image = sheet.frame("step")
        assert actor.body.shape == sheet.shape
        assert not actor.body.auto_shape
    finally:
        close(stage)


@pytest.mark.parametrize(
    "shape",
    [
        {"kind": "circle", "radius": 0, "center": [4, 4]},
        {"kind": "box", "width": 2, "height": 3, "center": [4]},
        {"kind": "ellipse", "center": [4, 4]},
    ],
)
def test_invalid_authored_hitbox(tmp_path: Path, shape: dict[str, object]) -> None:
    with ZipFile(FIXTURE.with_name("artpack-hitbox.zip")) as archive:
        archive.extractall(tmp_path)
    sidecar = tmp_path / "assets/sprites/knight.json"
    data = cast(dict[str, object], json.loads(sidecar.read_text()))
    data["hitbox"] = shape
    sidecar.write_text(json.dumps(data))
    with pytest.raises(AssetError, match="[Hh]itbox|radius"):
        ArtPack(tmp_path).sheet()


def test_pack_rejects_loose_reference_escape(tmp_path: Path) -> None:
    root = tmp_path / "pack"
    with ZipFile(FIXTURE) as archive:
        archive.extractall(root)
    path = root / "assets/maps/village.tmj"
    data = cast(dict[str, object], json.loads(path.read_text()))
    tilesets = cast(list[dict[str, object]], data["tilesets"])
    atlas = path.parent / cast(str, tilesets[0]["image"])
    (tmp_path / "outside.png").write_bytes(atlas.read_bytes())
    tilesets[0]["image"] = "../../../outside.png"
    path.write_text(json.dumps(data))
    with pytest.raises(AssetError, match="escapes"):
        ArtPack(root).map()


def test_pack_rejects_replaced_symlink(tmp_path: Path) -> None:
    path = tmp_path / "art.zip"
    path.write_bytes(FIXTURE.read_bytes())
    art = ArtPack(path)
    path.unlink()
    path.symlink_to(FIXTURE)
    with pytest.raises(AssetError, match="Unsafe artwork source"):
        art.sheet()


@pytest.mark.parametrize("flag", ["one_way", "decorative"])
def test_conflicting_tile_collision_flags(tmp_path: Path, flag: str) -> None:
    with ZipFile(FIXTURE) as archive:
        archive.extractall(tmp_path)
    path = tmp_path / "assets/maps/village.tmj"
    data = cast(dict[str, object], json.loads(path.read_text()))
    layers = cast(list[dict[str, object]], data["layers"])
    layers[0]["properties"] = [
        {"name": "solid", "type": "bool", "value": True},
        {"name": flag, "type": "bool", "value": True},
    ]
    path.write_text(json.dumps(data))
    with pytest.raises(AssetError, match="cannot"):
        ArtPack(tmp_path).map()
