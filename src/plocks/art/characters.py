"""Built-in characters for Plocks games."""

from typing import Literal, cast, get_args

from ..imaging import Anchor, Image
from ._resources import _load

__all__ = (  # noqa: RUF022 -- gallery order puts starter pictures first
    "dinosaur",
    "bird",
    "frog",
    "explorer",
    "robot",
    "slime",
    "rabbit",
    "fox",
    "crab",
    "raccoon",
    "ghost",
    "turtle",
    "squirrel",
    "bear",
    "duck",
    "penguin",
    "dragon",
    "octopus",
    "owl",
    "axolotl",
    "cat",
    "puppy",
    "whale",
    "seal",
    "ladybug",
    "bee",
    "butterfly",
    "astronaut",
    "gardener",
    "chef",
    "wizard",
    "knight",
    "pirate",
    "firefighter",
    "alien",
    "yeti",
    "mummy",
    "pumpkin_monster",
    "walking_cactus",
    "snail",
    "cloud_creature",
    "shark",
)


_Pose = Literal["idle", "ready", "move", "jump", "celebrate", "surprised", "tired", "sleep"]
_POSES = cast(tuple[_Pose, ...], get_args(_Pose))
_STILL_CHARACTERS = ("cloud_creature", "ghost", "mummy", "robot")


def _character(name: str, pose: _Pose) -> Image:
    if pose not in _POSES:
        raise ValueError(f"Choose a pose from {', '.join(_POSES)}")
    if pose == "idle":
        picture = _load("art", "_pictures", "characters", f"{name}.png")
    else:
        picture = _load("art", "_pictures", "characters", name, f"{pose}.png")
    return picture.with_anchor(Anchor.BOTTOM_CENTER)


def dinosaur(*, pose: _Pose = "idle") -> Image:
    """Load a dinosaur pose, anchored at the feet."""
    return _character("dinosaur", pose)


def bird(*, pose: _Pose = "idle") -> Image:
    """Load a bird pose, anchored at the feet."""
    return _character("bird", pose)


def frog(*, pose: _Pose = "idle") -> Image:
    """Load a frog pose, anchored at the feet."""
    return _character("frog", pose)


def explorer(*, pose: _Pose = "idle") -> Image:
    """Load an explorer pose, anchored at the feet."""
    return _character("explorer", pose)


def robot() -> Image:
    """Load the robot with a bottom-center anchor."""
    return _load("art", "_pictures", "characters", "robot.png").with_anchor(Anchor.BOTTOM_CENTER)


def slime(*, pose: _Pose = "idle") -> Image:
    """Load a slime pose, anchored at the feet."""
    return _character("slime", pose)


def rabbit(*, pose: _Pose = "idle") -> Image:
    """Load a rabbit pose, anchored at the feet."""
    return _character("rabbit", pose)


def fox(*, pose: _Pose = "idle") -> Image:
    """Load a fox pose, anchored at the feet."""
    return _character("fox", pose)


def crab(*, pose: _Pose = "idle") -> Image:
    """Load a crab pose, anchored at the feet."""
    return _character("crab", pose)


def raccoon(*, pose: _Pose = "idle") -> Image:
    """Load a raccoon pose, anchored at the feet."""
    return _character("raccoon", pose)


def ghost() -> Image:
    """Load the ghost with a bottom-center anchor."""
    return _load("art", "_pictures", "characters", "ghost.png").with_anchor(Anchor.BOTTOM_CENTER)


def turtle(*, pose: _Pose = "idle") -> Image:
    """Load a turtle pose, anchored at the feet."""
    return _character("turtle", pose)


def squirrel(*, pose: _Pose = "idle") -> Image:
    """Load a squirrel pose, anchored at the feet."""
    return _character("squirrel", pose)


def bear(*, pose: _Pose = "idle") -> Image:
    """Load a bear pose, anchored at the feet."""
    return _character("bear", pose)


def duck(*, pose: _Pose = "idle") -> Image:
    """Load a duck pose, anchored at the feet."""
    return _character("duck", pose)


