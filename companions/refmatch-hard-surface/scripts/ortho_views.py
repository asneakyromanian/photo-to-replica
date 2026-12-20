# exec inside Blender with these globals set (all mm, same frame as hs_lib: X length, Y left, Z up):
#   COLL_NAME  collection to render          CENTER (x, y, z) centre of the object
#   ORTHO      ortho_scale covering the longest side plus a margin       OUT folder for <view>.png
#   ONLY       optional list of view names    RES optional square resolution (default 1200)
# Renders flat Workbench silhouettes on transparent film: left, right, front, rear, top.
# "left" looks at the +Y side (camera on +Y). Swap names if the sheet labels sides the other way.
import bpy, math, os

g = globals()
C = g["CENTER"]; D = 10 * g["ORTHO"]
VIEWS = {
    "left":  ((C[0], C[1] + D, C[2]), (90, 0, 180)),
    "right": ((C[0], C[1] - D, C[2]), (90, 0, 0)),
    "front": ((C[0] + D, C[1], C[2]), (90, 0, 90)),
    "rear":  ((C[0] - D, C[1], C[2]), (90, 0, -90)),
    "top":   ((C[0], C[1], C[2] + D), (0, 0, 180)),
}
os.makedirs(g["OUT"], exist_ok=True)
sc = bpy.context.scene
cam = bpy.data.objects.get("RefViewCam") or bpy.data.objects.new("RefViewCam", bpy.data.cameras.new("RefViewCam"))
if cam.name not in sc.collection.objects:
    sc.collection.objects.link(cam)
cam.data.type = "ORTHO"; cam.data.ortho_scale = g["ORTHO"]; cam.data.clip_start = 1; cam.data.clip_end = 4 * D
keep = dict(engine=sc.render.engine, cam=sc.camera, rx=sc.render.resolution_x, ry=sc.render.resolution_y,
            pct=sc.render.resolution_percentage, film=sc.render.film_transparent, path=sc.render.filepath)
members = set(bpy.data.collections[g["COLL_NAME"]].all_objects)
hidden = [o for o in sc.objects if o.type in ("MESH", "CURVE") and o not in members and not o.hide_render]
for o in hidden:
    o.hide_render = True
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "SINGLE"; sh.single_color = (0.5, 0.5, 0.5)
sh.show_cavity = True; sh.cavity_type = "BOTH"
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = g.get("RES", 1200); sc.render.resolution_percentage = 100
sc.camera = cam
try:
    for name, (loc, rot) in VIEWS.items():
        if g.get("ONLY") and name not in g["ONLY"]:
            continue
        cam.location = loc; cam.rotation_euler = [math.radians(a) for a in rot]
        sc.render.filepath = os.path.join(g["OUT"], name + ".png")
        bpy.ops.render.render(write_still=True)
finally:
    sc.render.engine = keep["engine"]; sc.camera = keep["cam"]
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = keep["rx"], keep["ry"], keep["pct"]
    sc.render.film_transparent = keep["film"]; sc.render.filepath = keep["path"]
    for o in hidden:
        o.hide_render = False
print("rendered views to", g["OUT"])
