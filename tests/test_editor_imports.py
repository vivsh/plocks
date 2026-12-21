"""Real editor fixtures, timing contracts, layer geometry and portable references."""

import base64
import gzip
import json
import shutil
import struct
import zlib
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from typing import cast
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import pygame
import pytest
from PIL import Image as PillowImage

from plocks import (
    AnimationSheet,
    AssetError,
    Bounds,
    Contact,
    Image,
    PixeloramaSheet,
    Sprite,
    Stage,
    TiledMap,
    TileMap,
)
from plocks._asset_json import _document
from plocks._render import _tiles
from plocks._runtime import advance, close

FIXTURES = Path(__file__).parent / "fixtures"
ART = FIXTURES / "games/integrations_proof/assets"


def game(tmp_path: Path) -> Path:
    shutil.copytree(ART, tmp_path / "assets")
    return tmp_path / "assets"


def save(path: Path, data: dict[str, object]) -> None:
    path.write_text(json.dumps(data))


def ticks(stage: Stage, count: int) -> None:
    for _ in range(count):
        advance(stage, (stage._last_wall or 0.0) + 1 / stage.tick_rate)


def neutral_sheet() -> tuple[bytes, dict[str, object]]:
    atlas = PillowImage.new("RGBA", (6, 2))
    for index, color in enumerate(("red", "green", "blue")):
        atlas.paste(color, (index * 2, 0, index * 2 + 2, 2))
    buffer = BytesIO()
    atlas.save(buffer, format="PNG")
    png = buffer.getvalue()
    return png, {
        "format": "plocks.animation-sheet",
        "version": 1,
        "atlas_sha256": sha256(png).hexdigest(),
        "frame_size": [2, 2],
        "anchor": [1, 2],
        "frames": [
            {"name": name, "rect": [i * 2, 0, 2, 2]}
            for i, name in enumerate(("red", "green", "blue"))
        ],
        "animations": [
            {"name": "idle", "steps": [{"frame": 0, "duration_ms": 100}]},
            {
                "name": "walk",
                "steps": [
                    {"frame": 2, "duration_ms": 100},
                    {"frame": 0, "duration_ms": 200},
                    {"frame": 2, "duration_ms": 100},
                ],
            },
        ],
    }


def game_archive(path: Path, *, multiple: bool = False) -> Path:
    png, metadata = neutral_sheet()
    with ZipFile(path, "w", compression=ZIP_DEFLATED) as archive:
        archive.write(ART / "jungle.tmj", "assets/maps/jungle.tmj")
        archive.write(ART / "ground.png", "assets/maps/ground.png")
        archive.writestr("assets/sprites/hero.png", png)
        archive.writestr("assets/sprites/hero.json", json.dumps(metadata))
        if multiple:
            archive.write(ART / "jungle.tmj", "assets/maps/second.tmj")
            archive.writestr("assets/sprites/friend.png", png)
            archive.writestr("assets/sprites/friend.json", json.dumps(metadata))
    return path


def test_game_zip_loads_world_and_timed_sprite_without_extraction(tmp_path: Path) -> None:
    path = game_archive(tmp_path / "game.zip")
    level = TiledMap(path, x=-160, y=64)
    sheet = AnimationSheet(path)
    assert list(tmp_path.iterdir()) == [path]
    path.unlink()
    assert level.points["Spawns/player_start"] == (-100, -44)
    assert level.bounds == Bounds(-160, -96, 160, 64)
    assert level.layers["Ground"].get_tile(row=4, column=0) == "1"
    assert sheet.animations == ("idle", "walk")
    assert [frame.anchor for frame in sheet.frames] == [(1, 2)] * 3
    assert sheet.frames[2].to_pillow().getpixel((0, 0)) == (0, 0, 255, 255)
    with pytest.raises(KeyError):
        sheet.animation("missing")
    with pytest.raises(AttributeError):
        sheet._frames = {}  # type: ignore[misc]
    first, second = sheet.animation(), sheet.animation()
    first.move(9)
    assert len(first._commands) == len(second._commands) + 1

    stage = Stage()
    for layer in level.layers.values():
        stage.add(layer)
    hero = Sprite(sheet.frames[0])
    hero.position = level.points["Spawns/player_start"]
    stage.add(hero)
    stage._state, stage._last_wall = "running", 0.0
    try:
        action = hero.act(sheet.animation("walk"))
        ticks(stage, 1)
        assert hero.image is sheet.frames[2]
        ticks(stage, 5)
        assert hero.image is sheet.frames[0]
        ticks(stage, 12)
        assert hero.image is sheet.frames[2] and not action.done
        ticks(stage, 7)
        assert action.done
    finally:
        close(stage)


