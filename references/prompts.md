# Prompt templates

Contents: 1 Fill-in block · 2 Poly mode lines · 3 Script 2.1 (one picture) · 4 Script 2.2 (20 pictures, 4 angles each) · 5 Script 2.3 (individual pictures) · 6 Optional batch for the magazine and bullets · 7 Sentences that fix a bad image · 8 Sheet for one small part · 9 Prompt B, builds the model

Use these only after the user has chosen a poly mode and a detail mode (SKILL.md, section 0). Give filled-in prompts: no square brackets may be left except `[number]` in the loop. Anything the user did not say, fill in from what is publicly known about the object and tell them what you assumed.

## 1. Fill-in block

| Line | Why it is there |
|---|---|
| OBJECT + EXACT VARIANT | Image generators blend similar models. The variant stops that. |
| DO NOT MIX WITH | Naming the look-alikes works better than only naming the right one. |
| REAL LENGTH AND HEIGHT | One real size turns pixels into millimetres. Without it nothing can be measured. |
| MATERIALS | Keeps colour the same in every image. |
| STATE | Slide closed, hammer down, and so on. Otherwise parts sit in different places from image to image. |
| FOCUS | From the poly mode, section 2. |

Example, the Beretta with poly mode 1.2:

```text
OBJECT: Beretta M9 pistol
EXACT VARIANT: standard military M9, open-top slide, smooth dust cover with no rail, ring-shaped hammer, black plastic grips
DO NOT MIX WITH: M9A1, M9A3, 92X, compact versions, Taurus PT92
REAL LENGTH AND HEIGHT: about 217 mm long, about 137 mm high
MATERIALS: dark blued steel slide and barrel, slightly more matte dark frame, black polymer grips
STATE: slide closed, hammer down, safety lever up, magazine inserted
FOCUS: every control, screw, groove and the border of every grip texture is sharp and easy to see
```

## 2. Poly mode lines

The FOCUS line goes into the photo script. The MODEL DETAIL lines go into prompt B. Never put the words low-poly, medium-poly or high-poly into a photo script: the generator would draw a faceted toy.

| Mode | FOCUS (photo script) | MODEL DETAIL (prompt B) |
|---|---|---|
| 1.1 Low | clean outlines and the main shapes are sharp and easy to see; surfaces are clean, without scratches | Low-poly: about 25,000 triangles for the whole object. Outlines, openings and controls are modelled; fine texture, engraving and screw slots go into baked textures. |
| 1.2 Medium | every control, screw, groove and the border of every grip texture is sharp and easy to see | Medium-poly: about 150,000 triangles. All controls, screws, serrations and grip texture are modelled. Light wear in the materials. |
| 1.3 High | every control, screw, rivet, rib, seam and edge radius is sharp and easy to see, with natural wear: fine scratches, brighter worn edges, real material grain | High-poly: about 500,000 triangles, more if it is visible. Every rib, seam, screw and edge radius is modelled. Scratches, worn edges and grain in the materials. |

## 3. Script 2.1: one picture

One sheet, like the first Glock sheet. The fastest way, but the views are small and nothing is seen up close.

