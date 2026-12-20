# rigid sub-assemblies on one handle each; movable parts separate with their origin on the pivot
import bpy
from mathutils import Vector, Matrix
def pivot(n, p):
    o = bpy.data.objects[n]; p = Vector(p); o.data.transform(Matrix.Translation(-p)); o.location = p
GUN = {"1_Slide": ["M9_Slide", "M9_GuideCap", "M9_SlidePin", "M9_FrontSight", "M9_FrontDot", "M9_RearSight", "M9_RearMark", "M9_SafetyL", "M9_SafetyR", "M9_SafetyDotRed"],
       "2_Frame": ["M9_Frame", "M9_TriggerGuard", "M9_Pins", "M9_Core", "M9_MagFloor"],
       "3_Barrel": ["M9_Barrel"],
       "5_Controls (separate)": ["M9_Trigger", "M9_Hammer", "M9_SlideStop", "M9_TakedownLever", "M9_MagButton", "M9_MagButtonR"],
       "6_Grips_and_Screws (separate)": ["M9_GripL", "M9_GripR", "M9_GripScrewL1", "M9_GripScrewL2", "M9_GripScrewR1", "M9_GripScrewR2"]}
SIDE = {"4_Magazine": ["M9_Magazine", "M9_MagInsert", "M9_MagCore", "M9_MagFoot", "M9_Baseplate", "M9_BaseplatePin"]}
def group(g):
    O = bpy.data.objects; bx, bz = g["BUTTON"]; y = g["HY"]
    P = {"M9_Trigger": (92.5, 0, -15), "M9_Hammer": (31, 0, 3.7), "M9_SlideStop": (92.8, 13, -5.9), "M9_TakedownLever": (117, 12, -6.5), "M9_MagButton": (bx, 13, bz), "M9_MagButtonR": (bx, -13, bz),
         "M9_SafetyL": (40.3, 12, 17.2), "M9_SafetyR": (40.3, -12, 17.2), "M9_GripL": (41, 14, -50), "M9_GripR": (41, -14, -50)}
    for n, s in (("L", 1), ("R", -1)):
        for i, (x, z) in enumerate(g["SCREWS"][n]): P[f"M9_GripScrew{n}{i + 1}"] = (x, s * y, z)
    for n, p in P.items(): pivot(n, p)
    def empty(n, loc, c, size):
        e = O.new(n, None); e.empty_display_type = "PLAIN_AXES"; e.empty_display_size = size; e.location = loc; e.hide_render = True; c.objects.link(e); return e
    def attach(o, parent):
        bpy.context.view_layer.update(); w = o.matrix_world.copy(); o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted(); o.matrix_world = w
    rep, acc = bpy.data.collections["M9_Replica"], bpy.data.collections["M9_Accessories"]
    master = empty("GRP_Pistol", (108, 0, -111), rep, 22)
    for top, G in ((rep, GUN), (acc, SIDE)):
        for cn, names in G.items():
            c = bpy.data.collections.new(cn); top.children.link(c); h = None
            if cn[0] in "1234":
                h = empty("GRP_" + cn[2:], {"1": (110, 0, 14), "2": (110, 0, -6), "3": (170, 0, 17.3), "4": (255, 0, -111)}[cn[0]], c, 10)
                if cn[0] != "4": attach(h, master)
            for n in names:
                o = O[n]; top.objects.unlink(o); c.objects.link(o); attach(o, h or master)
    return [o.name for c in (rep, acc) for o in c.objects if o.type != "EMPTY"]
