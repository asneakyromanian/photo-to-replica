# store pictures, rendered from the packaged file (metres, baked textures):  blender -b ServicePistol_9mm.blend --python store_shots.py -- OUTDIR [shot...]
import bpy, sys, math
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; ONLY = A[1:]
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 96; sc.cycles.use_denoising = True
pr = bpy.context.preferences.addons["cycles"].preferences
for dev in ("OPTIX", "CUDA"):
    try:
        pr.compute_device_type = dev; pr.get_devices()
        for d in pr.devices: d.use = d.type == dev
        if any(d.use for d in pr.devices): sc.cycles.device = "GPU"; break
    except Exception: pass
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100; sc.view_settings.view_transform = "AgX"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 93
w = bpy.data.worlds.new("Store"); sc.world = w; w.use_nodes = True; N = w.node_tree; N.nodes.clear(); n = N.nodes.new
out = n("ShaderNodeOutputWorld"); mix = n("ShaderNodeMixShader"); lp = n("ShaderNodeLightPath"); amb = n("ShaderNodeBackground"); bg = n("ShaderNodeBackground"); tc = n("ShaderNodeTexCoord"); ramp = n("ShaderNodeValToRGB"); mp = n("ShaderNodeMapping"); gr = n("ShaderNodeTexGradient")
amb.inputs[0].default_value = (0.55, 0.6, 0.68, 1); amb.inputs[1].default_value = 0.35; gr.gradient_type = "SPHERICAL"; mp.inputs["Location"].default_value = (-0.9, -0.85, 0); mp.inputs["Scale"].default_value = (1.8, 1.7, 0)
ramp.color_ramp.elements[0].color = (0.012, 0.013, 0.016, 1); ramp.color_ramp.elements[1].color = (0.15, 0.16, 0.18, 1); ramp.color_ramp.elements[1].position = 0.9
L = N.links.new; L(tc.outputs["Window"], mp.inputs[0]); L(mp.outputs[0], gr.inputs[0]); L(gr.outputs[0], ramp.inputs[0]); L(ramp.outputs[0], bg.inputs[0]); L(lp.outputs["Is Camera Ray"], mix.inputs[0]); L(amb.outputs[0], mix.inputs[1]); L(bg.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs[0])
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = 0.005; cam.data.sensor_width = 36
gun = [o for o in bpy.data.collections["Pistol"].all_objects if o.type == "MESH"]; mag = [o for o in bpy.data.collections["Display_Magazine"].all_objects if o.type == "MESH"]
bb = lambda obs: [[f((o.matrix_world @ v.co)[i] for o in obs for v in o.data.vertices) for i in range(3)] for f in (min, max)]
lo, hi = bb(gun); C = (Vector(lo) + Vector(hi)) / 2; ml, mh = bb(mag); MC = (Vector(ml) + Vector(mh)) / 2
V = lambda x, z: Vector(((x - 108.5) / 1000, 0, (z + 111) / 1000))                     # build coordinates (mm) -> scene
lights = []
def light(frm, to, size, watts, col=(1, 1, 1)):
    d = bpy.data.lights.new("L", "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y = size; d.energy = watts; d.color = col; o = bpy.data.objects.new("L", d); sc.collection.objects.link(o); o.location = frm; o.rotation_euler = (Vector(to) - Vector(frm)).to_track_quat("-Z", "Y").to_euler(); lights.append(o)
def shoot(name, target, dirn, dist, lens, show, fstop=None):
    if ONLY and name not in ONLY: return
    for o in gun + mag: o.hide_render = o not in show
    d = Vector(dirn).normalized(); t = Vector(target); cam.location = t + d * dist; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
    for o in lights: bpy.data.objects.remove(o)
    lights.clear(); r = d.cross(Vector((0, 0, 1))).normalized(); up = Vector((0, 0, 1))        # light rig follows the camera
    light(t + up * .55 + d * .15 + r * .10, t, (.9, .30), 13); light(t - r * .6 + d * .35 + up * .12, t, (.16, .8), 6, (1, .95, .88)); light(t + r * .65 - d * .12 + up * .1, t, (.14, .9), 8, (.82, .9, 1)); light(t + d * .7 - up * .25, t, (.9, .25), 1.6)
    sc.render.filepath = f"{OUT}/{name}.jpg"; bpy.ops.render.render(write_still=True); print("SHOT", name, flush=True)
shoot("01_hero", C + Vector((0.004, 0, 0)), (0.62, 1, 0.22), 0.62, 70, gun)
shoot("02_left", C, (0, 1, 0), 1.2, 148, gun)
shoot("03_right", C, (0, -1, 0), 1.2, 148, gun)
shoot("04_rear_angle", C, (-0.75, -1, 0.35), 0.72, 70, gun)
shoot("05_grip_and_button", V(60, -42), (0.25, 1, 0.12), 0.40, 100, gun)
shoot("06_slide_and_safety", V(62, 10), (-0.35, 1, 0.45), 0.40, 100, gun)
shoot("07_muzzle", V(185, 5), (1, 0.75, 0.22), 0.42, 85, gun)
shoot("08_magazine", MC, (0.5, -1, 0.35), 0.48, 75, mag)
# parts laid apart: every handle moves by itself, loose parts step out sideways
mv = {"Group_Slide": (0, 0, .045), "Group_Barrel": (.012, 0, .024), "GripL": (-.01, .05, -.004), "GripR": (-.01, -.05, -.004), "Trigger": (.004, 0, -.052), "Hammer": (-.034, 0, .012), "SlideStop": (0, .045, 0), "TakedownLever": (.004, .045, 0), "MagButton": (.012, .06, 0), "MagButtonR": (0, -.04, 0)}
mv |= {f"GripScrew{k}{i}": (-.01, (.085 if k == "L" else -.085), -.004) for k in "LR" for i in (1, 2)}
for n_, d in mv.items(): bpy.data.objects[n_].location += Vector(d)
bpy.context.view_layer.update(); shoot("09_parts", C + Vector((0, 0, .012)), (0.85, 1, 0.32), 0.78, 66, gun)
for n_, d in mv.items(): bpy.data.objects[n_].location -= Vector(d)
# wireframe on clay
m = bpy.data.materials.new("Wire"); m.use_nodes = True; T = m.node_tree; b = next(x for x in T.nodes if x.type == "BSDF_PRINCIPLED"); wf = T.nodes.new("ShaderNodeWireframe"); wf.use_pixel_size = True; wf.inputs[0].default_value = 0.7; mx = T.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
cs = [s for s in mx.inputs if s.type == "RGBA"]; cs[0].default_value = (.45, .46, .48, 1); cs[1].default_value = (.02, .05, .09, 1); T.links.new(wf.outputs[0], mx.inputs[0]); T.links.new(next(s for s in mx.outputs if s.type == "RGBA"), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.6
bpy.context.view_layer.material_override = m; shoot("10_wireframe", C + Vector((0.004, 0, 0)), (0.62, 1, 0.22), 0.62, 70, gun)
