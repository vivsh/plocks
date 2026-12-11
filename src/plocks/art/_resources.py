"""Load a packaged picture on demand."""

from importlib.resources import as_file, files

from ..imaging import Image


def _load(*path: str) -> Image:
    with as_file(files("plocks").joinpath(*path)) as picture:
        return Image(picture)
