# headless rehearsal of live.py into a scratch file
import bpy, sys
ROOT, SAVE = sys.argv[sys.argv.index("--") + 1:][:2]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
k = {"ROOT": ROOT, "SAVE": SAVE, "DRY": True, "__name__": "live"}; exec(open(ROOT + "/Scripts/live.py").read(), k)
while k["tick"]() is not None: pass
print("\n".join("LOG " + l for l in k["LOG"]))
