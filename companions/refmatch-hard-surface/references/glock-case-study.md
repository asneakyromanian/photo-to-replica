# How the Glock 18 model was made

This explains how the Glock 18 model matched its reference sheet, and why the same pipeline gives close matches for other hard-surface objects. The AK-47 dream loop did not use this pipeline, and that is why it never looked right.

## Result, measured

Silhouette match per view, as overlap (IoU) between the model render and the reference sheet. Source: `ref/renders/scores.json` and `scores2.json`.

| View | Sheet 1 (main) | Sheet 2 (details) |
|---|---|---|
| Left | 97.4% | 92.9% |
| Right | 97.4% | 72.4% |
| Top | 92.7% | 90.8% |
| Front | 95.2% | 88.0% |
| Rear | 93.7% | 91.6% |

Sheet 1 averages 95.3%. Sheet 2's right view scores low because that sheet's two side views disagree with each other. A redraw cannot match both.

So the outline is very close, though not literally 1:1. It looks 1:1 for three reasons:
- The parts are cut at measured positions.
- Each finish has its own material.
- Close-ups were compared panel by panel with the sheet.

## Why it worked: the six rules

1. **Measure; don't guess.** Every outline came out of the reference image with OpenCV as a list of points in mm (`trace.py` writes `ref/left_outlines.json`).
   - The scale came from one known length: the slide is 186 mm, measured between two pixel columns, which gives 0.419 mm per px.
   - No outline was drawn by eye.
2. **Build each part as an extruded outline.** The traced side outline was extruded to a half-width measured from the front and rear views. Each region was then cut out by intersecting with a box: dust cover, guard and grip each have their own width. The regions were unioned back into one frame.
   - This gives flat, true sides with crisp edges, like a machined or moulded part.
   - The AK used lofted rings instead, which came out lumpy and blobby.
3. **Bevel only the edges that are rounded on the real object.** `weighted_prism` puts a bevel weight on the side-face edges only. The modifier bevels by weight, so the slide gets its flat top chamfers while the bottom stays sharp.
4. **Make every detail a real cut at a measured mm position.** All of these are exact Boolean cuts, placed from measurements of the sheet:
   - the seven serrations;
   - the ejection port and extractor pocket;
   - the slide/frame parting gap;
   - the takedown recess, as a tilted stadium shape with a 45° chamfered rim;
   - pin countersinks;
   - trigger-guard ribs and grip-strap grooves;
   - the magazine well.

   Afterwards `dedupe()` removes the duplicate faces that coplanar Booleans leave behind; otherwise they flicker in renders.
5. **Give one material per finish, with values read off the sheet.** All materials use object space, so one unit is one mm and the noise scales are real sizes.
   - Slide: nitrided steel `#2D3035`, metallic 0.90, roughness 0.38–0.48, faint lengthwise grain.
   - Frame: polymer `#1C1E21`, roughness 0.68, two-scale stipple bump.
   - Grip panels: Voronoi pebble texture.
   - Controls: blued steel.
   - Sight dots: white.

   Every material darkens crevices with an Ambient Occlusion node (cavity 0.45) and rounds hard edges with a Bevel shader node. That is what makes the grooves read as they do in the photo.
6. **Compare with numbers and with matched close-ups.**
   - `views.py` renders five orthographic Workbench silhouettes, and `compare.py` scores each against the sheet. It also writes an overlay: red means only the reference has it, cyan means only the model has it. Fix the biggest red or cyan area first.
   - Silhouettes cannot see surface detail. So `closeup.py` renders the left control area at the exact framing of the sheet's detail panel (54.7 × 45 mm), and the two images are put side by side.

## The order it was built in

1. **First try, without the method: failed.** `pistol.py` was a generic "high-res pistol" built from memory. It did not look like the reference.
2. **Trace.** The sheet arrived. `trace.py` cropped the left view and upscaled it 4×. It then thresholded at grey 160, closed small gaps, and found contours for:
   - the slide (above the parting line);
   - the frame (below it), with the trigger-guard opening as a hole;
   - the trigger (dark pixels inside the opening);
   - the baseplate and both sights.

   `trace_debug.png` draws the traced lines over the sheet to check them.
3. **Build.** `glock_ref.py` with `glock_lib.py` runs `build_slide`, `build_slide_parts`, `build_frame`, `build_parts`, then the materials.
   - Widths came from the front and rear views: slide half-width 13.8 mm, frame and grip 15.7, dust cover 13.6, guard 8.0.
4. **Score and fix.** The loop was render silhouettes, then IoU and overlay, then fix the worst view. It ran until the side views were above 97%.
5. **User feedback: "materials aren't the same, the triggers should be 2".**
   - The trigger was traced again on its own and split into two parts: a wide shoe, and a thin safety blade standing proud inside a slot.
   - The materials were redone, one per finish, using the values above.

   Lesson: look at the detail panels as well as the outline.
6. **Second sheet (details, mags, ammo).** The left-side controls were rebuilt from the detail panel, scaled from the 7.0 mm pin spacing:
   - the slide stop with four ridges and a moulded guard lip;
   - the takedown tab with six serrations;
   - two pins of different sizes.

   Each change was checked with the matched close-up pair.
7. **Kit.** `glock_kit.py` built the 17- and 33-round magazines and 9×19 rounds. The rounds are revolved profiles from the published cartridge dimensions: case 19.15 mm, overall length 29.69 mm.
8. **Bake and export.** `bake_all.py` runs headless with Cycles on the GPU and gives each asset its own Smart UV atlas. The procedural nodes are swapped for an Emission node to bake BaseColor, Roughness and Metallic; Normal is baked in tangent space. Each asset then gets a `<Asset>_Baked` material and is exported as GLB and FBX.
   - glTF cannot carry procedural nodes, so baking is required before export.
9. **Roblox.** The files were imported, rigged and animated (separate topic).

Logos and maker text were left off on purpose. Only "18" and "9x19" are engraved.

## Why the AK-47 dream loop fell short

- The body was lofted from rings instead of extruding traced outlines, so it read as soft and blobby.
- It was steered by silhouette IoU and mean colour. Both were good (0.958 IoU, colours within a few units), but neither measures surface detail. A close-up pair would have shown the gap in pass 1.
- The bevels, recesses and cuts were too weak, and the lighting was flat, so the steel showed almost no contrast. Measured spread (standard deviation): about 6 against the reference's 21.

The new skill, `refmatch-hard-surface`, makes the Glock pipeline the default and adds the close-up check as a hard gate.

## Files

| File | Role |
|---|---|
| `trace.py` | Reference sheet to mm outlines (`ref/left_outlines.json`) and debug overlay |
| `glock_lib.py` | Mesh helpers: prism, hull, cylinder, Boolean cut/union, bevel, smooth |
| `glock_ref.py` | The build: weighted prisms, cutters, parts, materials |
| `views.py` | Five orthographic silhouette renders |
| `compare.py` | Per-view IoU and red/cyan overlays |
| `closeup.py`, `pair34.py`, `sidebyside.py` | Matched close-up renders and side-by-side images |
| `glock_kit.py` | Magazines and ammunition |
| `bake_all.py` | Texture bake plus GLB/FBX export |