```text
DREAM LOOP: ONE REFERENCE SHEET

You are making orthographic reference images that will be traced to build a nonfunctional, exterior-only cosmetic 3D replica in Blender.

=== THE OBJECT (never changes) ===
OBJECT: [object]
EXACT VARIANT: [variant and its visible features]
DO NOT MIX WITH: [look-alike versions]
REAL LENGTH AND HEIGHT: [mm]
MATERIALS: [each material and its colour]
STATE: [what is open, closed, fitted or folded]
FOCUS: [the FOCUS line of the chosen poly mode]
=== END ===

MAKE EXACTLY ONE IMAGE: a sheet with all the views of this one object.

LAYOUT
[the layout that fits the object]

RULES
1. The same object in every view: same proportions, same details, same colours.
2. ONE SCALE. Left, right, top and bottom views have exactly the same length. Front and rear views have the same height as the side views.
3. STRAIGHT ON. Every view looks as if taken from far away with a strong zoom lens. Only the three-quarter view may be angled.
4. Views are as large as the layout allows. They never touch, overlap or get cropped.
5. Plain even light grey background (#DCDCDC), no gradient, no shadow.
- Landscape 16:9, at your highest resolution.
- Soft even light, sharp edges, no blur, no glow. Bright metal stays clearly darker than the background.
- No titles, labels, arrows, dimension lines, borders, grid lines or watermark inside the image.
- No logos, maker names, serial numbers or other text on the object.
- Exterior only. Show no internal mechanism and invent no hidden parts.
- If you are unsure about a detail, say so. Do not guess silently.
- Top view: look straight down. Bottom view: look straight up. The sides of the grip and magazine must not be visible in either one.

THE LOOP (repeat until the sheet is right)
a. Make the sheet.
b. Compare every view with the large left view, which is the MASTER: same length? same proportions? same details in the same places? same colours? straight on? nothing cropped? plain background?
c. List the 3 biggest mistakes you can see, honestly.
d. If there is any mistake, make the whole sheet again with your last sheet as the input image. Fix those mistakes and change nothing else.
e. Go back to b. If you can make only one image per reply, stop after it, show the list of mistakes, and continue the loop when I write NEXT.
f. When you find no more mistakes, write "SHEET DONE" and wait for me.

Never call a sheet done while a mistake is left, and never invent a score.
```

**Layout for a short object (pistol, tool, controller):**

```text
Two rows of three equal cells.
Top row: left side (front end pointing left), right side (front end pointing right), three-quarter view from the front left.
Bottom row: top (front end pointing left), bottom (front end pointing left), front and rear side by side in the last cell.
```

**Layout for a long object (rifle, vehicle):**

```text
Left part of the image, about 65% of the width, four views stacked: left side (front end pointing left), right side (front end pointing right), top (front end pointing left), bottom (front end pointing left).
Right part of the image, three views stacked: front, rear, three-quarter front left.
```

**Layout for a long thin object (sword, spear, baton):**

```text
Row 1, the largest: the whole object lying horizontally, flat side facing the viewer, tip pointing left, filling about 95% of the image width.
Row 2: the same whole object seen exactly from its edge, exactly the same length and lined up directly below row 1.
Row 3, four enlarged views beside each other: the handle area from the flat side; the same area from the edge at the same scale; the handle end straight on; the handle area in a three-quarter view.
```

For this layout change rule 2 to "ONE SCALE for rows 1 and 2", and call row 1 the MASTER in the loop.

How the user runs it: paste it, compare the sheet with real photos, fix it with section 7 if needed, save the original file.

## 4. Script 2.2: 20 pictures with 4 angles each

Like the Beretta: 20 pictures, one per part. Two things are better than in the Beretta set. Its sheets held 8 views each, so every view was tiny; four angles make each one about twice as wide. And images 1 and 2 show the whole object, which the Beretta never had.

