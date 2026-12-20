"""Immutable material rules for contacts between named physical bodies."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from warnings import warn

from .geometry import Point, _number, _point


@dataclass(frozen=True, slots=True)
class Contact:
    """Surface interaction values; omitted properties inherit less-specific rules.

    Friction is nonnegative, bounce ranges from zero to one, and drag is
    per-axis deceleration in pixels/second squared during physical contact.
    """

    friction: float | None = None
    bounce: float | None = None
    drag: Point | None = None

    def __post_init__(self) -> None:
        if self.friction is None and self.bounce is None and self.drag is None:
            raise ValueError("Contact requires friction, bounce or drag")
        if self.friction is not None:
            object.__setattr__(self, "friction", _number(self.friction, "friction", minimum=0))
        if self.bounce is not None:
            bounce = _number(self.bounce, "bounce", minimum=0)
            if bounce > 1:
                raise ValueError("bounce must be at most 1")
            object.__setattr__(self, "bounce", bounce)
        if self.drag is not None:
            x, y = _point(self.drag, "drag")
            if x < 0 or y < 0:
                raise ValueError("Drag must be nonnegative")
            object.__setattr__(self, "drag", (x, y))


def _named_group(name: str) -> str:
    from ._combat import _group

    if _group(name) == "*":
        raise ValueError("'*' is reserved for contact wildcards")
    return name


def _actor_group(body_group: str | None, collision_group: str | None) -> str:
    from ._combat import _group

    if collision_group is not None:
        if body_group is not None:
            raise TypeError("Choose body_group instead of collision_group")
        warn("collision_group= is deprecated; use body_group=", DeprecationWarning, stacklevel=3)
        return _group(collision_group)
    return "default" if body_group is None else _named_group(body_group)


def _contact_map(rules: Mapping[str, Contact] | None) -> Mapping[str, Contact]:
    """Validate and snapshot local rules, sharing immutable definitions."""
    from ._combat import _group

    result: dict[str, Contact] = {}
    if rules is not None:
        if not isinstance(rules, Mapping):
            raise TypeError("contact_with must map group names to Contact definitions")
        for group, rule in rules.items():
            if not isinstance(rule, Contact):
                raise TypeError("contact_with values must be Contact definitions")
            result[_group(group)] = rule
    return MappingProxyType(result)


def _contact_key(first: str, second: str) -> tuple[str, str]:
    from ._combat import _group

    return _ordered_pair(_group(first), _group(second))


def _ordered_pair(a: str, b: str) -> tuple[str, str]:
    return (a, b) if a <= b else (b, a)


def _resolve_contact(
    shared: Mapping[tuple[str, str], Contact],
    first: str,
    second: str,
    a: Mapping[str, Contact],
    b: Mapping[str, Contact],
) -> tuple[float | None, float | None, Point | None]:
    """Resolve each material property from the highest applicable rule level."""
    if not shared and not a and not b:
        return None, None, None

    friction: float | None = None
    bounce: float | None = None
    drag: Point | None = None
    levels = (
        (shared.get(_ordered_pair(first, second)) if "*" not in (first, second) else None,),
        (a.get(second) if second != "*" else None, b.get(first) if first != "*" else None),
        (
            shared.get(_ordered_pair(first, "*")) if first != "*" else None,
            shared.get(_ordered_pair(second, "*")) if second != "*" else None,
        ),
        (a.get("*"), b.get("*")),
        (shared.get(("*", "*")),),
    )
    for level in levels:
        local_friction: float | None = None
        local_bounce: float | None = None
        local_drag: Point | None = None
        for rule in level:
            if rule is None:
                continue
            if friction is None and rule.friction is not None:
                local_friction = (
                    rule.friction if local_friction is None else min(local_friction, rule.friction)
                )
            if bounce is None and rule.bounce is not None:
                local_bounce = (
                    rule.bounce if local_bounce is None else max(local_bounce, rule.bounce)
                )
            if drag is None and rule.drag is not None:
                local_drag = (
                    rule.drag
                    if local_drag is None
                    else (max(local_drag[0], rule.drag[0]), max(local_drag[1], rule.drag[1]))
                )
        if friction is None:
            friction = local_friction
        if bounce is None:
            bounce = local_bounce
        if drag is None:
            drag = local_drag
        if friction is not None and bounce is not None and drag is not None:
            break
    return friction, bounce, drag
