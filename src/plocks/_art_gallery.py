"""Browse and copy expressions for the images shipped with Plocks."""

from collections.abc import Callable
from typing import cast

import pygame

from .art import characters, items, scenery, tiles
from .art.characters import _POSES, _STILL_CHARACTERS, _character, _Pose
from .imaging import Image


def _gallery() -> None:
    collections = (characters, items, tiles, scenery)
    width, height = 760, 585
    try:
        pygame.display.init()
        pygame.font.init()
        screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Plocks Art Library")
        title = pygame.font.Font(None, 46)
        text = pygame.font.Font(None, 27)
        small = pygame.font.Font(None, 22)

        def label(
            value: str,
            position: tuple[int, int],
            font: pygame.font.Font = text,
            color: str = "#28415a",
        ) -> None:
            screen.blit(font.render(value, True, color), position)

        tabs = [pygame.Rect(24 + i * 182, 100, 166, 37) for i in range(len(collections))]
        previous = pygame.Rect(24, 477, 80, 30)
        following = pygame.Rect(150, 477, 80, 30)
        poses_button = pygame.Rect(252, 477, 168, 30)
        copy_button = pygame.Rect(590, 526, 146, 40)
        category = 0
        pose_character: str | None = None
        page = 0
        selected = 0
        page_size = 12
        while True:
            collection = collections[category]
            name = collection.__name__.rsplit(".", 1)[-1]
            page_count = (len(collection.__all__) + page_size - 1) // page_size
            start = page * page_size
            names: tuple[str, ...] = (
                _POSES if pose_character else collection.__all__[start : start + page_size]
            )
            pictures: list[pygame.Surface] = []
            for image_name in names:
                if pose_character is None:
                    picture = cast(Callable[[], Image], getattr(collection, image_name))()
                else:
                    picture = _character(pose_character, cast(_Pose, image_name))
                ratio = min(112 / picture.width, 66 / picture.height)
                thumbnail = pygame.transform.scale(
                    picture._pixels,
                    (max(1, round(picture.width * ratio)), max(1, round(picture.height * ratio))),
                )
                pictures.append(thumbnail)
            cards = [
                pygame.Rect(24 + i % 4 * 182, 150 + i // 4 * 109, 166, 98)
                for i in range(len(pictures))
            ]
            notice = ""
            while True:
                screen.fill("#f7f1e6")
                heading = (
                    "Plocks Art Library"
                    if pose_character is None
                    else pose_character.replace("_", " ").title() + " poses"
                )
                label(heading, (24, 20), title)
                label("Pick a picture, then copy its Python code.", (24, 65))
                for index, rect in enumerate(tabs):
                    active = index == category
                    pygame.draw.rect(
                        screen, "#193d56" if active else "#e3e9e5", rect, border_radius=9
                    )
                    caption = collections[index].__name__.rsplit(".", 1)[-1].title()
                    label(
                        f"{index + 1}   {caption}",
                        (rect.x + 12, rect.y + 9),
                        text,
                        "white" if active else "#28415a",
                    )
                for index, (rect, thumbnail) in enumerate(zip(cards, pictures, strict=True)):
                    pygame.draw.rect(screen, "#ffffff", rect, border_radius=10)
                    if index == selected:
                        pygame.draw.rect(screen, "#086e65", rect, width=3, border_radius=10)
                    screen.blit(thumbnail, thumbnail.get_rect(center=(rect.centerx, rect.y + 38)))
                    caption = names[index].replace("_", " ")
                    label(caption, (rect.centerx - small.size(caption)[0] // 2, rect.y + 77), small)
                if pose_character is None:
                    for button, caption, enabled in (
                        (previous, "Previous", page > 0),
                        (following, "Next", page + 1 < page_count),
                    ):
                        pygame.draw.rect(
                            screen, "#d4e6dc" if enabled else "#ece7df", button, border_radius=7
                        )
                        label(
                            caption,
                            (button.centerx - small.size(caption)[0] // 2, button.y + 7),
                            small,
                        )
                    label(f"{page + 1}/{page_count}", (116, 484), small)
                can_view_poses = category == 0 and names[selected] not in _STILL_CHARACTERS
                if pose_character is not None or can_view_poses:
                    caption = "Back to characters" if pose_character else "See poses (P)"
                    pygame.draw.rect(screen, "#d4e6dc", poses_button, border_radius=7)
                    label(caption, (poses_button.x + 12, poses_button.y + 7), small)
                expression = (
                    f"{name}.{names[selected]}()"
                    if pose_character is None
                    else f'{name}.{pose_character}(pose="{names[selected]}")'
                )
                label(f"from plocks.art import {name}", (24, 526), small)
                label(expression, (24, 549))
                pygame.draw.rect(screen, "#086e65", copy_button, border_radius=9)
                label("Copy code", (608, 537), text, "white")
                if notice:
                    label(notice, (437, 484), small)
                pygame.display.flip()

                event = pygame.event.wait()
                if event.type == pygame.QUIT:
                    return
                next_category = category
                next_page = page
                next_character: str | None = pose_character
                copy = False
                open_poses = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if pose_character is None:
                            return
                        next_character = None
                    elif pygame.K_1 <= event.key <= pygame.K_4:
                        next_category = event.key - pygame.K_1
                        next_character = None
                    elif event.key == pygame.K_p:
                        open_poses = True
                    elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
                        step = {
                            pygame.K_LEFT: -1,
                            pygame.K_RIGHT: 1,
                            pygame.K_UP: -4,
                            pygame.K_DOWN: 4,
                        }[event.key]
                        selected = (selected + step) % len(cards)
                        notice = ""
                    elif event.key == pygame.K_PAGEUP and pose_character is None:
                        next_page -= 1
                    elif event.key == pygame.K_PAGEDOWN and pose_character is None:
                        next_page += 1
                    elif event.key == pygame.K_RETURN:
                        copy = True
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for index, rect in enumerate(tabs):
                        if rect.collidepoint(event.pos):
                            next_category = index
                    for index, rect in enumerate(cards):
                        if rect.collidepoint(event.pos):
                            selected = index
                            notice = ""
                    if pose_character is None:
                        if previous.collidepoint(event.pos):
                            next_page -= 1
                        elif following.collidepoint(event.pos):
                            next_page += 1
                    open_poses = poses_button.collidepoint(event.pos)
                    copy = copy_button.collidepoint(event.pos)
                if next_category != category:
                    category, page, pose_character = next_category, 0, None
                    selected = 0
                    break
                if open_poses:
                    if pose_character is not None:
                        next_character = None
                    elif can_view_poses:
                        next_character = names[selected]
                if next_character != pose_character:
                    selected = (
                        0
                        if pose_character is None
                        else collection.__all__.index(pose_character) - start
                    )
                    pose_character = next_character
                    break
                if next_page != page and 0 <= next_page < page_count:
                    page = next_page
                    selected = 0
                    break
                if copy:
                    try:
                        pygame.scrap.put_text(expression)
                    except pygame.error:
                        print(expression)
                        notice = "Code printed in the terminal."
                    else:
                        notice = "Copied!"
    except pygame.error as error:
        raise OSError(f"Could not open the art gallery: {error}") from error
    finally:
        pygame.font.quit()
        pygame.display.quit()
