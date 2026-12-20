# Headless bake + export, run on a COPY of the .blend:
#   blender -b model.blend --python bake_export.py -- OUTDIR RES SAMPLES COLLECTION [ASSET_NAME]
# Bakes the collection's procedural materials into one texture set (own Smart-UV atlas, RES x RES):
# BaseColor (with the AO cavity term), Roughness, Metallic, tangent-space Normal. Swaps in "<Asset>_Baked",
# saves <Asset>_baked.blend, exports <Asset>.glb and <Asset>.fbx (objects as they sit; parent them to an
# hs_lib.make_root() empty first so mm come out as metres). glTF cannot carry procedural nodes: bake first.
import bpy, sys, os, math, time

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, RES, SAMPLES, COLL = argv[0], int(argv[1]), int(argv[2]), argv[3]
NAME = argv[4] if len(argv) > 4 else COLL
TEX = os.path.join(OUT, "textures"); os.makedirs(TEX, exist_ok=True)
t0 = time.time()
sc = bpy.context.scene; vl = bpy.context.view_layer
sc.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
for dev in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
    try:
        prefs.compute_device_type = dev; prefs.get_devices()
        if any(d.type == dev for d in prefs.devices):
            for d in prefs.devices: d.use = True
            sc.cycles.device = "GPU"; print("bake device", dev); break
    except Exception:
        continue
sc.render.bake.margin = max(4, RES // 256); sc.render.bake.use_clear = True
objs = [o for o in bpy.data.collections[COLL].all_objects if o.type == "MESH"]
for me in {o.data for o in objs}:
    me.validate(clean_customdata=False); me.update()
hidden = [o for o in sc.objects if o.type == "MESH" and o not in objs and not o.hide_render]
for o in hidden: o.hide_render = True
for o in vl.objects: o.select_set(o in objs)
vl.objects.active = objs[0]
for o in objs:
    while len(o.data.uv_layers):
        o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.002, area_weight=0.0, scale_to_bounds=False)
bpy.ops.uv.select_all(action="SELECT")
try:
    bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, margin=0.002)
except TypeError:
    bpy.ops.uv.pack_islands(rotate=True, margin=0.002)
bpy.ops.object.mode_set(mode="OBJECT")
print("uv done", round(time.time() - t0, 1), flush=True)

mats = []
for o in objs:
    for s in o.material_slots:
        if s.material and s.material not in mats:
            mats.append(s.material)


def image(key, noncolor):
    n = f"{NAME}_{key}"
    if bpy.data.images.get(n): bpy.data.images.remove(bpy.data.images[n])
    im = bpy.data.images.new(n, RES, RES, alpha=False)
    im.colorspace_settings.name = "Non-Color" if noncolor else "sRGB"
    return im


def parts(m):
    nt = m.node_tree
    return nt, next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)


def set_target(im):
    for m in mats:
        nt = m.node_tree
        t = nt.nodes.get("BAKE_TARGET") or nt.nodes.new("ShaderNodeTexImage")
        t.name = "BAKE_TARGET"; t.image = im; nt.nodes.active = t


def bake_channel(sock, im):
    saved = []
    for m in mats:
        nt, b, out = parts(m)
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
        src = b.inputs[sock]
        if src.is_linked:
            nt.links.new(src.links[0].from_socket, em.inputs["Color"])
        else:
            v = src.default_value
            em.inputs["Color"].default_value = (v[0], v[1], v[2], 1) if hasattr(v, "__len__") else (v, v, v, 1)
        old = out.inputs["Surface"].links[0].from_socket
        nt.links.new(em.outputs[0], out.inputs["Surface"]); saved.append((nt, out, old, em))
    set_target(im); bpy.ops.object.bake(type="EMIT")
    for nt, out, old, em in saved:
        nt.links.new(old, out.inputs["Surface"]); nt.nodes.remove(em)


maps = {}
for key, sock, nc, smp in (("BaseColor", "Base Color", False, SAMPLES), ("Roughness", "Roughness", True, 4), ("Metallic", "Metallic", True, 4)):
    sc.cycles.samples = smp; maps[key] = image(key, nc); bake_channel(sock, maps[key])
    print("baked", key, round(time.time() - t0, 1), flush=True)
maps["Normal"] = image("Normal", True); set_target(maps["Normal"])
sc.render.bake.normal_space = "TANGENT"; sc.cycles.samples = 8
bpy.ops.object.bake(type="NORMAL"); print("baked Normal", round(time.time() - t0, 1), flush=True)
for key, im in maps.items():
    im.filepath_raw = os.path.join(TEX, f"{NAME}_{key}.png"); im.file_format = "PNG"; im.save()
    im.filepath = im.filepath_raw
for m in mats:
    t = m.node_tree.nodes.get("BAKE_TARGET")
    if t: m.node_tree.nodes.remove(t)

bm = bpy.data.materials.get(NAME + "_Baked") or bpy.data.materials.new(NAME + "_Baked")
bm.use_nodes = True; nt = bm.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
out = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled")
nt.links.new(b.outputs[0], out.inputs[0])


def tex(key):
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = maps[key]; return t


nt.links.new(tex("BaseColor").outputs["Color"], b.inputs["Base Color"])
nt.links.new(tex("Roughness").outputs["Color"], b.inputs["Roughness"])
nt.links.new(tex("Metallic").outputs["Color"], b.inputs["Metallic"])
nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex("Normal").outputs["Color"], nm.inputs["Color"])
nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
for o in objs:
    o.data.materials.clear(); o.data.materials.append(bm)
    for p in o.data.polygons: p.material_index = 0
for o in hidden: o.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{NAME}_baked.blend"))

for o in vl.objects:
    o.select_set(o in objs or (o.type == "EMPTY" and o.name in bpy.data.collections[COLL].all_objects))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, NAME + ".glb"), use_selection=True, export_format="GLB", export_apply=True)
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, NAME + ".fbx"), use_selection=True, apply_unit_scale=True,
                         use_mesh_modifiers=True, path_mode="COPY", embed_textures=True)
print("done", NAME, len(objs), "meshes", round(time.time() - t0, 1), "s", flush=True)
