# exec inside Blender: a shaded orthographic close-up framed exactly like one detail panel of the reference,
# so pair.py can put the two side by side. Globals (mm):
#   COLL_NAME, TARGET (x, y, z) panel centre on the surface, WIDTH_MM panel width, ASPECT width/height of the panel,
#   SIDE "left" (+Y) | "right" (-Y) | "top" | "front" | "rear", OUT png path, ENGINE optional ("CYCLES" default),
#   SAMPLES optional (default 64), TILT optional degrees (raise the camera to catch top chamfers),
#   WORLD optional surround strength (default 3.0: right for dark polymer/steel; ~1 for wood or light finishes),
#   LIGHT optional multiplier on the three area lights (default 1.0), VIEW optional view transform ("AgX" default),
#   LIGHTS optional per-light multipliers {"front": f, "top": t, "rim": r} to match the reference's key direction,
#   TRANSPARENT optional: alpha background (the surround still lights the part), so pairs can sit on the sheet's paper
#   SKY optional (horizon, zenith) surround multipliers: a studio that is dim at eye level and bright overhead, so
#   metal side faces (which mirror the horizon) darken while diffuse parts (wood) still get light from above
# Bright soft surround + a large front softbox + a rim, like a product photo: steel needs something to reflect.
import bpy, math
from mathutils import Vector

g = globals()
sc = bpy.context.scene
keep = dict(engine=sc.render.engine, vt=sc.view_settings.view_transform, rx=sc.render.resolution_x,
            ry=sc.render.resolution_y, pct=sc.render.resolution_percentage, film=sc.render.film_transparent,
            path=sc.render.filepath)
try:
    sc.render.engine = g.get("ENGINE", "CYCLES")
except TypeError as e:
    print("engine:", e)
if sc.render.engine == "CYCLES":
    sc.cycles.samples = g.get("SAMPLES", 64); sc.cycles.use_denoising = True
sc.view_settings.view_transform = g.get("VIEW", "AgX")
members = set(bpy.data.collections[g["COLL_NAME"]].all_objects)
hidden = [o for o in sc.objects if (o.type == "LIGHT" or (o.type in ("MESH", "CURVE") and o not in members)) and not o.hide_render]
for o in hidden:
    o.hide_render = True
tgt = Vector(g["TARGET"])
d = {"left": (0, 1, 0), "right": (0, -1, 0), "top": (0, 0, 1), "front": (1, 0, 0), "rear": (-1, 0, 0)}[g.get("SIDE", "left")]
d = Vector(d)
if g.get("DIR"): d = Vector(g["DIR"]).normalized()      # any view: direction from the target towards the camera
if g.get("TILT"):
    t = math.radians(g["TILT"]); d = (d * math.cos(t) + Vector((0, 0, 1)) * math.sin(t)).normalized()
old_world = sc.world
w = bpy.data.worlds.get("DR_World") or bpy.data.worlds.new("DR_World")
sc.world = w; w.use_nodes = True; wn = w.node_tree
wn.nodes.clear()
bg = wn.nodes.new("ShaderNodeBackground"); wo = wn.nodes.new("ShaderNodeOutputWorld")
wn.links.new(bg.outputs[0], wo.inputs[0])
bg.inputs[1].default_value = g.get("WORLD", 3.0)
if g.get("SKY"):
    h, zn = g["SKY"]
    tc_ = wn.nodes.new("ShaderNodeTexCoord"); sp = wn.nodes.new("ShaderNodeSeparateXYZ")
    mr = wn.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.1; mr.inputs["From Max"].default_value = 0.9
    mr.inputs["To Min"].default_value = h; mr.inputs["To Max"].default_value = zn
    cb = wn.nodes.new("ShaderNodeCombineColor")
    wn.links.new(tc_.outputs["Generated"], sp.inputs[0]); wn.links.new(sp.outputs["Z"], mr.inputs["Value"])
    for i in range(3):
        wn.links.new(mr.outputs["Result"], cb.inputs[i])
    wn.links.new(cb.outputs[0], bg.inputs[0])
else:
    bg.inputs[0].default_value = (1, 1, 1, 1)
W = g["WIDTH_MM"]
made = []


def light(name, direction, dist, size, power):
    ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
    if ob.name not in sc.collection.objects:
        sc.collection.objects.link(ob)
    ob.data.shape = "DISK"; ob.data.size = size
    ob.data.energy = power * g.get("LIGHT", 1.0) * g.get("LIGHTS", {}).get(name[3:].lower(), 1.0)
    ob.location = tgt + Vector(direction).normalized() * dist
    ob.rotation_euler = (tgt - ob.location).to_track_quat("-Z", "Y").to_euler()
    ob.hide_render = False; made.append(ob)


up = Vector(g["UP"]).normalized() if g.get("UP") else Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
light("DR_Front", d + up * 0.15, 6 * W, 16 * W, 120 * W * W)
light("DR_Top", d * 0.5 + up, 5 * W, 5 * W, 70 * W * W)
light("DR_Rim", -d.cross(up) * 0.8 + d * 0.5 + up * 0.6, 6 * W, 2 * W, 100 * W * W)
cam = bpy.data.objects.get("DetailCam") or bpy.data.objects.new("DetailCam", bpy.data.cameras.new("DetailCam"))
if cam.name not in sc.collection.objects:
    sc.collection.objects.link(cam)
cam.data.type = "ORTHO"; cam.data.ortho_scale = W; cam.data.clip_start = 1; cam.data.clip_end = 40 * W
cam.location = tgt + d * 20 * W
cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y" if abs(d.z) < 0.9 else "X").to_euler()
if g.get("UP"):                                          # roll the camera so this direction points up in the picture
    f_ = -d.normalized(); r_ = f_.cross(Vector(g["UP"])).normalized(); u_ = r_.cross(f_); cam.rotation_euler = __import__("mathutils").Matrix((r_, u_, -f_)).transposed().to_euler()
keep_cam = sc.camera; sc.camera = cam
sc.render.resolution_x = 1400; sc.render.resolution_y = int(1400 / g.get("ASPECT", 1.25))
sc.render.resolution_percentage = 100; sc.render.film_transparent = bool(g.get("TRANSPARENT", False))
sc.render.image_settings.color_mode = "RGBA" if g.get("TRANSPARENT") else "RGB"
sc.render.filepath = g["OUT"]
try:
    bpy.ops.render.render(write_still=True)
finally:
    sc.camera = keep_cam
    sc.render.engine = keep["engine"]; sc.view_settings.view_transform = keep["vt"]
    sc.render.resolution_x, sc.render.resolution_y = keep["rx"], keep["ry"]
    sc.render.resolution_percentage = keep["pct"]; sc.render.film_transparent = keep["film"]
    sc.render.filepath = keep["path"]
    sc.world = old_world
    for o in made:
        o.hide_render = True
    for o in hidden:
        o.hide_render = False
print("rendered", g["OUT"])