def penguin(*, pose: _Pose = "idle") -> Image:
    """Load a penguin pose, anchored at the feet."""
    return _character("penguin", pose)


def dragon(*, pose: _Pose = "idle") -> Image:
    """Load a dragon pose, anchored at the feet."""
    return _character("dragon", pose)


def octopus(*, pose: _Pose = "idle") -> Image:
    """Load an octopus pose, anchored at the feet."""
    return _character("octopus", pose)


def owl(*, pose: _Pose = "idle") -> Image:
    """Load an owl pose, anchored at the feet."""
    return _character("owl", pose)


def axolotl(*, pose: _Pose = "idle") -> Image:
    """Load an axolotl pose, anchored at the feet."""
    return _character("axolotl", pose)


def cat(*, pose: _Pose = "idle") -> Image:
    """Load a cat pose, anchored at the feet."""
    return _character("cat", pose)


def puppy(*, pose: _Pose = "idle") -> Image:
    """Load a puppy pose, anchored at the feet."""
    return _character("puppy", pose)


def whale(*, pose: _Pose = "idle") -> Image:
    """Load a whale pose, anchored at the feet."""
    return _character("whale", pose)


def seal(*, pose: _Pose = "idle") -> Image:
    """Load a seal pose, anchored at the feet."""
    return _character("seal", pose)


def ladybug(*, pose: _Pose = "idle") -> Image:
    """Load a ladybug pose, anchored at the feet."""
    return _character("ladybug", pose)


def bee(*, pose: _Pose = "idle") -> Image:
    """Load a bee pose, anchored at the feet."""
    return _character("bee", pose)


def butterfly(*, pose: _Pose = "idle") -> Image:
    """Load a butterfly pose, anchored at the feet."""
    return _character("butterfly", pose)


def astronaut(*, pose: _Pose = "idle") -> Image:
    """Load an astronaut pose, anchored at the feet."""
    return _character("astronaut", pose)


def gardener(*, pose: _Pose = "idle") -> Image:
    """Load a gardener pose, anchored at the feet."""
    return _character("gardener", pose)


def chef(*, pose: _Pose = "idle") -> Image:
    """Load a chef pose, anchored at the feet."""
    return _character("chef", pose)


def wizard(*, pose: _Pose = "idle") -> Image:
    """Load a wizard pose, anchored at the feet."""
    return _character("wizard", pose)


def knight(*, pose: _Pose = "idle") -> Image:
    """Load a knight pose, anchored at the feet."""
    return _character("knight", pose)


def pirate(*, pose: _Pose = "idle") -> Image:
    """Load a pirate pose, anchored at the feet."""
    return _character("pirate", pose)


def firefighter(*, pose: _Pose = "idle") -> Image:
    """Load a firefighter pose, anchored at the feet."""
    return _character("firefighter", pose)


def alien(*, pose: _Pose = "idle") -> Image:
    """Load an alien pose, anchored at the feet."""
    return _character("alien", pose)


def yeti(*, pose: _Pose = "idle") -> Image:
    """Load a yeti pose, anchored at the feet."""
    return _character("yeti", pose)


def mummy() -> Image:
    """Load the mummy with a bottom-center anchor."""
    return _load("art", "_pictures", "characters", "mummy.png").with_anchor(Anchor.BOTTOM_CENTER)


def pumpkin_monster(*, pose: _Pose = "idle") -> Image:
    """Load a pumpkin monster pose, anchored at the feet."""
    return _character("pumpkin_monster", pose)


def walking_cactus(*, pose: _Pose = "idle") -> Image:
    """Load a walking cactus pose, anchored at the feet."""
    return _character("walking_cactus", pose)


def snail(*, pose: _Pose = "idle") -> Image:
    """Load a snail pose, anchored at the feet."""
    return _character("snail", pose)


def cloud_creature() -> Image:
    """Load the cloud creature with a bottom-center anchor."""
    return _load("art", "_pictures", "characters", "cloud_creature.png").with_anchor(
        Anchor.BOTTOM_CENTER
    )


def shark(*, pose: _Pose = "idle") -> Image:
    """Load a shark pose, anchored at the feet."""
    return _character("shark", pose)