def test_game_zip_selects_export_names(tmp_path: Path) -> None:
    path = game_archive(tmp_path / "game.zip", multiple=True)
    with pytest.raises(AssetError, match="available: jungle, second"):
        TiledMap(path)
    with pytest.raises(AssetError, match="available: hero, friend"):
        AnimationSheet(path)
    assert TiledMap(path, map="second").bounds == TiledMap(path, map="jungle").bounds
    assert AnimationSheet(path, sprite="friend", anchor=(0, 0)).frames[0].anchor == (0, 0)
    with pytest.raises(AssetError, match="available"):
        AnimationSheet(path, sprite="absent")


def test_neutral_sheet_loads_loose_files_and_validates_digest(tmp_path: Path) -> None:
    png, metadata = neutral_sheet()
    image = tmp_path / "hero.png"
    image.write_bytes(png)
    (tmp_path / "hero.json").write_text(json.dumps(metadata))
    assert AnimationSheet(image).frames[0].anchor == (1, 2)
    path = tmp_path / "custom.json"
    path.write_text(json.dumps(metadata))
    assert AnimationSheet(image, metadata=path, anchor=(3, 4)).frames[0].anchor == (3, 4)
    metadata["atlas_sha256"] = "0" * 64
    path.write_text(json.dumps(metadata))
    with pytest.raises(AssetError, match="SHA-256"):
        AnimationSheet(image, metadata=path)


@pytest.mark.parametrize("problem", ["rect", "duplicate", "frame", "duration", "clip"])
def test_neutral_sheet_rejects_invalid_metadata(tmp_path: Path, problem: str) -> None:
    png, metadata = neutral_sheet()
    frames = cast(list[dict[str, object]], metadata["frames"])
    clips = cast(list[dict[str, object]], metadata["animations"])
    steps = cast(list[dict[str, object]], clips[1]["steps"])
    if problem == "rect":
        frames[0]["rect"] = [6, 0, 2, 2]
    elif problem == "duplicate":
        frames[1]["rect"] = frames[0]["rect"]
    elif problem == "frame":
        steps[0]["frame"] = 3
    elif problem == "duration":
        steps[0]["duration_ms"] = 0
    else:
        clips[1]["name"] = clips[0]["name"]
    with ZipFile(tmp_path / "bad.zip", "w") as archive:
        archive.writestr("assets/sprites/hero.png", png)
        archive.writestr("assets/sprites/hero.json", json.dumps(metadata))
    with pytest.raises(AssetError):
        AnimationSheet(tmp_path / "bad.zip")


@pytest.mark.parametrize("entry", ["../outside", "/outside", "assets/maps/JUNGLE.tmj", "link"])
def test_game_zip_rejects_unsafe_and_duplicate_entries(tmp_path: Path, entry: str) -> None:
    path = game_archive(tmp_path / "game.zip")
    with ZipFile(path, "a") as archive:
        info = ZipInfo(entry)
        if entry == "link":
            info.create_system = 3
            info.external_attr = 0o120777 << 16
        archive.writestr(info, "bad")
    with pytest.raises(AssetError, match="Unsafe|relative local|Duplicate"):
        TiledMap(path)
    with pytest.raises(AssetError):
        AnimationSheet(path)


