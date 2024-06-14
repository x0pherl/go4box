from build123d import (export_stl,Box,BuildPart,fillet,
        offset,add,Mode,Plane,Part, Location, Align, Rectangle,
        BuildSketch, extrude, loft, Axis, Cylinder, Select,
        Circle,GeomType, chamfer, Sphere, GridLocations)
from ocp_vscode import show

gobox_depth = 43 #42
gobox_width = 75.5 #78 (measures with 3mm space)
gobox_height = 94.5 #94
gobox_radius = 10
gobox_hook_width =15
box_wall = 2.5
box_tolerance = 0
clip_tolerance = .1

def half_go(offset_by=0) -> Part:
    with BuildPart() as gobox:
        Box(gobox_depth+offset_by*2,gobox_width+offset_by*2,
            gobox_height/2+offset_by,
            align=(Align.CENTER, Align.CENTER, Align.MIN))
        fillet(gobox.faces().sort_by(Axis.Z)[-1].edges()+gobox.edges().filter_by(Axis.Z), gobox_radius+offset_by)
    part = gobox.part
    return part

def half_exterior() -> Part:
    with BuildPart() as gobox:
        Box(gobox_depth+box_wall*2,gobox_width+box_wall*2,
            gobox_height/2+box_wall,
            align=(Align.CENTER, Align.CENTER, Align.MIN))
        fillet(gobox.edges().filter_by(Axis.Z), gobox_radius+box_wall)
        chamfer(gobox.faces().sort_by(Axis.Z)[-1].edges(), box_wall)
        with BuildPart(mode=Mode.SUBTRACT):
            add(half_ring(cut=True))
        with BuildPart(Plane.XY.offset(-box_wall)):
            add(half_ring())

    part = gobox.part
    return part

def half_ring(cut=False) -> Part:
    adjustor = box_tolerance if cut else -box_tolerance
    with BuildPart() as exterior:
        Box(gobox_depth+box_wall*2,gobox_width+box_wall*2,
            box_wall,
            align=(Align.CENTER, Align.CENTER, Align.MIN))
        fillet(exterior.edges().filter_by(Axis.Z), gobox_radius+box_wall)
        with BuildPart(mode=Mode.SUBTRACT) as interior:
            Box(gobox_depth+box_wall-adjustor,gobox_width+box_wall-adjustor,
                box_wall,
                align=(Align.CENTER, Align.CENTER, Align.MIN))
            fillet(interior.edges().filter_by(Axis.Z), gobox_radius+(box_wall-adjustor)/2)
            Box(gobox_depth*2,gobox_width*2,
                box_wall,
                align=(Align.MIN, Align.CENTER, Align.MIN))
            Box(gobox_depth-gobox_radius*2, gobox_width*2,
                box_wall,
                align=(Align.CENTER, Align.CENTER, Align.MIN))
    part = exterior.part
    if cut:
        part = part.rotate(Axis.Z, 180)
    part.label="half ring"
    return part        

def top_part():
    with BuildPart() as half_case:
        add(half_exterior())
        with BuildPart(mode=Mode.SUBTRACT):
            add(half_go())
        with BuildPart(Location((0,gobox_width/2,0))):
            add(tongue())
        with BuildPart(Location((0,-gobox_width/2-box_wall,0),(0,180,0)), mode=Mode.SUBTRACT):
            add(tongue(inside=True))
    part = half_case.part.rotate(Axis.Y, 180).move(Location((0,0,gobox_height/2+box_wall)))
    return part

def newtongue(inside=False):
    clip_adjustor = clip_tolerance if inside else -clip_tolerance
    side_adjustor = box_tolerance if inside else -box_tolerance
    with BuildPart() as lofted:
        Box(gobox_depth-gobox_radius*2+side_adjustor, gobox_height/4+side_adjustor, box_wall, align=(Align.CENTER, Align.MIN, Align.MIN))
        fillet(lofted.faces().sort_by(Axis.Y)[-1].edges().filter_by(Axis.Z), gobox_radius/2)
    for x in lofted.faces()-lofted.faces().filter_by(Axis.Z)-lofted.faces().sort_by(Axis.Y)[0:1]:
        print(x)
        extrude(x, amount=box_wall/2, taper=45)
    show(lofted, lofted.faces()-lofted.faces().filter_by(Axis.Z)-lofted.faces().sort_by(Axis.Y)[0:1])
    part = lofted.part
    part.label = "groove" if inside else "tongue"
    return part

