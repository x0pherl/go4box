from build123d import (
    export_stl,
    export_step,
    Box,
    BuildPart,
    fillet,
    offset,
    add,
    Mode,
    Plane,
    Part,
    Location,
    Align,
    Rectangle,
    BuildSketch,
    extrude,
    loft,
    Axis,
    Cylinder,
    Select,
    pack,
    Circle,
    Compound,
    GeomType,
    chamfer,
    section,
    Sphere,
    GridLocations,
    Sketch,
)
from ocp_vscode import show, Camera
from fb_library import divot
from fb_library.slide_box import slide_box

gobox_depth = 43.5  # 42
gobox_width = 75.5  # 78 (measures with 3mm space)
gobox_height = 94  # 94.5 #94
gobox_radius = 10
gobox_hook_width = 11  # 15

box_divot_radius = 1.2
box_wall = 5  # 2.5


def go_slide_box(
    part: Part,
    wall_thickness: float = 2,
    top_offset: float = 0,
    thumb_radius: float = 5,
    x_straighten_distance: float = 0,
    slide_tolerance: float = 0.05,
) -> Compound:
    box = slide_box(
        part,
        wall_thickness=wall_thickness,
        top_offset=top_offset,
        thumb_radius=thumb_radius,
        slide_tolerance=slide_tolerance,
        x_straighten_distance=x_straighten_distance,
        divot_radius=box_divot_radius,
    )

    with BuildPart() as box_part:
        add(box.children[0])
        with BuildPart(
            Location(
                (
                    gobox_depth / 2 + wall_thickness,
                    gobox_width + wall_thickness,
                    gobox_height + wall_thickness * 2,
                ),
                (0, 0, 0),
            ),
            mode=Mode.SUBTRACT,
        ) as cut:
            Box(
                gobox_hook_width,
                gobox_hook_width,
                gobox_hook_width,
                align=(Align.CENTER, Align.CENTER, Align.MAX),
            )
        cut_edges = (
            box_part.edges()
            .filter_by_position(
                Axis.Z,
                minimum=gobox_height - gobox_hook_width,
                maximum=gobox_height + wall_thickness - 0.01,
            )
            .filter_by_position(
                Axis.X,
                minimum=gobox_depth / 2 + wall_thickness - gobox_hook_width / 2 - 0.1,
                maximum=gobox_depth / 2 + wall_thickness + gobox_hook_width / 2 + 0.1,
            )
        )
        fillet(cut_edges, box_part.part.max_fillet(cut_edges, max_iterations=100))

    with BuildPart() as lid:
        add(box.children[1])
        with BuildPart(
            Location(
                (
                    lid.part.bounding_box().center().X,
                    gobox_width + wall_thickness * 2,
                    0,
                ),
                (0, 0, 0),
            ),
            mode=Mode.SUBTRACT,
        ) as cut:
            Box(
                gobox_hook_width,
                gobox_hook_width * 1.5,
                gobox_hook_width,
                align=(Align.CENTER, Align.MAX, Align.CENTER),
            )
        cut_edges = (
            lid.edges()
            .filter_by_position(
                Axis.X,
                minimum=lid.part.bounding_box().center().X - gobox_hook_width / 2 - 0.1,
                maximum=lid.part.bounding_box().center().X + gobox_hook_width / 2 + 0.1,
            )
            .filter_by_position(
                Axis.Y,
                minimum=gobox_width * 1 + wall_thickness - gobox_hook_width * 1.5 - 0.1,
                maximum=gobox_width + wall_thickness,
            )
        )

        fillet(cut_edges, lid.part.max_fillet(cut_edges, max_iterations=100))
    box_part.part.label = "box"
    lid.part.label = "lid"
    box_assembly = Compound(
        label="slide box",
        children=pack([box_part.part, lid.part], padding=5, align_z=True),
    )

    return box_assembly


def full_exterior() -> Part:
    with BuildPart() as gobox:
        Box(
            gobox_depth + box_wall * 2,
            gobox_width + box_wall * 2,
            gobox_height + box_wall * 2,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        fillet(gobox.edges().filter_by(Axis.Z), gobox_radius + box_wall)
        chamfer(gobox.faces().sort_by(Axis.Z)[-1].edges(), box_wall / 2)
        chamfer(gobox.faces().sort_by(Axis.Z)[0].edges(), box_wall / 2)

    part = gobox.part
    return part


def build():
    shell = go_slide_box(
        full_exterior(),
        wall_thickness=box_wall,
        top_offset=box_wall / 2,
        x_straighten_distance=gobox_radius,
        slide_tolerance=0.075,
    )
    show(shell, reset_camera=Camera.KEEP)
    export_stl(shell.children[0], "stl/box.stl")
    export_step(shell.children[0], "step/box.step")
    export_stl(shell.children[1], "stl/lid-075-tolerance.stl")
    shell = go_slide_box(
        full_exterior(),
        wall_thickness=box_wall,
        top_offset=box_wall / 2,
        x_straighten_distance=gobox_radius,
        slide_tolerance=0.05,
    )
    export_stl(shell.children[1], "stl/lid-05-tolerance.stl")
    shell = go_slide_box(
        full_exterior(),
        wall_thickness=box_wall,
        top_offset=box_wall / 2,
        x_straighten_distance=gobox_radius,
        slide_tolerance=0.0,
    )
    export_stl(shell.children[1], "stl/lid-0-tolerance.stl")
    export_step(shell.children[1], "step/lid.step")


build()
