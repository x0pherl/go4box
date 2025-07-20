from build123d import (export_stl,Box,BuildPart,fillet,
        offset,add,Mode,Plane,Part, Location, Align, Rectangle,
        BuildSketch, extrude, loft, Axis, Cylinder, Select,pack,
        Circle, Compound, GeomType, chamfer,section, Sphere, GridLocations, Sketch)
from ocp_vscode import show, Camera
from fb_library import divot

gobox_depth = 43 #42
gobox_width = 75.5 #78 (measures with 3mm space)
gobox_height = 96.5 # 94.5 #94
gobox_radius = 10
gobox_hook_width =15

box_slide_tolerance = .05
box_divot_radius = 1
box_wall = 3 # 2.5
box_tolerance = 0
clip_tolerance = .1

def slider_template(sketch: Sketch, wall_thickness: float = 2, tolerance=0.2, x_straighten_distance:float=0, divot_radius=0, cut_template=True) -> Part:
    """
    Create a slider part based on a sketch.
    """
    with BuildPart() as slider_part:
        with BuildSketch() as top_sketch:
            offset(sketch, amount=-tolerance)
        extrude(top_sketch.sketch, amount=-wall_thickness+tolerance, taper=-22.5)
        cross_section = section(obj=slider_part.part, section_by=Plane.XZ.offset(slider_part.part.bounding_box().max.Y - x_straighten_distance))
        add(extrude(cross_section, amount=x_straighten_distance*2))
        if divot_radius > 0:
            with BuildPart(Location((0, sketch.bounding_box().min.Y-wall_thickness/2, -wall_thickness+tolerance),(180,0,0)), mode=Mode.ADD):
                add(divot(radius=divot_radius, positive=(not cut_template), extend_base=True))

    return slider_part.part
        
    
    return slider_part.part

def slide_lid(part: Part, wall_thickness: float = 2, tolerance=0.15, top_offset: float=0, thumb_radius: float=5, x_straighten_distance:float=0, divot_radius=0) -> Part:
    
    cross_section = section(obj=part, section_by=Plane.XY.offset(part.bounding_box().max.Z - top_offset))
    lid_template = slider_template(cross_section, wall_thickness, tolerance=tolerance, x_straighten_distance=x_straighten_distance, divot_radius=divot_radius, cut_template=False)

    extrusion_height = part.bounding_box().max.Z - top_offset - wall_thickness
    with BuildPart() as lid_part:
        add(part)
        add(lid_template.move(Location((0, 0, extrusion_height+wall_thickness))), mode=Mode.INTERSECT)

        if thumb_radius > 0:
            with BuildPart(Location((0, lid_part.part.bounding_box().min.Y + thumb_radius+ wall_thickness, part.bounding_box().max.Z+wall_thickness/4)), mode=Mode.SUBTRACT):
                Cylinder(radius=thumb_radius, arc_size=180, height=wall_thickness, rotation=(15,0,0))

    
    lid_part.part.label = "lid"

    return lid_part.part.move(Location((0,0,0), (0,180,0)))   

# todo - handle top_offset for big fat slinding bits
def slide_box(part: Part, wall_thickness: float = 2, top_offset: float=0, thumb_radius:float=5, x_straighten_distance: float=0) -> Compound:
    
    cross_section = section(obj=part, section_by=Plane.XY.offset(part.bounding_box().max.Z - top_offset))
    lid_template = slider_template(cross_section, wall_thickness, tolerance=0, x_straighten_distance=x_straighten_distance, divot_radius=box_divot_radius)

    extrusion_height = part.bounding_box().max.Z - top_offset - wall_thickness
    with BuildPart() as box_part:
        add(part)
        extrude(box_part.faces().sort_by(Axis.Z)[-1], amount=-extrusion_height, mode=Mode.SUBTRACT)
        add(lid_template.move(Location((0, 0, extrusion_height+wall_thickness))), mode=Mode.SUBTRACT)
    box_part.part.label = "box"

    lid = slide_lid(part, wall_thickness=wall_thickness, tolerance=box_slide_tolerance, top_offset=top_offset, thumb_radius=thumb_radius, x_straighten_distance=x_straighten_distance, divot_radius=box_divot_radius)
    lid.label = "lid"
    
    box_assembly = Compound(label="slide box", children=pack([box_part.part, lid], padding=5, align_z=True))
    
    return box_assembly

