# Roblox version:  blender -b HIGH.blend --python roblox.py -- LOW.blend OUTDIR [RES]
# one mesh per moving part (under 20,000 triangles each), all fine detail baked from the detailed model into three PBR sets. Works in mm, exports metres.
import bpy, sys, os, math, time
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]; LOWF, OUT = A[:2]; RES = int(A[2]) if len(A) > 2 else 4096; T0 = time.time(); say = lambda *a: print("RBX", round(time.time() - T0), *a, flush=True)
TEX = OUT + "/Textures"; os.makedirs(TEX, exist_ok=True); sc = bpy.context.scene; vl = bpy.context.view_layer; sc.render.engine = "CYCLES"
pr = bpy.context.preferences.addons["cycles"].preferences
for dev in ("OPTIX", "CUDA"):
    try:
        pr.compute_device_type = dev; pr.get_devices()
        for d in pr.devices: d.use = d.type == dev
        if any(d.use for d in pr.devices): sc.cycles.device = "GPU"; break
    except Exception: pass
PARTS = {"Slide": (["Slide", "GuideCap", "SlidePin", "FrontSight", "FrontDot", "RearSight", "RearMark", "SafetyL", "SafetyR", "SafetyDotRed"], "A"), "Barrel": (["Barrel"], "A"),
         "Frame": (["Frame", "Pins", "Core"], "B"), "TriggerGuard": (["TriggerGuard"], "B"), "Trigger": (["Trigger"], "B"), "Hammer": (["Hammer"], "B"), "SlideStop": (["SlideStop"], "B"), "TakedownLever": (["TakedownLever"], "B"), "MagButton": (["MagButton", "MagButtonR"], "B"),
         "GripLeft": (["GripL", "GripScrewL1", "GripScrewL2"], "C"), "GripRight": (["GripR", "GripScrewR1", "GripScrewR2"], "C"), "Magazine": (["Magazine", "MagInsert", "MagFoot", "MagCore"], "C")}
NAMES = {"A": "ServicePistol_Metal", "B": "ServicePistol_Frame", "C": "ServicePistol_GripMag"}
with bpy.data.libraries.load(LOWF) as (src, dst): dst.objects = [n for n in src.objects if n.startswith("M9_")]
LOW = {o.name.split(".")[0][3:]: o for o in dst.objects if o and o.type == "MESH"}; HIGH = {o.name[3:]: o for o in bpy.data.objects if o.type == "MESH" and o.name in sc.objects and o not in dst.objects}
low_coll = bpy.data.collections.new("Pistol_Roblox"); sc.collection.children.link(low_coll); dx = 30 - 255
from_mag = lambda n: Matrix.Translation((dx, 0, 0)) if n.startswith("Mag") and "Button" not in n else Matrix()
for n in ("MagFloor", "Baseplate", "BaseplatePin"): bpy.data.objects.remove(HIGH.pop(n)); LOW.pop(n)
vl.update()
for n, o in HIGH.items(): w = from_mag(n) @ o.matrix_world; o.parent = None; o.matrix_world = w
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
for n, o in LOW.items():
    low_coll.objects.link(o); vl.update(); o.parent = None; o.modifiers.new("t", "TRIANGULATE").keep_custom_normals = True       # keeps the exact normals of the build
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); me.transform(HIGH[n].matrix_world); o.matrix_world = Matrix(); o.data = me; me.materials.clear()
say("low parts", {n: tris(o) for n, o in LOW.items()})
final = {}
for name, (src_, st) in PARTS.items():
    for o in vl.objects: o.select_set(False)
    obs = [LOW[n] for n in src_]; before = {tuple(round(c, 3) for c in o.data.vertices[l.vertex_index].co) + (p.index,): o.data.corner_normals[l.index].vector.copy() for o in obs[:1] for p in o.data.polygons for l in [o.data.loops[p.loop_start]]}
    for o in obs: o.select_set(True)
    vl.objects.active = obs[0]; bpy.ops.object.join() if len(obs) > 1 else None; o = obs[0]; o.name = name; o.data.name = name
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.uv_layers.new(name="UVMap")
    now = [(o.data.corner_normals[p.loop_start].vector, before.get(tuple(round(c, 3) for c in o.data.vertices[o.data.loops[p.loop_start].vertex_index].co) + (p.index,))) for p in o.data.polygons]
    now = [a.angle(b, 0) for a, b in now if b]; final[name] = o
    say(name, "triangles", tris(o), "normals kept", f"{sum(a < 0.02 for a in now) / max(1, len(now)):.0%} of {len(now)}"); assert tris(o) < 20000
