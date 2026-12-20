# run inside the open Blender: clears the model, rebuilds it part by part (watchable), adds materials, groups, saves. Progress in LIVE_LOG.
import bpy, bmesh, traceback
g = {"ROOT": ROOT, "__name__": "b"}; exec(open(ROOT + "/Scripts/build.py").read(), g)
LOG = bpy.app.driver_namespace["LIVE_LOG"] = []; PAUSE = globals().get("PAUSE", 1.2)
def ui(msg):
    for w in bpy.context.window_manager.windows:
        w.workspace.status_text_set(msg)
        for a in w.screen.areas: a.tag_redraw()
def clear():
    for n in ("M9_Replica", "M9_Accessories"):
        c = bpy.data.collections.get(n)
        if not c: continue
        for o in list(c.all_objects): bpy.data.objects.remove(o)
        for k in list(c.children): bpy.data.collections.remove(k)
    for me in [m for m in bpy.data.meshes if not m.users]: bpy.data.meshes.remove(me)
def finish():
    tr = {}
    for cn in ("M9_Replica", "M9_Accessories"):
        g["COLL_NAME"] = cn; tr.update(g["finish_meshes"]())
    g["COLL_NAME"] = "M9_Replica"
    for n in g["TRUE_N"]:                       # exact normals on the rounded plates, on top of the weighted ones
        o = bpy.data.objects[n]; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; LOG.append(f"true normals {n}: {g['true_normals'](o):.0%}")
    m = {"ROOT": ROOT, "__name__": "m"}; exec(open(ROOT + "/Scripts/materials.py").read(), m); m["assign"]()
    k = {"__name__": "g"}; exec(open(ROOT + "/Scripts/group.py").read(), k); left = k["group"](g)
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.name.startswith("M9_"): continue
        bm = bmesh.new(); bm.from_mesh(o.data); op = sum(len(e.link_faces) < 2 for e in bm.edges); mu = sum(len(e.link_faces) > 2 for e in bm.edges); bm.free()
        if op or mu: LOG.append(f"{o.name}: open edges {op}, touching edges {mu}")
    LOG.append(f"ungrouped: {left}; {len(tr)} meshes, {sum(tr.values())} triangles")
STEPS = [("clear", clear)] + list(g["STEPS"]) + [(n, (lambda f: lambda: (g.__setitem__("COLL_NAME", "M9_Accessories"), f(), g.__setitem__("COLL_NAME", "M9_Replica")))(f)) for n, f in g["ACC_STEPS"]] + [("materials and groups", finish)]
def tick(i=[0]):
    try:
        if i[0] < len(STEPS):
            n, f = STEPS[i[0]]; i[0] += 1; f(); LOG.append("ok " + n); ui("M9 replica: " + n); return PAUSE
        ui(None); bpy.ops.wm.save_as_mainfile(filepath=SAVE) if globals().get("SAVE") else bpy.ops.wm.save_mainfile(); LOG.append("saved")
    except Exception: LOG.append("ERR " + traceback.format_exc()); ui(None)
    return None
if not globals().get("DRY"): bpy.app.timers.register(tick, first_interval=0.3)