def go_slide_box(part: Part, wall_thickness: float = 2, top_offset: float=0, thumb_radius:float=5, x_straighten_distance: float=0) -> Compound:
    box = slide_box(part, wall_thickness=wall_thickness, top_offset=top_offset, thumb_radius=thumb_radius, x_straighten_distance=x_straighten_distance)
    
    with BuildPart() as box_part:
        add(box.children[0])
        with BuildPart(Location((gobox_depth/2+wall_thickness,gobox_width+wall_thickness,gobox_height+wall_thickness), (0,0,0)), mode=Mode.SUBTRACT) as cut:
            Box(gobox_hook_width, gobox_hook_width, gobox_hook_width, align=(Align.CENTER, Align.CENTER, Align.MAX))
        cut_edges = box_part.edges() \
            .filter_by_position(Axis.Z, minimum=gobox_height-gobox_hook_width, maximum=gobox_height-.01) \
            .filter_by_position(Axis.X, minimum=gobox_depth/2+wall_thickness-gobox_hook_width/2-.1, 
                                maximum=gobox_depth/2+wall_thickness+gobox_hook_width/2+.1)
        fillet(cut_edges, box_part.part.max_fillet(cut_edges, max_iterations=100))
    
    with BuildPart() as lid:
        add(box.children[1])
        with BuildPart(Location((lid.part.bounding_box().center().X,gobox_width+wall_thickness*2,0), (0,0,0)), mode=Mode.SUBTRACT) as cut:
            Box(gobox_hook_width, gobox_hook_width, gobox_hook_width, align=(Align.CENTER, Align.MAX, Align.CENTER))
        cut_edges = lid.edges() \
            .filter_by_position(Axis.X, minimum=lid.part.bounding_box().center().X-gobox_hook_width/2-.1, 
                               maximum=lid.part.bounding_box().center().X+gobox_hook_width/2+.1) \
            .filter_by_position(Axis.Y, minimum=gobox_width+wall_thickness-gobox_hook_width-.1,
                               maximum=gobox_width+wall_thickness)

        fillet(cut_edges, lid.part.max_fillet(cut_edges, max_iterations=100))
    box_part.part.label = "box"
    lid.part.label = "lid"
    box_assembly = Compound(label="slide box", children=pack([box_part.part, lid.part], padding=5, align_z=True))
    
    return box_assembly


def full_exterior() -> Part:
    with BuildPart() as gobox:
        Box(gobox_depth+box_wall*2,gobox_width+box_wall*2,
            gobox_height+box_wall,
            align=(Align.CENTER, Align.CENTER, Align.MIN))
        fillet(gobox.edges().filter_by(Axis.Z), gobox_radius+box_wall)
        chamfer(gobox.faces().sort_by(Axis.Z)[-1].edges(), box_wall)
        chamfer(gobox.faces().sort_by(Axis.Z)[0].edges(), box_wall)
        
    part = gobox.part
    return part


shell = go_slide_box(full_exterior(), wall_thickness=box_wall, x_straighten_distance=gobox_radius)
show(shell, reset_camera=Camera.KEEP)
export_stl(shell.children[0], 'stl/box.stl')
export_stl(shell.children[1], 'stl/lid.stl')
# top_shell = top_part()
# bottom_shell = bottom_part()
# show(top_shell, bottom_shell.move(Location((gobox_depth+box_wall*3,0,0))))
# export_stl(top_shell, '../stl/top_shell.stl')
# export_stl(bottom_shell, '../stl/bottom_shell.stl')
