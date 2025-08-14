from build123d import (export_stl,export_step,Box,BuildPart,fillet,
        offset,add,Mode,Plane,Part, Location, Align, Rectangle,
        BuildSketch, extrude, loft, Axis, Cylinder, Select,pack,
        Circle, Compound, GeomType, chamfer,section, Sphere, GridLocations, Sketch)
from ocp_vscode import show, Camera
from fb_library import divot
from slide_box import slide_box

gobox_depth = 43.5 #42
gobox_width = 75.5 #78 (measures with 3mm space)
gobox_height = 94 # 94.5 #94
gobox_radius = 10
gobox_hook_width = 11 #15

box_divot_radius = 1.2
box_wall = 5 # 2.5




# def slider_template(sketch: Sketch, wall_thickness: float = 2, tolerance=0.2, top_offset: float=0, x_straighten_distance:float=0, divot_radius=0, cut_template=True) -> Part:
#     """
#     Create a slider part based on a sketch.
#     """
#     with BuildPart() as slider_part:
#         with BuildSketch() as top_sketch:
#             offset(sketch, amount=-abs(tolerance)-(abs(wall_thickness)))
#         extrude(top_sketch.sketch, amount=-wall_thickness-abs(tolerance), taper=-22.5)
#         cross_section = section(obj=slider_part.part, section_by=Plane.XZ.offset(slider_part.part.bounding_box().max.Y - x_straighten_distance))
#         add(extrude(cross_section, amount=x_straighten_distance*2))
#         if divot_radius > 0:
#             with BuildPart(Location((0, sketch.bounding_box().min.Y+wall_thickness/2, -wall_thickness),(180,0,0)), mode=Mode.ADD):
#                 with GridLocations(sketch.bounding_box().size.X-x_straighten_distance*2-wall_thickness*2, 0, 2, 1):
#                     add(divot(radius=divot_radius, positive=(not cut_template), extend_base=True))

#     return slider_part.part


# def slide_lid(part: Part, wall_thickness: float = 2, tolerance=0.15, top_offset: float=0, thumb_radius: float=5, x_straighten_distance:float=0, divot_radius=0) -> Part:
    
#     cross_section = section(obj=part, section_by=Plane.XY.offset(part.bounding_box().max.Z - top_offset))
#     lid_template = slider_template(cross_section, wall_thickness, tolerance=tolerance, top_offset=top_offset, x_straighten_distance=x_straighten_distance, divot_radius=divot_radius, cut_template=False)

#     extrusion_height = part.bounding_box().max.Z - wall_thickness
#     with BuildPart() as lid_part:
#         add(part)
#         add(lid_template.move(Location((0, 0, extrusion_height+wall_thickness))), mode=Mode.INTERSECT)

#         if thumb_radius > 0:
#             with BuildPart(Location((0, lid_part.part.bounding_box().min.Y + thumb_radius+ wall_thickness, part.bounding_box().max.Z+wall_thickness/4)), mode=Mode.SUBTRACT):
#                 Cylinder(radius=thumb_radius, arc_size=180, height=wall_thickness, rotation=(15,0,0))

    
#     lid_part.part.label = "lid"

#     return lid_part.part.move(Location((0,0,0), (0,180,0)))   

# # todo - handle top_offset for big fat slinding bits
# # right now the logic works for the gobox because the top_offset (the height downward to get the fat bit)
# # is equal to the thinness of the top plane because it's a nice even chamfer, but I can't assume that generically
# def slide_box(part: Part, wall_thickness: float = 2, top_offset: float=0, thumb_radius:float=5, x_straighten_distance: float=0, slide_tolerance=0.15, divot_radius:float=1) -> Compound:
    
#     cross_section = section(obj=part, section_by=Plane.XY.offset(part.bounding_box().max.Z - top_offset))
#     lid_cut_template = slider_template(cross_section, wall_thickness, tolerance=0, top_offset=top_offset, x_straighten_distance=x_straighten_distance, divot_radius=divot_radius)

#     extrusion_height = part.bounding_box().max.Z - wall_thickness
#     with BuildPart() as box_part:
#         add(part)
#         extrude(offset(box_part.faces().sort_by(Axis.Z)[-1], amount=-abs(slide_tolerance)-abs(wall_thickness-top_offset)), amount=-extrusion_height, mode=Mode.SUBTRACT)
#         add(lid_cut_template.move(Location((0, 0, extrusion_height+wall_thickness))), mode=Mode.SUBTRACT)
#     box_part.part.label = "box"

