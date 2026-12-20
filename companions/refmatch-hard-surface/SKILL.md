---
name: refmatch-hard-surface
description: Build a hard-surface 3D model in Blender that matches a reference sheet as closely as possible (the "Glock method"). Use it when the user gives orthographic reference views or a turnaround sheet and wants the model "1:1", "the same as the reference" or "like the Glock". Covers weapons, tools, devices, vehicle parts and machined, stamped or moulded objects. It traces outlines from the sheet in mm, extrudes them into parts, cuts every detail with Booleans at measured positions, gives one material per finish, and checks with silhouette IoU plus matched close-ups. Then it bakes and exports.
---

# Reference-matched hard surface (the Glock method)

This pipeline made the Glock 18 match its sheet: side views 97.4%, mean 95.3% over five views. The full story, with numbers, is in `references/glock-case-study.md`; read it the first time.

Scripts are in `scripts/` (absolute: `~/.claude/skills/refmatch-hard-surface/scripts/`). Run the Python ones with the system `python` (needs OpenCV). Exec the Blender ones in the live Blender through the Blender MCP, or headless with `blender -b`. Each MCP call is a fresh namespace, so exec `hs_lib.py` into a dict every call.

## 0. Rules
- **Measure; never eyeball.** Every outline and position comes from the sheet in mm. If a number can be measured, measure it.
- **Extrude traced outlines. Do not loft rings** for machined, stamped or moulded parts. Lofts come out lumpy, which is why the AK-47 dream loop failed.
- **Report honest numbers.** Report IoU per view and say what is not matched. Never invent a score, crop to raise one, edit the reference, or use the photo as a texture.
- **Original work only.** Leave off logos, maker names and trademarks, and tell the user what was left off. No paid generators unless the user asks.
- If a sheet is inconsistent (its two side views disagree), say so. Match the main view, and don't chase the other.

## 1. Inputs (ask for anything missing)
1. Orthographic views at one scale: left, right, front, rear, top. A sheet with all five is ideal.
2. One known real length (for example "slide 186 mm"). It sets mm per pixel.
3. Detail panels or close-ups of controls, seams and small parts. They decide the last 10%.
4. Finish photos in even light, giving the colour and gloss of each material.

Without views, explain that this skill needs them. Offer the photo checklist above and the generic modelling route instead.

## 2. Calibrate and trace (`trace_outline.py`)
1. Find in sheet pixels: the crop of each view, an origin point (rear-bottom corner or parting line), and two columns spanning the known length. Read them off a zoomed crop with OpenCV or numpy, not by guessing.
2. Write a config, using `scripts/example_trace_glock.json` as the template. Set `x_dir` -1 when the front of the object points left in the image. Use `wipe` to blank rulers and labels.
   - Split stacked parts by pixel-row bands (`rows`): slide above the parting line, frame below it, baseplate.
   - Get openings with `hole_name`, and parts sitting inside an opening with `inside_hole_name` (the trigger).
3. Run `python trace_outline.py config.json`, then open the `debug` overlay. Every traced line must sit on the edge. Fix the threshold, bands or wipes until it does.
4. Take half-widths from the front, rear and top views by measuring pixel widths × mm per px. Write them down as named constants.

## 3. Build (`hs_lib.py`, units mm, X length, Y left, Z up)
```python
g = {"COLL_NAME": "MyModel", "__name__": "b"}; exec(open(SK + "hs_lib.py").read(), g)
```
Build in this order. Each step is one function in your own build script; keep that script in the project and re-exec it whole after each fix.
1. **Main bodies:** `region(name, outline, half_width, bevel_w, segs, keep_box, keep_sharp)` for each zone that has its own width. Then `union` the zones.
   - `keep_sharp(a, b)` keeps chosen edges crisp, for example the parting line (`a.z < 0.4 and b.z < 0.4`). The rest get the weighted bevel.
   - To round a part seen from above, `intersect` it with `prism_xy(top_outline)`.
2. **Openings and recesses:** `cut(body, cutters)` with every cutter in one call. Cutters available:
   - `box`, `obox` (rotated), `cyl`, `prism_xz` of a traced hole;
   - `serrations(...)`;
   - `chamfer_cutter(lambda grow: stadium(...)/rrect(...)/circle(...), floor_y, face_y, chamfer)` for pockets whose rim catches light;
   - grooves that follow a curved edge, placed with `edge_x(outline, z)`.
3. **Separate parts** for anything that moves or is a different material: controls, pins, sights, inserts, trigger, magazine.
   - Make them as thin `prism_xz` or `lathe` profiles, with a small `bevel(…, 0.15–0.5 mm)`.
   - Sit them in their pockets, 0.3–0.9 mm proud of the surface where the reference shows them standing out.
4. Run `finish_meshes()`. It removes duplicate faces from coplanar Booleans, which otherwise flicker in renders. It also adds weighted normals and returns triangle counts. Then `smooth(ob)` each mesh.

## 4. Materials, one per finish (`finish(...)`)
- Pick each finish's hex colour from a neutral, well-lit patch of the reference, then set metallic and roughness. Glock values for reference:
  - steel `#2D3035`, metallic 0.9, roughness (0.38, 0.48), grain (0.04, 3, 3);
  - polymer `#1C1E21`, metallic 0, roughness 0.68, bump scale 0.25;
  - grip panels with pebble 0.95.
- Object space means noise scales are per mm.
- Every material darkens crevices (AO, `cavity` 0.45) and rounds hard-edge shading (Bevel node, 0.4–0.6 mm). This is what makes grooves and seams read as they do in photos.
- Use `add_mat_where(ob, mat, pick)` for zones inside one mesh: grip panels, the bore, sight dots.

## 5. Check: both gates, every pass
1. **Silhouette:** set `CENTER`, `ORTHO` and `OUT`, then exec `ortho_views.py` to get Workbench silhouettes. For each view:

   `python silhouette_iou.py sheet.png x0 y0 x1 y1 OUT/left.png overlay_left.png`

   Use `--fit height` for front and rear views. Fix the largest red area (reference only) or cyan area (model only) first.
   - Target: at least 97% on the side views and at least 92% on the others, unless the sheet itself is inconsistent.
2. **Surface detail:** silhouettes cannot see it. For each detail panel of the sheet, render `detail_render.py` with the panel's centre and width in mm. Then:

   `python pair.py sheet.png <panel box> detail.png pair.png`

   Look at the pair and list the top 3 differences in shape, seams or material. Fix those, then repeat.
   - The pair is what catches the problems a good IoU hides: two triggers instead of one, a missing chamfer, steel too flat.
3. Show the user the pair images and the IoU table after each round. Do not declare 1:1 until both gates pass and the pairs look the same.

## 6. Bake and export
1. Save the working file.
2. Exec `make_root("Root")` last. It parents everything to an empty scaled 0.001, which turns mm into metres. Do it only after all renders: it shrinks the model in the viewport.
3. Save a copy, then run headless:

   `blender -b copy.blend --python bake_export.py -- OUTDIR 4096 64 MyModel MyModel`

   This gives 4 PNG maps, a `_baked.blend`, a GLB and an FBX. The procedural materials do not survive glTF without this bake.
4. Check the export: re-import the GLB, then print its size in metres and its material names.
5. For Roblox, use the `3d-model-maker` or `roblox-blender-modeling` export and upload rules. Uploads are permanent, so ask first.

## 7. Report
Report:
- IoU per view, and which sheet each score is against;
- triangle counts per part;
- what is not matched, and why;
- what was left off: logos and text;
- the file paths.

Then suggest the next fix with a concrete target.