sc.render.bake.margin = max(4, RES // 256)
for st, sn in NAMES.items():
    objs = [final[n] for n, v in PARTS.items() if v[1] == st]
    for o in vl.objects: o.select_set(o in objs)
    vl.objects.active = objs[0]; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0015, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(rotate=True, margin=0.0015); bpy.ops.object.mode_set(mode="OBJECT")
    area = sum(abs(sum(a.x * b.y - b.x * a.y for a, b in zip(u, u[1:] + u[:1]))) / 2 for o in objs for p in o.data.polygons for u in [[o.data.uv_layers[0].data[i].uv for i in p.loop_indices]]); say(sn, "uv fill", round(area, 2))
    mat = bpy.data.materials.new(sn); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(b.outputs[0], out.inputs[0]); tn = {}
    for key in ("BaseColor", "Metallic", "Roughness", "Normal"):
        im = bpy.data.images.new(f"{sn}_{key}", RES, RES, alpha=False); im.colorspace_settings.name = "sRGB" if key == "BaseColor" else "Non-Color"; im.generated_color = (0.5, 0.5, 1, 1) if key == "Normal" else (0.02, 0.02, 0.02, 1) if key == "BaseColor" else (0.6, 0.6, 0.6, 1)
        t = tn[key] = nt.nodes.new("ShaderNodeTexImage"); t.image = im
    for o in objs: o.data.materials.clear(); o.data.materials.append(mat)
    sc.render.bake.use_selected_to_active = True; sc.render.bake.cage_extrusion = 0.6; sc.render.bake.max_ray_distance = 1.6; sc.render.bake.use_clear = False; sc.render.bake.normal_space = "TANGENT"
    for key, sock, smp in (("BaseColor", "Base Color", 24), ("Roughness", "Roughness", 4), ("Metallic", "Metallic", 1), ("Normal", None, 12)):
        nt.nodes.active = tn[key]; sc.cycles.samples = smp; keep = []
        for m in {s.material for h in HIGH.values() for s in h.material_slots if s.material} if sock else ():
            q = m.node_tree; pb = next(n for n in q.nodes if n.type == "BSDF_PRINCIPLED"); mo = next(n for n in q.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output); em = q.nodes.new("ShaderNodeEmission"); s = pb.inputs[sock]
            if s.is_linked: q.links.new(s.links[0].from_socket, em.inputs["Color"])
            else: v = s.default_value; em.inputs["Color"].default_value = (*v[:3], 1) if hasattr(v, "__len__") else (v, v, v, 1)
            keep.append((q, mo, mo.inputs["Surface"].links[0].from_socket, em)); q.links.new(em.outputs[0], mo.inputs["Surface"])
        for o in objs:
            for f in final.values(): f.hide_render = f is not o
            o.visible_shadow = False                                        # the low mesh must not darken the cavity shading of the detailed one
            for x in vl.objects: x.select_set(x is o or x in [HIGH[n] for n in PARTS[o.name][0]])
            vl.objects.active = o; bpy.ops.object.bake(type="EMIT" if sock else "NORMAL")
        for q, mo, old, em in keep: q.links.new(old, mo.inputs["Surface"]); q.nodes.remove(em)
        im = tn[key].image
        if key == "Normal":                                                 # hidden inside faces that saw the back of a surface: make them flat
            import numpy as np
            px = np.empty(RES * RES * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(-1, 4); bad = px[:, 2] < 0.52; px[bad, :3] = (0.5, 0.5, 1); im.pixels.foreach_set(px.ravel()); im.update(); say("flattened", f"{bad.mean():.1%}")
        im.filepath_raw = f"{TEX}/{sn}_{key}.png"; im.file_format = "PNG"; im.save(); say(sn, key)
    for key, s in (("BaseColor", "Base Color"), ("Metallic", "Metallic"), ("Roughness", "Roughness")): nt.links.new(tn[key].outputs["Color"], b.inputs[s])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tn["Normal"].outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
for o in [o for o in bpy.data.objects if o not in final.values()]: bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c is not low_coll: bpy.data.collections.remove(c)
PIV = {"Trigger": (92.5, 0, -15), "Hammer": (31, 0, 3.7), "SlideStop": (92.8, 13, -5.9), "TakedownLever": (117, 12, -6.5), "MagButton": (63.3, 0, -43.3), "Slide": (110, 0, 14), "Barrel": (155, 0, 17.3), "Frame": (108.5, 0, -40), "TriggerGuard": (98, 0, -35), "GripLeft": (41, 14, -50), "GripRight": (41, -14, -50), "Magazine": (43, 0, -56)}
M = Matrix.Scale(0.001, 4) @ Matrix.Translation((-108.5, 0, 0))
for n, o in final.items(): o.hide_render = False; o.visible_shadow = True; p = M @ Vector(PIV[n]); o.data.transform(Matrix.Translation(-p) @ M); o.location = p
bpy.ops.outliner.orphans_purge(do_recursive=True); sc.unit_settings.system = "METRIC"; sc.unit_settings.scale_length = 1; vl.update()
P = [o.matrix_world @ v.co for o in final.values() for v in o.data.vertices]; say("size m", [round(max(p[i] for p in P) - min(p[i] for p in P), 4) for i in range(3)], "total triangles", sum(tris(o) for o in final.values()))
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/ServicePistol_Roblox.blend", compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
for o in vl.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT + "/ServicePistol_Roblox.glb", use_selection=True, export_format="GLB"); say("done")