#     lid = slide_lid(part, wall_thickness=wall_thickness, tolerance=slide_tolerance, top_offset=top_offset, thumb_radius=thumb_radius, x_straighten_distance=x_straighten_distance, divot_radius=divot_radius)
#     lid.label = "lid"
#     lid.color="red"
    
#     box_assembly = Compound(label="slide box", children=pack([box_part.part, lid], padding=5, align_z=True))
    
#     return box_assembly



def go_slide_box(part: Part, wall_thickness: float = 2, top_offset: float=0, thumb_radius:float=5, x_straighten_distance: float=0, slide_tolerance:float=0.05) -> Compound:
    box = slide_box(part, wall_thickness=wall_thickness, top_offset=top_offset, thumb_radius=thumb_radius, slide_tolerance=slide_tolerance, x_straighten_distance=x_straighten_distance, divot_radius=box_divot_radius)
    
    with BuildPart() as box_part:
        add(box.children[0])
        with BuildPart(Location((gobox_depth/2+wall_thickness,gobox_width+wall_thickness,gobox_height+wall_thickness*2), (0,0,0)), mode=Mode.SUBTRACT) as cut:
            Box(gobox_hook_width, gobox_hook_width, gobox_hook_width, align=(Align.CENTER, Align.CENTER, Align.MAX))
        cut_edges = box_part.edges() \
            .filter_by_position(Axis.Z, minimum=gobox_height-gobox_hook_width, maximum=gobox_height+wall_thickness-.01) \
            .filter_by_position(Axis.X, minimum=gobox_depth/2+wall_thickness-gobox_hook_width/2-.1, 
                                maximum=gobox_depth/2+wall_thickness+gobox_hook_width/2+.1)
        fillet(cut_edges, box_part.part.max_fillet(cut_edges, max_iterations=100))
    
    with BuildPart() as lid:
        add(box.children[1])
        with BuildPart(Location((lid.part.bounding_box().center().X,gobox_width+wall_thickness*2,0), (0,0,0)), mode=Mode.SUBTRACT) as cut:
            Box(gobox_hook_width, gobox_hook_width*1.5, gobox_hook_width, align=(Align.CENTER, Align.MAX, Align.CENTER))
        cut_edges = lid.edges() \
            .filter_by_position(Axis.X, minimum=lid.part.bounding_box().center().X-gobox_hook_width/2-.1, 
                               maximum=lid.part.bounding_box().center().X+gobox_hook_width/2+.1) \
            .filter_by_position(Axis.Y, minimum=gobox_width*1+wall_thickness-gobox_hook_width*1.5-.1,
                               maximum=gobox_width+wall_thickness)

        fillet(cut_edges, lid.part.max_fillet(cut_edges, max_iterations=100))
    box_part.part.label = "box"
    lid.part.label = "lid"
    box_assembly = Compound(label="slide box", children=pack([box_part.part, lid.part], padding=5, align_z=True))
    
    return box_assembly


def full_exterior() -> Part:
    with BuildPart() as gobox:
        Box(gobox_depth+box_wall*2,gobox_width+box_wall*2,
            gobox_height+box_wall*2,
            align=(Align.CENTER, Align.CENTER, Align.MIN))
        fillet(gobox.edges().filter_by(Axis.Z), gobox_radius+box_wall)
        chamfer(gobox.faces().sort_by(Axis.Z)[-1].edges(), box_wall/2)
        chamfer(gobox.faces().sort_by(Axis.Z)[0].edges(), box_wall/2)
        
    part = gobox.part
    return part


def build():
    shell = go_slide_box(full_exterior(), wall_thickness=box_wall, top_offset=box_wall/2, x_straighten_distance=gobox_radius, slide_tolerance = 0.075)
    show(shell, reset_camera=Camera.KEEP)
    export_stl(shell.children[0], 'stl/box.stl')
    export_step(shell.children[0], 'step/box.step')
    export_stl(shell.children[1], 'stl/lid-075-tolerance.stl')
    shell = go_slide_box(full_exterior(), wall_thickness=box_wall, top_offset=box_wall/2, x_straighten_distance=gobox_radius, slide_tolerance = 0.05)
    export_stl(shell.children[1], 'stl/lid-05-tolerance.stl')
    shell = go_slide_box(full_exterior(), wall_thickness=box_wall, top_offset=box_wall/2, x_straighten_distance=gobox_radius, slide_tolerance = 0.0)
    export_stl(shell.children[1], 'stl/lid-0-tolerance.stl')
    export_step(shell.children[1], 'step/lid.step')


build()