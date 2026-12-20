# headless shaded renders of a saved file:  blender -b FILE --python shots.py -- ROOT OUT shot...
import bpy, sys, traceback
ROOT, OUT = sys.argv[sys.argv.index("--") + 1:][:2]; names = sys.argv[sys.argv.index("--") + 3:]
SK = __import__("os").path.expanduser("~/.claude/skills/refmatch-hard-surface/scripts/")
pr = bpy.context.preferences.addons["cycles"].preferences
for dev in ("OPTIX", "CUDA"):
    try:
        pr.compute_device_type = dev; pr.get_devices()
        for d in pr.devices: d.use = d.type == dev
        if any(d.use for d in pr.devices): break
    except Exception: pass
bpy.context.scene.cycles.device = "GPU"
GUN = [o.name for o in bpy.data.collections["M9_Replica"].all_objects if o.type == "MESH"]; ACC = [o.name for o in bpy.data.collections["M9_Accessories"].all_objects if o.type == "MESH"]
BARE = [n for n in GUN if "Grip" not in n]
UP = ["M9_Slide", "M9_SlidePin", "M9_GuideCap", "M9_FrontSight", "M9_FrontDot", "M9_RearSight", "M9_RearMark", "M9_SafetyL", "M9_SafetyR", "M9_SafetyDotRed", "M9_Barrel", "M9_Hammer"]
GR = [n for n in GUN if "Grip" in n]; MAG = [n for n in ACC if "Mag" in n]; BASE = [n for n in ACC if "Base" in n]
ALL = ((108.5, 0, -40), 225, 1.5)                  # same frame as Renders/target_*.png
SH = {"left": (GUN, "left", 0, ALL), "right": (GUN, "right", 0, ALL), "bare_left": (BARE, "left", 0, ALL), "bare_right": (BARE, "right", 0, ALL),
      "front": (GUN, "front", 0, ((108, 0, -40), 150, 0.4)), "rear": (GUN, "rear", 0, ((108, 0, -40), 150, 0.4)), "top": (GUN, "top", 0, ((108.5, 0, 0), 225, 5)),
      "up_front": (UP, "front", 0, None), "up_rear": (UP, "rear", 0, None), "up_top": (UP, "top", 0, None), "grip_l": ([n for n in GR if "L" in n], "left", 0, None), "grip_r": ([n for n in GR if "R" in n], "right", 0, None),
      "rearL": (GUN, "left", 0, ((50, 0, 2), 70, 1.3)), "rearR": (GUN, "right", 0, ((50, 0, 2), 70, 1.3)), "midL": (GUN, "left", 0, ((95, 0, -20), 80, 1.3)), "noseL": (GUN, "left", 15, ((185, 0, 8), 75, 1.5)),
      "guardL": (GUN, "left", 18, ((98, 0, -38), 80, 1.9)), "btn34": (GUN, "left", 30, ((62, 0, -40), 34, 1.2)), "guardU": (GUN, "left", -25, ((98, 0, -42), 80, 1.9)), "btnL": (GUN, "left", 0, ((58, 0, -42), 34, 1.2)), "btnR": (GUN, "right", 0, ((58, 0, -42), 34, 1.2)), "gripLow": (GUN, "left", 0, ((34, 0, -82), 50, 1.2)),
      "mag_side": (MAG, "right", 0, None), "mag_front": (MAG, "front", 0, None), "mag_rear": (MAG, "rear", 0, None), "base_side": (BASE, "left", 0, None), "base_front": (BASE, "front", 0, None), "base_top": (BASE, "top", 0, None), "set": (ACC, "right", 20, None)}
ax = {"left": (0, 2), "right": (0, 2), "front": (1, 2), "rear": (1, 2), "top": (0, 1)}
for n in names:
    try:
        obs, side, tilt, fr = SH[n]; c = bpy.data.collections.new("T_" + n); bpy.context.scene.collection.children.link(c)
        for o in obs: c.objects.link(bpy.data.objects[o])
        if fr: t, w, a = fr
        else:
            P = [bpy.data.objects[o].matrix_world @ v.co for o in obs for v in bpy.data.objects[o].data.vertices]; i, j = ax[side]
            lo = [min(p[k] for p in P) for k in range(3)]; hi = [max(p[k] for p in P) for k in range(3)]; t = [(l + h) / 2 for l, h in zip(lo, hi)]
            W, H = (hi[i] - lo[i]) * 1.04, (hi[j] - lo[j]) * 1.04; w, a = max(W, H), W / H
        exec(open(SK + "detail_render.py").read().replace("1400", str(int(1125 * min(1, a)))), {"COLL_NAME": c.name, "TARGET": t, "WIDTH_MM": w, "ASPECT": a, "SIDE": side, "OUT": f"{OUT}/{n}.png", "SAMPLES": 24, "TILT": tilt, "TRANSPARENT": True,
             "WORLD": 1.0, "SKY": (0.5, 2.6), "LIGHT": 1.5, "LIGHTS": {"front": 0.8, "top": 3.4, "rim": 1.2}, "VIEW": "AgX"})
        bpy.data.collections.remove(c); print("SHOT", n)
    except Exception: print("ERR", n, traceback.format_exc())