def test_game_zip_resolves_nested_tiles_and_rejects_escapes(tmp_path: Path) -> None:
    data = _document(ART / "jungle.tmj")
    tileset = cast(list[dict[str, object]], data["tilesets"])[0]
    data["tilesets"] = [{"firstgid": tileset["firstgid"], "source": "../tiles/ground.tsj"}]
    path = tmp_path / "game.zip"
    for image in ("ground.png", "../../../ground.png"):
        tileset["image"] = image
        with ZipFile(path, "w") as archive:
            archive.writestr("assets/maps/jungle.tmj", json.dumps(data))
            archive.writestr("assets/tiles/ground.tsj", json.dumps(tileset))
            archive.write(ART / "ground.png", "assets/tiles/ground.png")
        if image.startswith("../../../"):
            with pytest.raises(AssetError, match="escapes the game ZIP"):
                TiledMap(path)
        else:
            assert TiledMap(path).layers["Ground"].get_tile(row=4, column=0) == "1"


def test_game_zip_limits_and_missing_or_corrupt_sources(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "bad.zip"
    path.write_bytes(b"not a ZIP")
    with pytest.raises(AssetError, match="Cannot read game ZIP"):
        TiledMap(path)
    png, _ = neutral_sheet()
    with ZipFile(path, "w") as archive:
        archive.writestr("assets/sprites/hero.png", png)
    with pytest.raises(AssetError, match="missing referenced asset hero.json"):
        AnimationSheet(path)
    monkeypatch.setattr("plocks._asset_files._MAX_ARCHIVE_BYTES", 1)
    with pytest.raises(AssetError, match="archive limits"):
        AnimationSheet(path)


def test_real_pixelorama_tag_timing_and_immutable_pixels(tmp_path: Path) -> None:
    assets = game(tmp_path)
    sheet = PixeloramaSheet(assets / "hero.png", anchor=(3, 7))
    assert sheet.animations == ("walk",) and sheet.durations == (0.1, 0.2, 0.1)
    assert [frame.anchor for frame in sheet.frames] == [(3, 7)] * 3
    assert [
        cast(tuple[int, ...], frame.to_pillow().getpixel((0, 0)))[:3] for frame in sheet.frames
    ] == [
        (255, 0, 0),
        (0, 255, 0),
        (0, 0, 255),
    ]
    original = sheet.frames[0].to_pillow().tobytes()
    PillowImage.new("RGBA", (96, 40), "black").save(assets / "hero.png")
    assert sheet.frames[0].to_pillow().tobytes() == original
    returned = sheet.frames[0].to_pillow()
    returned.putpixel((0, 0), (1, 2, 3, 4))
    assert sheet.frames[0].to_pillow().tobytes() == original
    with pytest.raises(KeyError):
        sheet.animation("absent")
    with pytest.raises(AttributeError):
        sheet._durations = (1,)  # type: ignore[misc]


def test_variable_image_frames_final_hold_and_conflict() -> None:
    sheet = PixeloramaSheet(ART / "hero.png")
    stage = Stage()
    one, two = Sprite(sheet.frames[0]), Sprite(sheet.frames[0])
    stage.add(one)
    stage.add(two)
    stage._state, stage._last_wall = "running", 0.0
    recipe = sheet.animation("walk")
    first, second = one.act(recipe), two.act(recipe)
    recipe.move(900)
    ticks(stage, 6)
    assert one.image is sheet.frames[1] and two.image is sheet.frames[1]
    one.image = sheet.frames[0]
    assert first.cancelled
    ticks(stage, 12)
    assert two.image is sheet.frames[2] and not second.done
    ticks(stage, 7)
    assert second.done and two.image is sheet.frames[2] and two.x == 0
    close(stage)


def test_fractional_duration_repeats_and_freeze() -> None:
    sheet = PixeloramaSheet(ART / "hero.png")
    stage = Stage()
    actor = Sprite(sheet.frames[0])
    stage.add(actor)
    stage._state, stage._last_wall = "running", 0.0
    recipe = actor.repeat(10).images(sheet.frames[:2], durations=(0.0125, 0.0375)).move(7)
    action = actor.act(recipe)
    ticks(stage, 31)
    assert action.done and actor.x == 70
    loop = actor.act(sheet.animation().repeat())
    ticks(stage, 8)
    before = actor.image
    stage.pause()
    ticks(stage, 10)
    assert actor.image is before
    stage.resume()
    ticks(stage, 1)
    loop.cancel()
    frozen = actor.image
    ticks(stage, 10)
    assert actor.image is frozen
    close(stage)


@pytest.mark.parametrize("durations", [(0.1,), (0.1, 0), (0.1, -1), (0.1, float("inf"))])
def test_invalid_variable_timing_is_rejected(durations: tuple[float, ...]) -> None:
    sheet = PixeloramaSheet(ART / "hero.png")
    actor = Sprite(sheet.frames[0])
    with pytest.raises(ValueError):
        actor.images(sheet.frames[:2], durations=durations)


@pytest.mark.parametrize(
    "field,value",
    [("direction", "1"), ("split_layers", "true"), ("resize", "200"), ("orientation", "2")],
)
def test_pixelorama_unsupported_presets_fail(tmp_path: Path, field: str, value: str) -> None:
    assets = game(tmp_path)
    data = _document(assets / "hero.json")
    cast(dict[str, object], data["export_profile"])[field] = value
    save(assets / "hero.json", data)
    with pytest.raises(AssetError, match=field if field != "orientation" else "Rows or Columns"):
        PixeloramaSheet(assets / "hero.png")


def test_actual_tiled_marker_and_matrix_mutation() -> None:
    imported = TiledMap(ART / "jungle.tmj", x=-160, y=64)
    assert imported.points["Spawns/player_start"] == (-100, -44)
    ground = imported.layers["Ground"]
    assert ground.get_tile(row=4, column=0) == "1"
    assert imported.bounds == Bounds(-160, -96, 160, 64)
    grid = TileMap(
        [["ground", None]], {"ground": ART / "ground.png"}, tile_size=(32, 32), solid={"ground"}
    )
    grid.set_cell(row=0, column=1, tile="ground")
    assert grid.cells == (("ground", "ground"),)
    with pytest.raises(ValueError):
        grid.parallax = (0.5, 1)
    assert grid.parallax == (1, 1)
    with pytest.raises(TypeError):
        imported.layers["other"] = ground  # type: ignore[index]
    assert not imported.tile_names


def test_tiled_authored_names_preserve_palette_keys_and_flips(tmp_path: Path) -> None:
    assets = game(tmp_path)
    path = assets / "jungle.tmj"
    data = _document(path)
    atlas = cast(list[dict[str, object]], data["tilesets"])[0]
    data["tilesets"] = [
        {
            **atlas,
            "firstgid": gid,
            "tiles": [{"id": 0, "properties": [{"name": "name", "type": "string", "value": name}]}],
        }
        for gid, name in ((1, "Café floor"), (7, "Wall"), (12, "Wall"))
    ] + [{**atlas, "firstgid": 20}]
    layers = cast(list[dict[str, object]], data["layers"])
    cast(list[int], layers[0]["data"])[40] = 0x80000001
    save(path, data)
    archive_path = tmp_path / "world.zip"
    with ZipFile(archive_path, "w") as archive:
        archive.write(path, "assets/maps/jungle.tmj")
        archive.write(assets / "ground.png", "assets/maps/ground.png")
    for source in (path, archive_path):
        level = TiledMap(source)
        ground = level.layers["Ground"]
        flipped = str(0x80000001)
        assert ground.get_tile(row=4, column=0) == flipped
        assert level.tile_names == {
            "1": "Café floor",
            "7": "Wall",
            "12": "Wall",
            flipped: "Café floor",
        }
        assert set(ground.palette) == {"1", "7", "12", "20", flipped}
        assert level.tile_key("Café floor") == "1"
        assert level.tile_keys("Wall") == ("7", "12")
        assert level.tile_keys("Missing") == ()
        with pytest.raises(KeyError, match="Multiple tiles named"):
            level.tile_key("Wall")
        with pytest.raises(KeyError, match="No tile named"):
            level.tile_key("Missing")
        with pytest.raises(TypeError):
            level.tile_names["1"] = "Renamed"  # type: ignore[index]
        with pytest.raises(KeyError, match="Multiple tiles named"):
            level.update_tile("Wall", layer="Ground", collision="solid")
        before = tuple(layer.solid for key, layer in level.layers.items() if key != "Ground")
        level.update_tile(
            "Café floor",
            layer="Ground",
            collision="solid",
            body_group="ice",
            contact_with={"*": Contact(friction=0.1)},
            collides_with=(name for name in ["player"]),
        )
        assert {"1", flipped} <= ground.solid
        assert ground.body_groups["1"] == ground.body_groups[flipped] == "ice"
        assert (
            ground.contact_with["1"] == ground.contact_with[flipped] == {"*": Contact(friction=0.1)}
        )
        assert ground.collides_with["1"] == ground.collides_with[flipped] == {"player"}
        assert (
            tuple(layer.solid for key, layer in level.layers.items() if key != "Ground") == before
        )
        ground.set_cell(row=4, column=0, tile=level.tile_key("Café floor"))
        assert ground.get_tile(row=4, column=0) == "1"


@pytest.mark.parametrize("problem", ["type", "value", "blank", "duplicate"])
def test_tiled_rejects_invalid_tile_names(tmp_path: Path, problem: str) -> None:
    path = game(tmp_path) / "jungle.tmj"
    data = _document(path)
    atlas = cast(list[dict[str, object]], data["tilesets"])[0]
    prop: dict[str, object] = {"name": "name", "type": "string", "value": "Ground"}
    if problem == "type":
        prop["type"] = "int"
    elif problem == "value":
        prop["value"] = 1
    elif problem == "blank":
        prop["value"] = " "
    atlas["tiles"] = [{"id": 0, "properties": [prop, prop] if problem == "duplicate" else [prop]}]
    save(path, data)
    with pytest.raises(AssetError, match="name must be"):
        TiledMap(path)


@pytest.mark.parametrize("compression", ["", "zlib", "gzip"])
def test_tiled_encoded_data_matches_integer_array(tmp_path: Path, compression: str) -> None:
    assets = game(tmp_path)
    path = assets / "jungle.tmj"
    data = _document(path)
    layer = cast(list[dict[str, object]], data["layers"])[0]
    values = cast(list[int], layer["data"])
    raw = struct.pack(f"<{len(values)}I", *values)
    packed = (
        zlib.compress(raw)
        if compression == "zlib"
        else gzip.compress(raw)
        if compression == "gzip"
        else raw
    )
    layer.update(data=base64.b64encode(packed).decode(), encoding="base64", compression=compression)
    save(path, data)
    result = TiledMap(path)
    assert result.layers["Ground"].cells[-1] == ("1",) * 10
    layer["data"] = base64.b64encode(packed + b"trailing").decode()
    save(path, data)
    with pytest.raises(AssetError):
        TiledMap(path)


def test_all_eight_transforms_match_real_tiled_reference() -> None:
    level = TiledMap(FIXTURES / "editors/flips.tmj")
    stage = Stage(128, 16)
    stage.camera = (64, -8)
    target = pygame.Surface((128, 16), pygame.SRCALPHA)
    _tiles(stage, target, level.layers["Tiles"])
    reference = PillowImage.open(FIXTURES / "editors/flips-reference.png").convert("RGBA")
    for column in range(8):
        for x, y in [(2, 2), (13, 2), (2, 13), (13, 13)]:
            assert tuple(target.get_at((column * 16 + x, y))) == reference.getpixel(
                (column * 16 + x, y)
            )


def test_nested_layers_markers_opacity_parallax_and_solids(tmp_path: Path) -> None:
    assets = game(tmp_path)
    path = assets / "jungle.tmj"
    data = _document(path)
    tile, objects = cast(list[dict[str, object]], data["layers"])
    tile.update(offsetx=3, offsety=4, opacity=0.5, parallaxx=0.5)
    cast(list[dict[str, object]], objects["objects"]).append(
        {"name": "zone", "x": 0, "y": 10, "width": 20, "height": 30}
    )
    data["layers"] = [
        {
            "name": "World",
            "type": "group",
            "offsetx": 10,
            "offsety": 20,
            "opacity": 0.5,
            "parallaxx": 0.5,
            "layers": [tile, objects],
        }
    ]
    save(path, data)
    level = TiledMap(path, x=-100, y=100, layer=4)
    ground = level.layers["World/Ground"]
    assert ground.position == (-87, 76) and ground.opacity == 0.25 and ground.parallax == (0.25, 1)
    assert ground.layer == 4 and level.regions["World/Spawns/zone"] == Bounds(-90, 40, -70, 70)
    assert level.points["World/Spawns/player_start"] == (-30, -28)
    tile["properties"] = [{"name": "solid", "type": "bool", "value": True}]
    save(path, data)
    with pytest.raises(AssetError, match="solid maps"):
        TiledMap(path)


def test_opacity_parallax_culling_and_original_pixels() -> None:
    image = Image(FIXTURES / "editors/corners.png")
    grid = TileMap(["x"], {"x": image}, tile_size=(16, 16), parallax=(0, 0), opacity=0.5)
    stage = Stage(64, 32)
    stage.camera = (100, 100)
    target = pygame.Surface((64, 32))
    target.fill("black")
    _tiles(stage, target, grid)
    pixel = target.get_at((34, 18))
    assert abs(pixel.r - 128) <= 1 and pixel.g == 0 and pixel.b == 0
    assert image.to_pillow().getpixel((2, 2)) == (255, 0, 0, 255)
    assert grid.bounds == Bounds(0, -16, 16, 0)


def test_solid_tile_override_uses_existing_physics(tmp_path: Path) -> None:
    assets = game(tmp_path)
    path = assets / "jungle.tmj"
    data = _document(path)
    layer = cast(list[dict[str, object]], data["layers"])[0]
    layer["properties"] = [{"name": "solid", "type": "bool", "value": True}]
    save(path, data)
    world = TiledMap(path, x=-160, y=64)
    stage = Stage(physics=True)
    stage.add(world.layers["Ground"])
    actor = Sprite(ART / "hero.png", x=-100, y=20)
    stage.add(actor)
    stage._state, stage._last_wall = "running", 0.0
    ticks(stage, 120)
    assert actor.body.grounded and actor.y == pytest.approx(-44, abs=0.3)
    close(stage)


@pytest.mark.parametrize(
    "change", ["infinite", "orientation", "image layer", "unknown GID", "duplicate name"]
)
def test_unsupported_tiled_features_fail_clearly(tmp_path: Path, change: str) -> None:
    assets = game(tmp_path)
    path = assets / "jungle.tmj"
    data = _document(path)
    layers = cast(list[dict[str, object]], data["layers"])
    if change == "infinite":
        data["infinite"] = True
    elif change == "orientation":
        data["orientation"] = "isometric"
    elif change == "image layer":
        layers.append({"type": "imagelayer", "name": "Photo"})
    elif change == "unknown GID":
        cast(list[int], layers[0]["data"])[0] = 99
    else:
        layers.append(layers[0].copy())
    save(path, data)
    with pytest.raises(AssetError):
        TiledMap(path)


def test_duplicate_json_keys_fail(tmp_path: Path) -> None:
    path = tmp_path / "bad.tmj"
    path.write_text('{"width":1,"width":2}')
    with pytest.raises(AssetError, match="Duplicate JSON key"):
        TiledMap(path)


def test_real_pixelorama_vertical_multirow_export() -> None:
    horizontal = PixeloramaSheet(ART / "hero.png")
    vertical = PixeloramaSheet(FIXTURES / "editors/hero_vertical.png")
    assert vertical.durations == horizontal.durations
    assert [c.to_pillow().tobytes() for c in vertical.frames] == [
        c.to_pillow().tobytes() for c in horizontal.frames
    ]
    first, second = vertical.animation(), vertical.animation()
    first.move(9)
    assert len(first._commands) == len(second._commands) + 1


@pytest.mark.parametrize("problem", ["duplicate", "outside", "incomplete", "fps", "size"])
def test_pixelorama_mismatched_metadata_fails(tmp_path: Path, problem: str) -> None:
    assets = game(tmp_path)
    data = _document(assets / "hero.json")
    if problem == "duplicate":
        data["tags"] = [{"name": "walk", "from": 1, "to": 3}] * 2
    elif problem == "outside":
        data["tags"] = [{"name": "bad", "from": 1, "to": 4}]
    elif problem == "incomplete":
        cast(dict[str, object], data["export_profile"])["number_of_frames"] = "2"
    elif problem == "fps":
        data["fps"] = 0
    else:
        data["size_x"] = 31
    save(assets / "hero.json", data)
    with pytest.raises(AssetError):
        PixeloramaSheet(assets / "hero.png")


def test_new_tiled_map_uses_its_own_tiles_and_physics_after_previous_map_is_removed(
    tmp_path: Path,
) -> None:
    """Editing/removing one imported level cannot erase the next level's tile or collider."""
    assets = game(tmp_path)
    path = assets / "jungle.tmj"
    data = _document(path)
    layer = cast(list[dict[str, object]], data["layers"])[0]
    layer["properties"] = [{"name": "solid", "type": "bool", "value": True}]
    save(path, data)
    old = TiledMap(path, x=-160, y=64).layers["Ground"]
    stage = Stage(width=320, height=320, physics=True)
    stage.add(old)
    try:
        assert old.get_tile(row=4, column=0) == "1"
        old.set_cell(row=4, column=0, tile=None)
        stage.remove(old)
        new = TiledMap(path, x=-160, y=64).layers["Ground"]
        stage.add(new)
        assert new is not old and new.get_tile(row=4, column=0) == "1"
        target = pygame.Surface((320, 320), pygame.SRCALPHA)
        _tiles(stage, target, new)
        assert tuple(target.get_at((16, 240))) == new.palette["1"].to_pillow().getpixel((16, 16))
        hit = stage.physics.raycast(start=(-144, -50), end=(-144, -90))
        assert hit is not None and hit.target is new and hit.cell == (4, 0)
        assert len(stage.physics._terrain) == 1 and stage.physics._terrain[0].tilemap is new
    finally:
        close(stage)


def test_tiled_body_group_survives_flipped_gid(tmp_path: Path) -> None:
    assets = game(tmp_path)
    path = assets / "jungle.tmj"
    data = _document(path)
    tileset = cast(list[dict[str, object]], data["tilesets"])[0]
    tileset["tiles"] = [
        {
            "id": 0,
            "properties": [
                {"name": "solid", "type": "bool", "value": True},
                {"name": "body_group", "type": "string", "value": "ice"},
            ],
        }
    ]
    layers = cast(list[dict[str, object]], data["layers"])
    cast(list[int], layers[0]["data"])[40] = 0x80000001
    save(path, data)
    world = TiledMap(path).layers["Ground"]
    assert world.body_groups["1"] == world.body_groups[str(0x80000001)] == "ice"
    stage = Stage()
    stage.add(world)
    try:
        position = world.cell_center(row=4, column=0)
        hit = stage.physics.raycast((position[0], position[1] + 32), position)
        assert hit is not None and hit.body_group == "ice"
    finally:
        close(stage)
