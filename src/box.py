from build123d import (export_stl,Box,BuildPart,fillet,
        offset,add,Mode,Plane,Part, Location, Align, Rectangle,
        BuildSketch, extrude, loft, Axis, Cylinder, Select,
        Circle,GeomType)
from ocp_vscode import show

gobox_depth = 43 #42
gobox_width = 75.5 #78 (measures with 3mm space)
gobox_height = 94.5 #94
gobox_radius = 10
gobox_hook_width =15
box_wall = 2.5
tolerance = 0.2
#slider_height = 1


# def cut_shape(outer=False) -> Part:
#     adjustment = tolerance if outer else -tolerance
#     with BuildPart() as shape:
#         with BuildPart() as transition:
#             with BuildSketch(Plane.XY.offset(box_wall/3)) as begin_transition:
#                 Rectangle(gobox_depth,gobox_width*2)
#                 fillet(begin_transition.vertices(), gobox_radius)
#                 offset(amount=box_wall/3+tolerance)
#             with BuildSketch(Plane.XY.offset(box_wall*2/3)) as end_transition:
#                 Rectangle(gobox_depth,gobox_width*2)
#                 fillet(end_transition.vertices(), gobox_radius)
#                 offset(amount=box_wall*2/3+tolerance)
#             loft()
#         with BuildPart(transition.faces().sort_by(Axis.Z)[0]) as thin_top:
#             with BuildSketch(Plane.XY.offset(box_wall/3)) as thin_top_sketch:
#                 Rectangle(gobox_depth,gobox_width*2)
#                 fillet(thin_top_sketch.vertices(), gobox_radius)
#                 offset(amount=box_wall/3+tolerance)
#             extrude(amount=-box_wall/3)
#         with BuildPart() as wide_base:
#             with BuildSketch(transition.faces().sort_by(Axis.Z)[-1]) as wide_base_sketch:
#                 Rectangle(gobox_depth,gobox_width*2)
#                 fillet(wide_base_sketch.vertices(), gobox_radius)
#                 offset(amount=box_wall*2/3+tolerance)
#             extrude(amount=box_wall/3)
#     part = shape.part.move(Location((0,gobox_width/2,0)))
#     part.label = "slide lock"
#     return part

# def inside_slider() -> Part:
#     with BuildPart() as shape:
#         with BuildPart() as outer:
#             with BuildSketch() as outer_sketch:
#                 Rectangle(gobox_depth,gobox_width)
#                 fillet(outer_sketch.vertices(), gobox_radius)
#                 offset(amount=box_wall)
#             extrude(amount=box_wall)
#         with BuildPart(mode=Mode.SUBTRACT):
#             with BuildSketch(mode=Mode.SUBTRACT) as inner:
#                 Rectangle(gobox_depth,gobox_width)
#                 fillet(inner.vertices(), gobox_radius)
#             extrude(amount=box_wall)
#         with BuildPart(mode=Mode.INTERSECT):
#             add(cut_shape(outer=False))
#     part = shape.part
#     part.label = "slide lock"
#     return part

# def gobox_shape(offset_by=0) -> Part:
#     with BuildPart(Plane.XY.offset(offset_by)) as gobox:
#         Box(gobox_depth,gobox_width,
#             gobox_height,
#             align=(Align.CENTER, Align.CENTER, Align.MIN))
#         fillet(gobox.edges(), gobox_radius)
#         if offset_by != 0:
#             offset(amount=offset_by)
#     part = gobox
#     return part

# def shell_bottom() -> Part:
#     with BuildPart() as gobox:
#         with BuildPart() as outer:
#             add(gobox_shape(box_wall))
#         with BuildPart(Location((0,gobox_width/2-box_wall,
#                 gobox_height-gobox_radius/2-box_wall)),
#                 mode=Mode.SUBTRACT):
#             Box(gobox_depth*2,gobox_width*2,gobox_height,
#                 align=(Align.CENTER, Align.MAX, Align.MIN))
#         with BuildPart(Plane.XY.offset(box_wall),
#                 mode=Mode.SUBTRACT):
#             add(gobox_shape())
#         with BuildPart(Plane.XY.offset(
#                 gobox_height-gobox_radius/2-box_wall)) as slide_rail:
#             add(inside_slider())
#     part = gobox.part
#     return part

# def shell_bottom() -> Part:
#     with BuildPart() as gobox:
#         with BuildPart() as outer:
#             add(gobox_shape(box_wall))
#         with BuildPart(Location((0,gobox_width/2-box_wall,
#                 gobox_height-gobox_radius/2-box_wall)),
#                 mode=Mode.SUBTRACT):
#             Box(gobox_depth*2,gobox_width*2,gobox_height,
#                 align=(Align.CENTER, Align.MAX, Align.MIN))
#         with BuildPart(Plane.XY.offset(box_wall),
#                 mode=Mode.SUBTRACT):
#             add(gobox_shape())
#         with BuildPart(Plane.XY.offset(
#                 gobox_height-gobox_radius/2-box_wall)) as slide_rail:
#             add(inside_slider())
#     part = gobox.part
#     return part

