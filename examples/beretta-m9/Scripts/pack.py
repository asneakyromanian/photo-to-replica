# Store package from a saved model (run headless on the file, never saves over it):
#   blender -b Final/m9_replica.blend --python Scripts/pack.py -- OUTDIR [RES]
# 1 bake the procedural finishes to PBR maps (pistol set, magazine set)  2 convert mm to real metres  3 save .blend  4 FBX, GLB, OBJ
import bpy, sys, os, math, time
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; RES = int(A[1]) if len(A) > 1 else 4096
TEX = OUT + "/Textures"; os.makedirs(TEX, exist_ok=True); T0 = time.time(); say = lambda *a: print("PACK", round(time.time() - T0), *a, flush=True)
sc = bpy.context.scene; vl = bpy.context.view_layer; sc.render.engine = "CYCLES"
pr = bpy.context.preferences.addons["cycles"].preferences
for dev in ("OPTIX", "CUDA"):
    try:
        pr.compute_device_type = dev; pr.get_devices()
        for d in pr.devices: d.use = d.type == dev
        if any(d.use for d in pr.devices): sc.cycles.device = "GPU"; break
    except Exception: pass
# neutral names for the store copy: no maker or model designation anywhere in the files
for c, n in (("M9_Replica", "Pistol"), ("M9_Accessories", "Display_Magazine")): bpy.data.collections[c].name = n
for o in bpy.data.objects: o.name = o.name.replace("M9_", "").replace("GRP_", "Group_"); o.data and setattr(o.data, "name", o.name)
SETS = {"ServicePistol": ("Pistol", RES), "ServicePistol_Magazine": ("Display_Magazine", RES // 2)}; FILE = "/ServicePistol_9mm"
allm = [o for o in bpy.data.objects if o.type == "MESH"]
# apply modifiers first so every format gets the same mesh
for o in allm:
    if o.modifiers:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(vl.depsgraph)); o.modifiers.clear(); o.data = me
    o.data.name = o.name
for name, (cn, res) in SETS.items():
    objs = [o for o in bpy.data.collections[cn].all_objects if o.type == "MESH"]
    for o in allm: o.hide_render = o not in objs
    for o in vl.objects: o.select_set(o in objs)
    vl.objects.active = objs[0]
    for o in objs:
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0012, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT"); say(name, "uv")
    mats = []
    for o in objs:
        for s in o.material_slots:
            if s.material and s.material not in mats: mats.append(s.material)
    sc.render.bake.margin = max(4, res // 512); maps = {}
    def target(im):
        for m in mats:
            nt = m.node_tree; t = nt.nodes.get("BAKE") or nt.nodes.new("ShaderNodeTexImage"); t.name = "BAKE"; t.image = im; nt.nodes.active = t
    for key, sock, smp in (("BaseColor", "Base Color", 32), ("Roughness", "Roughness", 4), ("Metallic", "Metallic", 1), ("Normal", None, 8)):
        im = bpy.data.images.new(f"{name}_{key}", res, res, alpha=False); im.colorspace_settings.name = "sRGB" if key == "BaseColor" else "Non-Color"; maps[key] = im; target(im); sc.cycles.samples = smp
        if sock is None:
            sc.render.bake.normal_space = "TANGENT"; bpy.ops.object.bake(type="NORMAL")
        else:
            keep = []
            for m in mats:
                nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output); em = nt.nodes.new("ShaderNodeEmission"); src = b.inputs[sock]
                if src.is_linked: nt.links.new(src.links[0].from_socket, em.inputs["Color"])
                else:
                    v = src.default_value; em.inputs["Color"].default_value = (*v[:3], 1) if hasattr(v, "__len__") else (v, v, v, 1)
                keep.append((nt, out, out.inputs["Surface"].links[0].from_socket, em)); nt.links.new(em.outputs[0], out.inputs["Surface"])
            bpy.ops.object.bake(type="EMIT")
            for nt, out, old, em in keep: nt.links.new(old, out.inputs["Surface"]); nt.nodes.remove(em)
        im.filepath_raw = f"{TEX}/{name}_{key}.png"; im.file_format = "PNG"; im.save(); say(name, key)
    bm = bpy.data.materials.new(name); bm.use_nodes = True; nt = bm.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(b.outputs[0], out.inputs[0]); b.location = (-300, 0)
    for k, (key, sock) in enumerate((("BaseColor", "Base Color"), ("Metallic", "Metallic"), ("Roughness", "Roughness"), ("Normal", None))):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = maps[key]; t.location = (-900, 300 - 290 * k)
        if sock: nt.links.new(t.outputs["Color"], b.inputs[sock])
        else: n = nt.nodes.new("ShaderNodeNormalMap"); n.location = (-560, -560); nt.links.new(t.outputs["Color"], n.inputs["Color"]); nt.links.new(n.outputs[0], b.inputs["Normal"])
    for o in objs: o["set"] = name
for o in allm:
    o.data.materials.clear(); o.data.materials.append(bpy.data.materials[o["set"]]); del o["set"]; o.hide_render = False
    for p in o.data.polygons: p.material_index = 0
for m in list(bpy.data.materials):
    if m.name not in SETS: bpy.data.materials.remove(m)
# real-world metres, no scaled parents; the pistol stands on z = 0
G = -min((o.matrix_world @ v.co).z for o in allm for v in o.data.vertices); S = Matrix.Scale(0.001, 4); L = Matrix.Translation((-0.1085, 0, G * 0.001))
objs = [o for o in bpy.data.objects if o.type in ("MESH", "EMPTY")]; W = {o: o.matrix_world.translation.copy() for o in objs}
depth = lambda o: 0 if not o.parent else 1 + depth(o.parent)
for o in allm: o.data.transform(S)
for o in sorted(objs, key=depth):
    o.matrix_parent_inverse = Matrix.Identity(4); w = L @ (W[o] * 0.001); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1); o.location = w - (L @ (W[o.parent] * 0.001)) if o.parent else w
    if o.type == "EMPTY": o.empty_display_size *= 0.001
sc.unit_settings.system = "METRIC"; sc.unit_settings.scale_length = 1.0; sc.unit_settings.length_unit = "MILLIMETERS"; vl.update()
bpy.ops.outliner.orphans_purge(do_recursive=True)
P = [o.matrix_world @ v.co for o in bpy.data.collections["Pistol"].all_objects if o.type == "MESH" for v in o.data.vertices]
say("size m", [round(max(p[i] for p in P) - min(p[i] for p in P), 4) for i in range(3)], "tris", sum(len(p.vertices) - 2 for o in allm for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT + FILE + ".blend", relative_remap=True, compress=True); bpy.ops.file.make_paths_relative()
for im in bpy.data.images:
    if im.filepath: say("image path", im.filepath)
bpy.ops.wm.save_mainfile(compress=True)
for o in vl.objects: o.select_set(o in objs)
bpy.ops.export_scene.gltf(filepath=OUT + FILE + ".glb", use_selection=True, export_format="GLB"); say("glb")
bpy.ops.export_scene.fbx(filepath=OUT + FILE + ".fbx", use_selection=True, object_types={"MESH", "EMPTY"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="FACE", use_tspace=False, path_mode="RELATIVE", add_leaf_bones=False, bake_anim=False); say("fbx")
bpy.ops.wm.obj_export(filepath=OUT + FILE + ".obj", export_selected_objects=True, export_materials=True, export_pbr_extensions=True, path_mode="RELATIVE", export_triangulated_mesh=False); say("obj"); say("done")
