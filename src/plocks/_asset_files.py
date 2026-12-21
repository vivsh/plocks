"""Operation-local file access for loose artwork and portable game ZIPs."""

from __future__ import annotations

import posixpath
import zlib
from collections.abc import Generator
from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO
from pathlib import Path, PurePosixPath, PureWindowsPath
from stat import S_ISLNK
from urllib.parse import urlsplit
from zipfile import ZIP_DEFLATED, ZIP_STORED, BadZipFile, ZipFile
from zipfile import Path as ZipPath

from PIL import Image as PillowImage

from .errors import AssetError
from .imaging import Image, _open_image

type AssetPath = Path | ZipPath

_MAX_ARCHIVE_BYTES = 256 * 1024**2
_MAX_ARCHIVE_ENTRIES = 12_000


def _relative_name(text: str) -> Path:
    target = Path(text)
    if (
        not text
        or not text.strip()
        or (
            target.is_absolute()
            or PureWindowsPath(text).drive
            or urlsplit(text).scheme
            or "\\" in text
            or "\x00" in text
        )
    ):
        raise AssetError(f"Use a relative local asset reference: {text!r}")
    return target


def _validate_archive(archive: ZipFile) -> None:
    entries = archive.infolist()
    if (
        len(entries) > _MAX_ARCHIVE_ENTRIES
        or sum(e.file_size for e in entries) > _MAX_ARCHIVE_BYTES
    ):
        raise AssetError("Game ZIP exceeds the artwork archive limits")
    names: set[str] = set()
    for entry in entries:
        name = entry.filename.removesuffix("/")
        _relative_name(name)
        if (
            name != posixpath.normpath(name)
            or name in {".", ".."}
            or name.startswith("../")
            or entry.orig_filename != entry.filename
            or S_ISLNK(entry.external_attr >> 16)
        ):
            raise AssetError(f"Unsafe game ZIP entry: {entry.filename!r}")
        if name.casefold() in names:
            raise AssetError(f"Duplicate game ZIP entry: {entry.filename!r}")
        names.add(name.casefold())
        if entry.flag_bits & 1 or entry.compress_type not in {ZIP_STORED, ZIP_DEFLATED}:
            raise AssetError(f"Unsupported compression or encryption: {entry.filename!r}")


@contextmanager
def _pack_paths(path: Path) -> Generator[tuple[AssetPath, tuple[PurePosixPath, ...]]]:
    """Validate a pack and enumerate its files while its source is open."""
    try:
        if path.is_symlink() or path.is_junction():
            raise AssetError(f"Unsafe artwork source: {path}")
        if path.is_dir():
            entries: list[PurePosixPath] = []
            names: set[str] = set()
            total = 0
            for count, member in enumerate(path.rglob("*"), 1):
                relative = PurePosixPath(member.relative_to(path).as_posix())
                _relative_name(relative.as_posix())
                if member.is_symlink() or member.is_junction():
                    raise AssetError(f"Unsafe artwork reference: {member}")
                key = relative.as_posix().casefold()
                if key in names:
                    raise AssetError(f"Duplicate artwork entry: {relative}")
                names.add(key)
                if member.is_file():
                    total += member.stat().st_size
                    entries.append(relative)
                elif not member.is_dir():
                    raise AssetError(f"Unsupported artwork entry: {member}")
                if count > _MAX_ARCHIVE_ENTRIES or total > _MAX_ARCHIVE_BYTES:
                    raise AssetError("Artwork directory exceeds the artwork archive limits")
            yield path, tuple(entries)
        else:
            if path.suffix.lower() != ".zip":
                raise AssetError("Use a game artwork ZIP or unpacked directory")
            if path.stat().st_size > _MAX_ARCHIVE_BYTES + 16 * 1024**2:
                raise AssetError("Game ZIP exceeds the artwork archive limits")
            with ZipFile(path) as archive:
                _validate_archive(archive)
                members = tuple(
                    PurePosixPath(entry.filename)
                    for entry in archive.infolist()
                    if not entry.is_dir()
                )
                yield ZipPath(archive), members
    except (OSError, BadZipFile, EOFError, NotImplementedError, zlib.error) as error:
        label = "game ZIP" if path.suffix.lower() == ".zip" else "artwork directory"
        raise AssetError(f"Cannot read {label} {path}: {error}") from error


def _candidates(
    members: tuple[PurePosixPath, ...], directory: str, suffix: str
) -> tuple[PurePosixPath, ...]:
    folder = PurePosixPath(directory)
    return tuple(
        member for member in members if member.parent == folder and member.suffix == suffix
    )


@contextmanager
def _asset_path(path: Path, directory: str, suffix: str, name: str | None) -> Generator[AssetPath]:
    """Select a single exported asset; close any ZIP before the load returns."""
    if not path.is_dir() and path.suffix.lower() != ".zip":
        if name is not None:
            raise AssetError("An asset name is only needed when loading a game ZIP or directory")
        yield path
        return
    with _pack_paths(path) as (root, members):
        candidates = _candidates(members, directory, suffix)
        selected = [member for member in candidates if name is None or member.stem == name]
        if len(selected) != 1:
            available = ", ".join(member.stem for member in candidates) or "none"
            raise AssetError(f"Select one {suffix} asset by export name; available: {available}")
        yield root / selected[0].as_posix()


def _reference(source: AssetPath, text: str, *, root: Path | None = None) -> AssetPath:
    """Resolve relative references inside a ZIP or through ordinary local files."""
    try:
        target = _relative_name(text)
    except AssetError as error:
        raise AssetError(f"{source}: {error}") from error
    if isinstance(source, ZipPath):
        member = posixpath.normpath(posixpath.join(posixpath.dirname(source.at), text))
        if member == ".." or member.startswith("../"):
            raise AssetError(f"{source}: asset reference escapes the game ZIP: {text}")
        destination = ZipPath(source.root, member)
        if not destination.is_file():
            raise AssetError(f"{source}: missing referenced asset {text}")
        return destination
    current = source.parent.resolve()
    for part in target.parts:
        current = current / part
        if current.is_symlink() or current.is_junction():
            raise AssetError(f"{source}: selected symlinks/junctions are not portable: {text}")
    resolved = current.resolve()
    if root is not None and not resolved.is_relative_to(root.resolve()):
        raise AssetError(f"{source}: asset reference escapes the project: {text}")
    if not resolved.is_file():
        raise AssetError(f"{source}: missing referenced asset {text}")
    return resolved


def _asset_image(path: AssetPath, *, digest: str | None = None, format: str | None = None) -> Image:
    if isinstance(path, Path) and digest is None and format is None:
        return Image(path)
    try:
        encoded = path.read_bytes()
        if digest is not None and sha256(encoded).hexdigest() != digest:
            raise AssetError(f"Atlas SHA-256 does not match the animation metadata: {path}")
        with _open_image(BytesIO(encoded), str(path)) as image:
            if format is not None and image.format != format:
                raise AssetError(f"Expected {format} image: {path}")
            if isinstance(path, ZipPath) and image.width * image.height * 4 > _MAX_ARCHIVE_BYTES:
                raise AssetError(f"Decoded artwork exceeds the game ZIP size limit: {path}")
            return Image(image)
    except (OSError, ValueError, PillowImage.DecompressionBombError) as error:
        raise AssetError(f"Cannot read image {path}: {error}") from error
