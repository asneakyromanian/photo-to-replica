# one material per finish: dark blued steel (slide, barrel), matte dark frame, black polymer, white and red marks
import bpy, math
exec(open(__import__("os").path.expanduser("~/.claude/skills/refmatch-hard-surface/scripts/hs_lib.py")).read(), globals())
def assign():
    blued = finish("M9_BluedSteel", "#303337", 0.85, (0.28, 0.40), bump_scale=5.0, bump_strength=0.03, grain=(0.04, 3, 3), cavity=0.45, edge_radius=0.4)
    barrel = finish("M9_BarrelSteel", "#33363A", 0.9, (0.26, 0.36), bump_scale=5.0, bump_strength=0.02, grain=(0.04, 3, 3), cavity=0.4, edge_radius=0.3)
    matte = finish("M9_FrameFinish", "#2B2C2D", 0.6, (0.42, 0.54), bump_scale=3.0, bump_strength=0.05, cavity=0.45, edge_radius=0.5)
    fine = finish("M9_ControlSteel", "#282A2C", 0.8, (0.32, 0.44), bump_scale=4.0, bump_strength=0.03, cavity=0.45, edge_radius=0.3)
    poly = finish("M9_GripPolymer", "#0B0C0C", 0.0, (0.52, 0.64), bump_scale=2.5, bump_strength=0.10, cavity=0.45, edge_radius=0.4)
    black = finish("M9_Recess", "#050505", 0.0, 0.9); red = finish("M9_RedDot", "#A01818", 0.0, 0.4); white = finish("M9_WhiteMark", "#DDDDD6", 0.0, 0.5)
    for cn in ("M9_Replica", "M9_Accessories"):
        for o in bpy.data.collections[cn].all_objects:
            if o.type != "MESH": continue
            n = o.name[3:]
            set_mat(o, red if "DotRed" in n else white if n in ("FrontDot", "RearMark") else poly if n in ("GripL", "GripR", "MagFloor", "Baseplate", "BaseplatePin") else barrel if n == "Barrel" else
                    matte if n in ("Frame", "TriggerGuard") else black if n in ("Core", "MagCore") else blued if n in ("Slide", "RearSight", "FrontSight", "Magazine", "MagInsert", "MagFoot") else fine)
    add_mat_where(bpy.data.objects["M9_Slide"], black, lambda p: 109.4 < p.center.x < 117.6 and 9.9 < p.center.z < 16.5 and 7.9 < abs(p.center.y) < 12)      # shadow pockets beside the barrel
    add_mat_where(bpy.data.objects["M9_Barrel"], black, lambda p: 150 < p.center.x < 215.9 and math.hypot(p.center.y, p.center.z - 17.3) < 5.25)