```text
DREAM LOOP: 20 REFERENCE IMAGES, 4 ANGLES IN EACH

You are making orthographic reference images that will be traced to build a nonfunctional, exterior-only cosmetic 3D replica in Blender.

=== THE OBJECT (never changes) ===
OBJECT: [object]
EXACT VARIANT: [variant and its visible features]
DO NOT MIX WITH: [look-alike versions]
REAL LENGTH AND HEIGHT: [mm]
MATERIALS: [each material and its colour]
STATE: [what is open, closed, fitted or folded]
FOCUS: [the FOCUS line of the chosen poly mode]
=== END ===

FOUR MAIN RULES
1. ONE OBJECT. Every image shows the same single object. Image 1 is the MASTER. An image that differs from it in shape, proportion, position or colour is wrong and must be made again. Never redesign a part for its own image.
2. STRAIGHT ON. Views look as if taken from far away with a strong zoom lens: no perspective, no tilt, no angle. Only the three-quarter views may be angled.
3. PLAIN BACKGROUND. Even light grey (#DCDCDC), no gradient, no shadow, no scenery.
4. COUNT. Each image file is one 2x2 picture with exactly FOUR ANGLES in it. After the master is approved, every reply contains FOUR such image files, so 16 angles per reply.
If I attach photos of the real object, they decide every detail.

RULES FOR EVERY IMAGE
- Landscape 16:9, at your highest resolution.
- Soft even light, sharp edges, no blur, no glow. Bright metal stays clearly darker than the background.
- No titles, labels, arrows, dimension lines, borders, grid lines or watermark inside the image. Write the image number and name in your reply.
- No logos, maker names, serial numbers or other text on the object.
- Exterior only. Show no internal mechanism and invent no hidden parts.
- If you are unsure about a detail, say so. Do not guess silently.
- 2x2 layout, four equal quarters, no lines between them. Each angle fills about 90% of its quarter. Nothing touches or is cropped, except in close-ups.
- All four angles in one image use the same scale, except in close-ups.

[the list of 20 images that fits the object]

SIZES
- In image 1, the left, right, top and bottom views have exactly the same length. In image 2, front and rear have the same height.
- Top view: look straight down. Bottom view: look straight up. The sides of the grip and magazine must not be visible in either one.
- Close-ups use the same straight view as the whole object, only enlarged. Parts stay mounted.
- "Part" images show one part alone, from the outside, in this order: left, front, top, three-quarter, unless the list says otherwise. It looks exactly as it does on the master.

THE LOOP (repeat for every batch)
a. Make the four images, using the approved master as the input image for each one.
b. Compare each image with the master: same proportions? same details in the same places? same colours? straight on? plain background?
c. If any answer is no, name the mistake and make that image again.
d. Write "IMAGE [number] DONE" for each good image and list the batches that remain.
e. Stop and wait for NEXT.
If you cannot fit all four images in one reply, make as many as you can, say which are missing, and start with those when I write NEXT.

Never skip an image and never mark a wrong image as done.

START: make image 1, then stop. Do not continue until I write APPROVED.
```

**List for a pistol:**

```text
BATCH 1 (one image only)
1. MASTER, whole object: left side, right side, top, bottom. The front end points left in the left, top and bottom views, and right in the right view

BATCH 2
2. Whole object: front, rear, three-quarter front left, three-quarter rear right
3. Left close-ups: front third; trigger and nearby controls; rear third with hammer and rear sight; grip
4. Right close-ups: front third; trigger area; rear third; grip
5. Top and bottom close-ups: sights from above; opening from above; trigger guard from below; magazine base from below

BATCH 3
6. Part: slide
7. Part: frame
8. Part: barrel (visible part only)
9. Part: left grip panel

BATCH 4
10. Part: right grip panel
11. Part: trigger (visible part only)
12. Part: hammer (visible part only)
13. Part: safety lever

BATCH 5
14. Part: slide stop
15. Part: takedown lever
16. Part: magazine button
17. Part: front and rear sights (left and front view of each)

BATCH 6
18. Part: magazine, taken out
19. Part: magazine base
20. Materials: each metal finish; grip texture; serrations; a worn edge
```

**List for a rifle or other long gun:**

```text
BATCH 1 (one image only)
1. MASTER, whole object: left side, right side, top, bottom. The front end points left in the left, top and bottom views, and right in the right view

BATCH 2
2. Whole object: front, rear, three-quarter front left, three-quarter rear right
3. Left close-ups: muzzle and front sight; handguards; receiver and upper magazine; trigger, grip and stock
4. Right close-ups: muzzle and front sight; handguards; receiver and its controls; trigger, grip and stock
5. Top and bottom close-ups: rear sight and cover from above; stock from above; trigger guard from below; magazine from below

BATCH 3
6. Part: receiver, outside shape only
7. Part: top cover
8. Part: barrel and muzzle end
9. Part: gas tube and upper handguard

BATCH 4
10. Part: lower handguard
11. Part: stock
12. Part: pistol grip
13. Part: magazine, taken out

BATCH 5
14. Part: magazine close-ups (top from the front left; top from above; bottom plate; ribs on the side)
15. Part: front sight
16. Part: rear sight
17. Part: selector or safety lever

BATCH 6
18. Part: charging handle (outside part only)
19. Part: trigger, trigger guard and magazine catch
20. Materials: each metal finish; wood or polymer grain; a worn edge; a screw or rivet
```