def tongue(inside=False):
    clip_adjustor = clip_tolerance if inside else -clip_tolerance
    side_adjustor = box_tolerance if inside else -box_tolerance
    
    with BuildPart() as lofted:
        with BuildPart() as layer1:
            with BuildSketch() as base:
                Rectangle(gobox_depth-gobox_radius*2+side_adjustor, gobox_height/4+side_adjustor, align=(Align.CENTER, Align.MIN))
                fillet(base.edges().sort_by(Axis.Y)[-1].vertices(), gobox_radius/2)
            with BuildSketch(Plane.XY.offset(box_wall/4)) as mid:
                Rectangle(gobox_depth-gobox_radius*2+side_adjustor, gobox_height/4+side_adjustor, align=(Align.CENTER, Align.MIN))
                fillet(mid.edges().sort_by(Axis.Y)[-1].vertices(), gobox_radius/2)
            loft()
        with BuildPart() as layer2:
            with BuildSketch(Plane.XY.offset(box_wall/4)) as base:
                Rectangle(gobox_depth-gobox_radius*2+side_adjustor, gobox_height/4+side_adjustor, align=(Align.CENTER, Align.MIN))
                fillet(base.edges().sort_by(Axis.Y)[-1].vertices(), gobox_radius/2)
            with BuildSketch(Plane.XY.offset(box_wall/2)) as mid:
                Rectangle(gobox_depth-gobox_radius*2+side_adjustor-box_wall/2, gobox_height/4+side_adjustor-box_wall/4, align=(Align.CENTER, Align.MIN))
                fillet(mid.edges().sort_by(Axis.Y)[-1].vertices(), gobox_radius/2-box_wall/8)
            loft()
        with BuildPart() as layer3:
            with BuildSketch(Plane.XY.offset(box_wall/2)) as base:
                Rectangle(gobox_depth-gobox_radius*2+side_adjustor-box_wall/2, gobox_height/4+side_adjustor-box_wall/4, align=(Align.CENTER, Align.MIN))
                fillet(base.edges().sort_by(Axis.Y)[-1].vertices(), gobox_radius/2-box_wall/8)
            with BuildSketch(Plane.XY.offset(box_wall*.75)) as mid:
                Rectangle(gobox_depth-gobox_radius*2+side_adjustor, gobox_height/4+side_adjustor, align=(Align.CENTER, Align.MIN))
                fillet(mid.edges().sort_by(Axis.Y)[-1].vertices(), gobox_radius/2)
            loft()
        with BuildPart() as layer4:
            with BuildSketch(Plane.XY.offset(box_wall*.75)) as base:
                Rectangle(gobox_depth-gobox_radius*2+side_adjustor, gobox_height/4+side_adjustor, align=(Align.CENTER, Align.MIN))
                fillet(base.edges().sort_by(Axis.Y)[-1].vertices(), gobox_radius/2)
            with BuildSketch(Plane.XY.offset(box_wall)) as mid:
                Rectangle(gobox_depth-gobox_radius*2+side_adjustor, gobox_height/4+side_adjustor, align=(Align.CENTER, Align.MIN))
                fillet(mid.edges().sort_by(Axis.Y)[-1].vertices(), gobox_radius/2)
            loft()
        with BuildPart(Location((0,box_wall*3,box_wall/2))) as dots:
            with GridLocations(gobox_depth-gobox_radius*2+side_adjustor-box_wall/2,0,2,1):
                Sphere(radius=box_wall/3+clip_adjustor)


    part = lofted.part.rotate(Axis.X,-90)
    return part


def bottom_part() -> Part:
    with BuildPart() as bottom:
        add(top_part().mirror(Plane.YZ))
        with BuildPart(Location((0,gobox_width/2+box_wall,0), (0,0,0)), mode=Mode.SUBTRACT) as cut:
            Box(gobox_hook_width, gobox_hook_width, gobox_hook_width, align=(Align.CENTER, Align.MAX, Align.MIN))
        cut_edges = bottom.edges().filter_by_position(Axis.Y, minimum=gobox_width/2-(gobox_depth-gobox_radius*2), maximum=gobox_width/2+box_wall).filter_by_position(Axis.X, minimum=-gobox_hook_width/2-.1, maximum=gobox_hook_width/2+.1).filter_by_position(Axis.Z, minimum=-1, maximum=gobox_hook_width*2)
        fillet(cut_edges, bottom.part.max_fillet(cut_edges, max_iterations=100))
    part = bottom.part
    part.label = "bottom shell"
    return part

top_shell = top_part()
bottom_shell = bottom_part()
show(top_shell, bottom_shell.move(Location((gobox_depth+box_wall*3,0,0))))
export_stl(top_shell, '../stl/top_shell.stl')
export_stl(bottom_shell, '../stl/bottom_shell.stl')
