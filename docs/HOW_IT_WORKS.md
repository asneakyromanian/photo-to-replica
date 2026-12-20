# How photo-to-replica works

## The idea

A 3D replica is only worth something if you can say how close it is and where it differs. The skill therefore treats modelling as a loop with a measurement in it: build, render the same view as a reference picture, compare, fix the biggest difference, repeat. Everything else (prompts, checks, groups, exports) exists to make that loop reliable.

## Step 0: the two questions

| Question | Options | Why it is asked |
|---|---|---|
| Poly mode | 1.1 low, 1.2 medium, 1.3 high | Sets the triangle budget and how much detail is modelled instead of baked |
| Detail mode | 2.1 one sheet, 2.2 twenty pictures (4 angles each), 2.3 one picture per view and part | Sets how many pictures the user must make |

They are asked before anything is written, every time, because the answers change the work a lot and only the user knows how much of it they want. Low poly with one sheet is fast. High poly with one sheet leaves most small details as guesses, and the skill says so.

## Step 1: two prompts

- **Prompt A** is for an image generator. It names the exact variant, the look-alikes not to mix it with, the real length and height, the materials, the state (folded, open, closed) and what to focus on. It asks for straight-on views, one scale, a plain background, no text on the object. It never contains the words low, medium or high poly, because generators would draw a faceted toy.
- **Prompt B** is for Claude. It names the modes, the folder, the master picture and the real length, and says how each kind of picture is used.

Both carry the dream loop: make, compare with the master, name the three biggest mistakes, fix only those, repeat. The user approves picture 1 first, because every other picture copies it.

## Step 2: check the pictures

Before building, the pictures are checked against each other: how long the whole object is in pixels, whether left and right agree, whether top and bottom views are rolled to one side, whether part pictures match the whole-object picture, whether text or logos were invented. Each problem is reported with the number of the picture and the exact sentence that fixes it. If the project's `Reference` folder is empty the skill asks where the pictures are; it never falls back to an older set.

## Step 3: master and scale

One picture, the whole-object side view, is the master. Where pictures disagree the master wins; they are never averaged, because two shapes averaged match neither. One real length gives millimetres per pixel.

## Step 4: the build

- Outlines are traced from the master at four times the resolution and extruded. Drawing by eye plateaus around 90% outline match.
- Where a picture shows a curved section (tubes, grips, housings) the part gets a real cross-section, not a flat extrusion. Cutting shapes are made slightly larger than the part so no faces are coplanar, because exact Boolean operations break on coplanar faces.
- Details (slots, serrations, pockets) are cut at measured positions.
- Anything that moves is a separate object with its origin on its pivot, grouped into rigid sub-assemblies. Each group is moved once to test it.
- One material per finish, with darkened crevices and rounded hard-edge shading.
- The model is built live in the user's open Blender so they can watch.

## Step 5: how it is checked

1. **Close-up pairs.** The picture above, the render below, same framing, same part of the object. The three biggest differences in shape, gaps, rounding and material are listed and fixed.
2. **Mesh health.** No open edges, nothing ungrouped, no hollow shells after Booleans.
3. **Outline score.** Overlap of the model's silhouette with each picture. Run again after every geometry change.

If the score falls because the model became more like the picture, the change is kept. Pictures are never cropped or edited to raise a score. When the pictures disagree with each other more than the model disagrees with them, the skill stops and says so.

## Step 6: delivery

Work happens on copies. For selling: remove brand names, check current store rules, disclose AI use, never include the reference pictures. For a game engine: build a light version from the build scripts with lower settings and bake the detail into textures. Anything that uploads is asked about first.

## Why it is built this way

| Rule | Reason |
|---|---|
| Ask both modes first | The answers change the picture count and the triangle budget |
| One master, never an average | Averaged shapes match nothing |
| Measure, never eyeball | Hand-drawn outlines plateau at about 90% |
| Close-up pair over outline score | A model can match 97% and still not look like the picture |
| Real scores only | A made-up or cropped score hides the work that is left |
| Exterior only | No internal mechanism, logos, maker names or serial numbers |
