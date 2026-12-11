"""Find and copy the standalone example scripts."""

from __future__ import annotations

import shutil
from importlib.resources import as_file, files
from importlib.resources.abc import Traversable
from pathlib import Path


def _catalog() -> Traversable:
    packaged = files("plocks").joinpath("_example_sources")
    if packaged.is_dir():
        return packaged
    # Editable installs use the same examples directory as the source archive.
    root = Path(__file__).resolve().parents[2]
    if (root / "pyproject.toml").is_file() and (root / "examples").is_dir():
        return root / "examples"
    raise ValueError("The Plocks example collection could not be found")


def _names() -> tuple[str, ...]:
    return tuple(
        sorted(
            item.name.removesuffix(".py")
            for item in _catalog().iterdir()
            if item.is_file() and item.name.endswith(".py") and not item.name.startswith("_")
        )
    )


def _example(name: str) -> Traversable:
    names = _names()
    if name not in names:
        raise ValueError(f"Unknown example {name!r}. Available: {', '.join(names)}")
    return _catalog().joinpath(f"{name}.py")


def _copy(name: str, destination: Path) -> Path:
    """Put one self-contained example in a new folder as main.py."""
    target = destination.absolute()
    with as_file(_example(name)) as source:
        target.mkdir(parents=True, exist_ok=False)
        try:
            shutil.copyfile(source, target / "main.py")
        except BaseException as error:
            try:
                shutil.rmtree(target)
            except OSError as cleanup:
                error.add_note(f"Could not remove the partial example at {target}: {cleanup}")
            raise
    return target