def half_go(offset_by=0) -> Part:
    with BuildPart() as gobox:
        Box(gobox_depth+offset_by*2,gobox_width+offset_by*2,
            gobox_height/2+offset_by,
            align=(Align.CENTER, Align.CENTER, Align.MIN))
        fillet(gobox.faces().sort_by(Axis.Z)[-1].edges()+gobox.edges().filter_by(Axis.Z), gobox_radius+offset_by)
    part = gobox.part
    return part

def top_part():
    with BuildPart() as half_case:
        add(half_go(offset_by=box_wall))
        with BuildPart(mode=Mode.SUBTRACT):
            add(half_go())
        with BuildPart(Location((0,gobox_width/2,0))):
            add(tongue())
        with BuildPart(Location((0,-gobox_width/2-box_wall,0),(0,180,0)), mode=Mode.SUBTRACT):
            add(tongue(inside=True))
    part = half_case.part.rotate(Axis.Y, 180).move(Location((0,0,gobox_height/2+box_wall)))
    return part

def tongue(inside=False):
    adjustor = tolerance if inside else -tolerance
    with BuildPart() as lofted:
        with BuildPart() as layer1:
            with BuildSketch() as base:
                Rectangle(gobox_depth-gobox_radius*2+adjustor, gobox_height/4+adjustor, align=(Align.CENTER, Align.MIN))
                fillet(base.edges().sort_by(Axis.Y)[-1].vertices(), gobox_radius/2)
            with BuildSketch(Plane.XY.offset(box_wall/4)) as mid:
                Rectangle(gobox_depth-gobox_radius*2+adjustor, gobox_height/4+adjustor, align=(Align.CENTER, Align.MIN))
                fillet(mid.edges().sort_by(Axis.Y)[-1].vertices(), gobox_radius/2)
            loft()
        with BuildPart() as layer2:
            with BuildSketch(Plane.XY.offset(box_wall/4)) as base:
                Rectangle(gobox_depth-gobox_radius*2+adjustor, gobox_height/4+adjustor, align=(Align.CENTER, Align.MIN))
                fillet(base.edges().sort_by(Axis.Y)[-1].vertices(), gobox_radius/2)
            with BuildSketch(Plane.XY.offset(box_wall/2)) as mid:
                Rectangle(gobox_depth-gobox_radius*2+adjustor-box_wall/2, gobox_height/4+adjustor-box_wall/4, align=(Align.CENTER, Align.MIN))
                fillet(mid.edges().sort_by(Axis.Y)[-1].vertices(), gobox_radius/2-box_wall/8)
            loft()
        with BuildPart() as layer3:
            with BuildSketch(Plane.XY.offset(box_wall/2)) as base:
                Rectangle(gobox_depth-gobox_radius*2+adjustor-box_wall/2, gobox_height/4+adjustor-box_wall/4, align=(Align.CENTER, Align.MIN))
                fillet(base.edges().sort_by(Axis.Y)[-1].vertices(), gobox_radius/2-box_wall/8)
            with BuildSketch(Plane.XY.offset(box_wall*.75)) as mid:
                Rectangle(gobox_depth-gobox_radius*2+adjustor, gobox_height/4+adjustor, align=(Align.CENTER, Align.MIN))
                fillet(mid.edges().sort_by(Axis.Y)[-1].vertices(), gobox_radius/2)
            loft()
        with BuildPart() as layer4:
            with BuildSketch(Plane.XY.offset(box_wall*.75)) as base:
                Rectangle(gobox_depth-gobox_radius*2+adjustor, gobox_height/4+adjustor, align=(Align.CENTER, Align.MIN))
                fillet(base.edges().sort_by(Axis.Y)[-1].vertices(), gobox_radius/2)
            with BuildSketch(Plane.XY.offset(box_wall)) as mid:
                Rectangle(gobox_depth-gobox_radius*2+adjustor, gobox_height/4+adjustor, align=(Align.CENTER, Align.MIN))
                fillet(mid.edges().sort_by(Axis.Y)[-1].vertices(), gobox_radius/2)
            loft()


    part = lofted.part.rotate(Axis.X,-90)
    return part

