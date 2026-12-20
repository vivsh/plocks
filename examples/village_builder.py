"""Choose a villager, gather wood and stone, and build a little village."""

from plocks import (
    Action,
    AlertLevel,
    Anchor,
    Button,
    Click,
    Event,
    Image,
    Label,
    Panel,
    ProgressBar,
    Sprite,
    Stage,
    TileMap,
    UITheme,
)
from plocks.art import characters, items, scenery, tiles

stage = Stage(800, 480, ui_theme=UITheme(panel_color="#244334", button_color="#ae7139"))
view = stage.world_bounds
tile = 40
world = TileMap(
    rows=["g" * 18 + "ww"] * 3
    + ["g" * 17 + "www"] * 2
    + ["g" * 5 + "d" * 10 + "g" * 2 + "www"] * 4
    + ["g" * 18 + "ww"] * 3,
    palette={"g": tiles.grass(), "d": tiles.dirt(), "w": tiles.water()},
    tile_size=(tile, tile),
    x=view.left,
    y=view.top,
    layer=-10,
)
stage.add(world)


# Put pictures on map cells. Their bottom edge sits on the cell's center.
def place(picture: Image, row: int, column: int) -> Sprite:
    sprite = Sprite(picture.with_anchor(Anchor.BOTTOM_CENTER))
    sprite.position = world.cell_center(row=row, column=column)
    stage.add(sprite)
    return sprite


for row, column in ((3, 1), (3, 4), (3, 2)):
    place(scenery.fir_tree().resized(70, 90), row, column)
tree = place(scenery.tree().resized(104, 106), 4, 3)
rock = place(scenery.boulder().resized(90, 70), 4, 14)
camp = place(items.tent().resized(88, 74), 5, 9)
for row, column in ((6, 1), (9, 2), (9, 16), (2, 11)):
    place(scenery.daisies().resized(28, 22), row, column)
worker_one = place(characters.gardener().resized(42, 48), 6, 5)
worker_two = place(characters.explorer().resized(42, 48), 6, 13)
cottage_plot = place(scenery.hay_bale().resized(54, 40), 8, 7)
market_plot = place(items.crate().resized(54, 40), 8, 12)

# Each villager has its own job, timer and progress bar.
workers = (worker_one, worker_two)
selected = worker_one
jobs: dict[Sprite, tuple[str, Action]] = {}
elapsed: dict[Sprite, float] = {}
meters: dict[Sprite, ProgressBar] = {}
harvest_seconds = 1.5

for worker in workers:
    meter = ProgressBar(maximum=harvest_seconds, width=62, height=10, color="gold")
    stage.add(meter)
    meter.follow(worker, offset=(0, worker.image.height + 9))
    meter.visible = False
    meters[worker] = meter

marker = Label("Selected", color="#ffffb5", size=16)
stage.add(marker)
marker.follow(selected, offset=(0, -12))

for actor, text in ((tree, "Wood"), (rock, "Stone")):
    name = Label(text, color="#f4e9c8", size=20)
    stage.add(name)
    name.follow(actor, offset=(0, actor.image.height + 10))

for actor, text in ((camp, "Camp"), (cottage_plot, "Cottage"), (market_plot, "Market")):
    name = Label(text, color="#f4e9c8", size=20)
    stage.add(name)
    name.follow(actor, offset=(0, -14))

resources = {"wood": 0, "stone": 0}
projects = [
    (cottage_plot, scenery.cottage().resized(104, 100), "Cottage", 4, 2),
    (market_plot, scenery.market_stall().resized(108, 94), "Market", 6, 4),
]
next_project = 0
build_started: float | None = None
build_seconds = 3
building_meter = ProgressBar(maximum=build_seconds, width=88, height=10, color="#f4bb4d")
stage.add(building_meter)
building_meter.visible = False

top = Panel(position=(0, view.top - 26), width=stage.width, height=52)
top.add(Label("VILLAGE BUILDER", position=(-245, 0), size=28, color="#ffe1a0"))
score = Label("", position=(170, 0), size=24)
top.add(score)
stage.add(top)

bottom = Panel(position=(0, view.bottom + 29), width=stage.width, height=58)
hint = Label(
    "Select a villager, then click the tree or rock.",
    position=(-380, 0),
    anchor=Anchor.CENTER_LEFT,
    size=20,
)
build = Button("Build cottage", position=(263, 0), width=235, text_size=18)
bottom.add(hint)
bottom.add(build)
stage.add(bottom)


def update_hud() -> None:
    score.text = f"Wood  {resources['wood']}     Stone  {resources['stone']}"
    if next_project == len(projects):
        build.text = "Village complete!"
        build.enabled = False
        return
    _, _, name, wood, stone = projects[next_project]
    if build_started is not None:
        build.text = f"Building {name.lower()}..."
        build.enabled = False
    else:
        build.text = f"{name}  {wood} wood + {stone} stone"
        build.enabled = resources["wood"] >= wood and resources["stone"] >= stone


@worker_one.on_click
@worker_two.on_click
def select(event: Event[Sprite, Click]) -> None:
    global selected
    selected = event.target
    marker.follow(selected, offset=(0, -12))


@tree.on_click
@rock.on_click
def gather(event: Event[Sprite, Click]) -> None:
    if next_project == len(projects):
        return
    resource = "wood" if event.target is tree else "stone"
    if selected in jobs:
        jobs[selected][1].cancel()
    # Workers gather just below a resource, with room for both to stand.
    side = -20 if selected is worker_one else 20
    travel = selected.glide_to(x=event.target.x + side, y=event.target.y - tile, seconds=0.9)
    jobs[selected] = (resource, travel)
    elapsed[selected] = 0
    meters[selected].value = 0
    meters[selected].color = "#ffcf55" if resource == "wood" else "#66e7fa"
    meters[selected].visible = True
    hint.text = f"Gathering {resource}. Choose another villager."


@build.on_click
def start_building(event: Event[Button, None]) -> None:
    global build_started
    if not build.enabled:
        return
    plot, _, name, wood, stone = projects[next_project]
    resources["wood"] -= wood
    resources["stone"] -= stone
    build_started = stage.time
    building_meter.value = 0
    building_meter.follow(plot, offset=(0, plot.image.height + 12))
    building_meter.visible = True
    hint.text = f"Building the {name.lower()}. Keep gathering!"
    update_hud()


@stage.on_update
def work(event: Event[Stage, float]) -> None:
    global next_project, build_started
    if next_project == len(projects):
        return
    for worker, (resource, travel) in jobs.items():
        if not travel.done or travel.cancelled:
            continue
        elapsed[worker] += event.data
        if elapsed[worker] >= harvest_seconds:
            resources[resource] += 1
            elapsed[worker] -= harvest_seconds
            update_hud()
        meters[worker].value = min(elapsed[worker], harvest_seconds)

    if build_started is not None:
        building_meter.value = min(stage.time - build_started, build_seconds)
        if building_meter.value >= build_seconds:
            plot, picture, name, _, _ = projects[next_project]
            plot.image = picture.with_anchor(Anchor.BOTTOM_CENTER)
            building_meter.visible = False
            next_project += 1
            build_started = None
            update_hud()
            if next_project == len(projects):
                hint.text = "You built a thriving village!"
                for worker, (_, travel) in jobs.items():
                    travel.cancel()
                    meters[worker].visible = False
                jobs.clear()
                stage.alert("Your village is complete!", level=AlertLevel.SUCCESS)
            else:
                hint.text = f"{name} built! Gather more resources for the market."


update_hud()

if __name__ == "__main__":
    stage.run()