For another object keep images 1 to 5 and 20, and rewrite the parts in between so that every visible part appears once. Always 20 images.

## 5. Script 2.3: individual pictures

Like the AK-47: one large picture for each view. This gave the sharpest references, about 2,510 pixels for the whole gun.

```text
DREAM LOOP: INDIVIDUAL REFERENCE IMAGES

You are making orthographic reference images that will be traced to build a nonfunctional, exterior-only cosmetic 3D replica in Blender.

=== THE OBJECT (never changes) ===
OBJECT: [object]
EXACT VARIANT: [variant and its visible features]
DO NOT MIX WITH: [look-alike versions]
REAL LENGTH AND HEIGHT: [mm]
MATERIALS: [each material and its colour]
STATE: [what is open, closed, fitted or folded]
FOCUS: [the FOCUS line of the chosen poly mode]
=== END ===

FOUR MAIN RULES
1. ONE OBJECT. Every image shows the same single object. Image 1 is the MASTER. An image that differs from it in shape, proportion, position or colour is wrong and must be made again. Never redesign a part for its own image.
2. STRAIGHT ON. Views look as if taken from far away with a strong zoom lens: no perspective, no tilt, no angle. Only the three-quarter views may be angled.
3. PLAIN BACKGROUND. Even light grey (#DCDCDC), no gradient, no shadow, no scenery.
4. FOUR IMAGES PER REPLY. After the master is approved, every reply contains FOUR SEPARATE full-size image files. Never put several images together into one picture.
If I attach photos of the real object, they decide every detail.

RULES FOR EVERY IMAGE
- Landscape 16:9, at your highest resolution.
- Soft even light, sharp edges, no blur, no glow. Bright metal stays clearly darker than the background.
- No titles, labels, arrows, dimension lines, borders, grid lines or watermark inside the image. Write the image number and name in your reply.
- No logos, maker names, serial numbers or other text on the object.
- Exterior only. Show no internal mechanism and invent no hidden parts.
- If you are unsure about a detail, say so. Do not guess silently.
- Whole-object side, top and bottom views fill about 95% of the image width. Nothing is cropped, except in close-ups.

[the list of individual images that fits the object]

SIZES
- Images 1, 2, 5 and 6 show exactly the same length. Images 3 and 4 show the same height. Widths agree between front, rear, top and bottom.
- Top view: look straight down. Bottom view: look straight up. The sides of the grip and magazine must not be visible in either one.
- Close-ups use the same straight view as the whole object, only enlarged. Parts stay mounted. Each close-up overlaps the next by about 15%.
- "Part" images are the only ones with a 2x2 grid: left, front, top and three-quarter views of that one part, all at one scale, looking exactly as on the master.

THE LOOP (repeat for every batch)
a. Make the four images, using the approved master as the input image for each one.
b. Compare each image with the master: same proportions? same details in the same places? same colours? straight on? plain background?
c. If any answer is no, name the mistake and make that image again.
d. Write "IMAGE [number] DONE" for each good image and list the batches that remain.
e. Stop and wait for NEXT.
If you cannot fit all four images in one reply, make as many as you can, say which are missing, and start with those when I write NEXT.

Never skip an image and never mark a wrong image as done.

START: make image 1, then stop. Do not continue until I write APPROVED.
```

**List for a pistol (33 images):**

```text
BATCH 1 (one image only)
1. MASTER: left side, front end pointing left

BATCH 2
2. Right side, front end pointing right
3. Front
4. Rear
5. Top, front end pointing left

BATCH 3
6. Bottom, front end pointing left
7. Three-quarter view, front left
8. Three-quarter view, rear right
9. Left close-up: front third

BATCH 4
10. Left close-up: trigger, trigger guard and nearby controls
11. Left close-up: rear third, hammer, safety, rear sight
12. Left close-up: grip, full height
13. Right close-up: front half

BATCH 5
14. Right close-up: rear half and grip
15. Front end, straight on
16. Rear end, straight on
17. Top close-up: sights and opening

BATCH 6
18. Bottom close-up: magazine base and grip end
19. Part: grip panel
20. Part: hammer (visible part only)
21. Part: trigger (visible part only)

BATCH 7
22. Part: front sight
23. Part: rear sight
24. Part: magazine, taken out
25. Part: magazine base

BATCH 8
26. Part: safety lever
27. Part: slide stop
28. Part: takedown lever
29. Part: magazine button

BATCH 9
30. Part: grip screw
31. Material: each metal finish, side by side
32. Material: grip texture
33. Material: serrations
```