#show(tongue2(),tongue().move(Location((0,20,0))))
    # with BuildPart() as shape:
    #     with BuildPart() as transition:
    #         with BuildSketch(Plane.XY.offset(box_wall/3)) as begin_transition:
    #             Rectangle(gobox_depth,gobox_width*2)
    #             fillet(begin_transition.vertices(), gobox_radius)
    #             offset(amount=box_wall/3+tolerance)
    #         with BuildSketch(Plane.XY.offset(box_wall*2/3)) as end_transition:
    #             Rectangle(gobox_depth,gobox_width*2)
    #             fillet(end_transition.vertices(), gobox_radius)
    #             offset(amount=box_wall*2/3+tolerance)
    #         loft()
    #     with BuildPart(transition.faces().sort_by(Axis.Z)[0]) as thin_top:
    #         with BuildSketch(Plane.XY.offset(box_wall/3)) as thin_top_sketch:
    #             Rectangle(gobox_depth,gobox_width*2)
    #             fillet(thin_top_sketch.vertices(), gobox_radius)
    #             offset(amount=box_wall/3+tolerance)
    #         extrude(amount=-box_wall/3)
    #     with BuildPart() as wide_base:
    #         with BuildSketch(transition.faces().sort_by(Axis.Z)[-1]) as wide_base_sketch:
    #             Rectangle(gobox_depth,gobox_width*2)
    #             fillet(wide_base_sketch.vertices(), gobox_radius)
    #             offset(amount=box_wall*2/3+tolerance)
    #         extrude(amount=box_wall/3)

    # part = shape.part
    # part.label = "slide lock"
    # return part

#########################################################
# with BuildPart() as lofted:
#     with BuildPart() as layer1:
#         with BuildSketch() as base:
#             Rectangle(5,5, align=(Align.CENTER, Align.MIN))
#         with BuildSketch(Plane.XY.offset(1)) as mid:
#             Rectangle(4,4, align=(Align.CENTER, Align.MIN))
#         loft()
#     with BuildPart() as layer2:
#         with BuildSketch(Plane.XY.offset(1)) as base:
#             Rectangle(4,4, align=(Align.CENTER, Align.MIN))
#         with BuildSketch(Plane.XY.offset(2)) as mid:
#             Rectangle(6,6, align=(Align.CENTER, Align.MIN))
#         loft()
# show(lofted)
#############################################################

def bottom_part() -> Part:
    with BuildPart() as bottom:
        add(top_part())
        with BuildPart(Location((0,gobox_width/2+box_wall,0), (45,0,0)), mode=Mode.SUBTRACT) as cut:
            Box(gobox_hook_width, gobox_depth/2, gobox_height)
        cut_edges = bottom.edges().filter_by_position(Axis.Y, minimum=gobox_width/2-gobox_radius+.01, maximum=gobox_width/2+gobox_radius).filter_by_position(Axis.Z, minimum=.01, maximum=gobox_radius-.01)
        fillet(cut_edges, bottom.part.max_fillet(cut_edges, max_iterations=100))
        
    part = bottom.part
    part.label = "bottom shell"
    return part

top_shell = top_part()
bottom_shell = bottom_part()
show(top_shell, bottom_shell.move(Location((gobox_depth+box_wall*3,0,0))))
export_stl(top_shell, '../stl/top_shell.stl')
export_stl(bottom_shell, '../stl/bottom_shell.stl')


# def shell_top() -> Part:
#     with BuildPart() as gobox:
#         with BuildPart(Plane.XY.offset(-gobox_height+gobox_radius)) as outer:
#             add(gobox_shape(box_wall))
#         with BuildPart(mode=Mode.SUBTRACT):
#             Box(gobox_depth*2,gobox_width*2,gobox_height,
#                 align=(Align.CENTER, Align.CENTER, Align.MAX))
#         with BuildPart(Plane.XY.offset(-gobox_height+gobox_radius+box_wall),
#                 mode=Mode.SUBTRACT):
#             add(gobox_shape())
#         with BuildPart(Location((0,(gobox_width/2-gobox_radius-box_wall),0), (-45,0,0)), mode=Mode.SUBTRACT):
#             Box(gobox_depth/2-gobox_radius/2,gobox_depth/3-gobox_radius/2,gobox_height, align=(Align.CENTER, Align.CENTER, Align.CENTER))
#         #fillet(gobox.edges(Select.LAST), gobox.part.max_fillet(gobox.edges(Select.LAST), max_iterations=100))
#         with BuildPart(mode=Mode.SUBTRACT) as cut:
#             add(cut_shape(outer=False))
#         with BuildPart(Location((0,gobox_width/2-box_wall*3,0)),
#                 mode=Mode.SUBTRACT):
#             Box(gobox_depth*2,gobox_width*2,gobox_height,
#                 align=(Align.CENTER, Align.MIN, Align.CENTER))
#     part = gobox.part.mirror(Plane.XY).move(Location((0,0,gobox_radius+box_wall*2)))
#     return part
# show(shell_top())

# lid = shell_top().move(Location((gobox_depth,0,0)))
# shell =shell_bottom().move(Location((-gobox_depth,0,0)))
# show(lid,shell)
# export_stl(shell, '../stl/shell.stl')
# export_stl(lid, '../stl/shell_lid.stl')