**List for a rifle or other long gun (37 images):**

```text
BATCH 1 (one image only)
1. MASTER: left side, muzzle pointing left

BATCH 2
2. Right side, muzzle pointing right
3. Front
4. Rear
5. Top, muzzle pointing left

BATCH 3
6. Bottom, muzzle pointing left
7. Three-quarter view, front left
8. Three-quarter view, rear right
9. Left close-up: muzzle, front sight, cleaning rod

BATCH 4
10. Left close-up: gas tube and handguards
11. Left close-up: receiver, rear sight and upper magazine
12. Left close-up: trigger guard, trigger, pistol grip
13. Left close-up: stock

BATCH 5
14. Left close-up: full magazine
15. Right close-up: muzzle to handguards
16. Right close-up: receiver, charging handle, selector lever
17. Right close-up: trigger guard, pistol grip

BATCH 6
18. Right close-up: stock
19. Top close-up: rear sight and top cover
20. Bottom close-up: magazine, magazine catch, trigger guard
21. Front end, straight on

BATCH 7
22. Stock end, straight on
23. Part: magazine
24. Part: stock with its end plate
25. Part: pistol grip

BATCH 8
26. Part: lower handguard
27. Part: upper handguard and gas tube
28. Part: front sight block
29. Part: gas block

BATCH 9
30. Part: rear sight
31. Part: selector lever
32. Part: charging handle (outside part only)
33. Part: trigger and trigger guard

BATCH 10
34. Part: top cover
35. Part: muzzle nut and cleaning rod tip
36. Material: blued steel with a worn edge
37. Material: varnished wood grain
```

For another object keep images 1 to 8, then rewrite the close-ups and parts so that every visible control, seam and material appears once.

How the user runs 2.2 and 2.3: check image 1 against real photos, write `APPROVED`, then `NEXT` after each batch. In a new chat, attach image 1 again. Save the original files into one folder.

## 6. Optional batch: loose magazine and bullets

Add it as the last batch, numbered on, when the user wants the magazine as its own piece. For the AK these pictures were made afterwards, because the top of the magazine is hidden inside the gun. The bullets must look the same in every picture: in the AK set one picture had a copper case and another an olive one.

```text
DREAM LOOP, EXTRA BATCH: THE MAGAZINE ALONE
Use the same rules and the same loop as before: make the images, compare each one with the master, name every mistake, make wrong images again, then write "IMAGE [number] DONE".
[n]. Magazine taken out, left side, straight on, one bullet visible at the top
[n]. Magazine top, three-quarter view from the front left, empty
[n]. Magazine bottom plate, seen from below
[n]. Ten bullets in two rows and one standing, straight side view, all identical, same colours as in the magazine picture
```

## 7. Sentences that fix a bad image

| Problem | Send this |
|---|---|
| Shape drifted | `Image [n] does not match image 1: [the part] is [too long / too high / a different shape]. Make image [n] again with image 1 as the input image. Change only that.` |
| Seen at an angle | `Image [n] is not straight on. Make it again as a flat orthographic view, as if photographed from very far away with a zoom lens.` |
| Top or bottom view rolled to one side (the magazine or grip shows its side) | `Image [n] is rolled sideways. Look exactly straight [down / up]: the side of the magazine and grip must not be visible. Same length as image 1.` |
| Cropped or too small | `Image [n] is [cropped / too small]. Show the whole object, filling 95% of the width, with nothing cut off.` |
| One picture with four inside (2.3 only) | `Make these as four separate image files, not one image with four pictures in it.` |
| Only one image came | `Make the missing images of this batch now, as separate images.` |
| Invented number or logo | `Remove all text, numbers and logos from image [n]. Change nothing else.` |
| Left and right parts joined | `Show only the [left] part, alone. The [right] one must not be in the image.` |
| Views disagree inside one sheet | `In image [n], the top and bottom views show [the pin] at opposite ends. It belongs at the [front] end in every view.` |
| 2.2: fewer than four angles in one image | `Image [n] must be one 2x2 picture with exactly four angles: [list them]. Make it again.` |
| The object looks faceted or like a toy | `Image [n] must look like a real photographed object with smooth round surfaces, not like a game model. Make it again.` |

## 8. Sheet for one small part

Eight views of one part on a labelled sheet, as used for the Beretta. Only for remaking a single small part; attach the master image.

```text
DREAM LOOP: ONE PART SHEET

Professional technical 3D modeling orthographic reference sheet for one isolated [OBJECT, VARIANT] cosmetic component: [COMPONENT, described in one line so it matches the master image]. Clean 4x2 grid on a neutral light-grey studio background, parallel orthographic projection for views 1–6, sans-serif labels: 1. Left Profile, 2. Right Profile, 3. Front View, 4. Rear View, 5. Top Orthographic View, 6. Bottom Orthographic View, 7. Three-Quarter Perspective, 8. Enlarged Macro Detail of [MACRO]. Material: [MATERIAL]. Mating: [WHERE IT SITS ON THE OBJECT]. The part looks exactly as it does on the attached master image. It fills at least 85% of the width of its panels. Panels 1, 2, 5 and 6 have exactly the same length and scale; front points left in 1, 5 and 6, right in 2; views 3 and 4 use the same scale. No text on the part. No internal firing mechanisms.

THE LOOP (repeat until the sheet is right)
a. Make the sheet.
b. Compare every view with the attached master image and with panel 1: same shape? same details in the same places? same length? straight on? nothing cropped?
c. List the 3 biggest mistakes, honestly. If there is any, make the sheet again with your last sheet as the input image and fix only those.
d. If you can make only one image per reply, stop after it, list the mistakes, and continue when I write NEXT.
e. When no mistake is left, write "SHEET DONE".
```

## 9. Prompt B: builds the model

The user sends this with the folder. Fill in the modes and the MODEL DETAIL lines from section 2.

```text
DREAM LOOP: BUILD THE REPLICA

MODES: [1.x poly mode], [2.x detail mode]
Images folder: [folder path]
Image 1 is the MASTER. Real length: [mm]. Exterior-only cosmetic replica, no internal mechanism, no logos or serial numbers.

BEFORE BUILDING: CHECK THE IMAGES
1. List the images and tell me which are missing, blurry, tilted or cropped.
2. Measure how well they agree with each other: left against right, whole object against close-ups, widths in front, rear, top and bottom.
3. If an image disagrees with the master by more than 1%, tell me its number and write the exact sentence to fix it. Wait for my new image if it affects the main shape. Otherwise follow the master.

HOW TO USE THE IMAGES
- Whole-object views: trace the outlines and sizes in mm.
- Close-ups: take the position and shape of every control, seam, screw and groove.
- Part images: use them for depth and shape. If one disagrees with the master, the master wins.
- Material images: match colour, roughness and texture. Never use the pictures as textures.

BUILD
- Open Blender and build live where I can watch.
- Keep parts separate and grouped: [Slide, Frame, Barrel, Magazine on one handle each; trigger, hammer, levers, buttons, grips and screws separate, each on its own pivot].
- [the MODEL DETAIL lines of the chosen poly mode]

THE LOOP (repeat)
a. Render the model in the same views as the images.
b. Score the outline of all 6 views and make side-by-side pictures of the close-ups.
c. Look very close at thin edges, buttons and where parts meet.
d. List the 3 biggest differences and fix them. Keep a change only if it is better.
e. Count the triangles and compare them with the MODEL DETAIL lines. Then start again at a.
Stop when both sides reach 97% or more and the close-ups look the same, or when the images disagree too much to go higher. Tell me which one it was.

RULES
- Real scores only. Never crop or edit an image to raise a score.
- Save after every stage and send me a side-by-side picture.
- At the end, give the triangle count and list what still differs, what you had to guess and what was left off.
```
