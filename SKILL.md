---
name: photo-to-replica
description: From reference pictures to a detailed 3D replica of any physical object in Blender (a tool, device, vehicle, furniture, prop, weapon, instrument, appliance, building part). ALWAYS use it, before writing anything, when the user wants a prompt or script for reference photos or images of something to model (for Gemini or any image generator); it first asks two questions, poly mode (1.1 low-poly, 1.2 medium-poly, 1.3 high-poly) and detail mode (2.1 one picture, 2.2 twenty pictures with 4 angles each, 2.3 an individual picture for each view and part), then writes the matching script. Also use it when the user types codes such as "1.2 2.3", says "dream loop" together with reference sheets, sends or points to a batch of reference pictures, says "the images are in" or "start building", asks which photos make a good model, or wants any object built from pictures. Covers the questions, the scripts, checking pictures, building live in Blender, scoring, and sale or game-engine copies. Use together with refmatch-hard-surface.
---

# Photo to replica

The user makes pictures, you check them, then you build the object live in Blender and prove how close it is. This skill covers the whole path for any object that can be photographed. The modelling tools themselves (tracing, Booleans, materials, scoring scripts) live in the `refmatch-hard-surface` skill: load it before step 4.

Find out which step the user is at and start there:

| What they have | Start at |
|---|---|
| Only an idea ("make me a prompt for a lamp") | 0, then 1 |
| Pictures, pasted or in a folder | 2 |
| Checked pictures, or "start building" | 3 (ask the poly mode first if it was never chosen) |
| A finished model ("I want to sell it", "put it in a game") | 6 |

Worked examples with numbers and mistakes are in `references/` (read one the first time; they show what a good and a bad round looks like). Working scripts are in `examples/` and `scripts/`.

## Model reminder (do this first)

This workflow needs the strongest model. In your first reply of a new project, say in one line: "For best results run this on Claude Opus (`/model`)." Say it once per project, then carry on. If you know you are running on a small or fast model, say that quality will suffer and keep the close-up checks anyway.

## 0. Ask first: poly mode and detail mode

**Never write a photo script before the user has chosen both modes.** The two choices change how many pictures they must make and how heavy the model gets, and only they know how much work and detail they want.

The command `/start-3dmodel` (its own small skill) starts exactly this step.

Ask both in one go. With the AskUserQuestion tool, use two single-choice questions with exactly these options, and add the object as a third question only if they did not name it:

| Header | Question | Options (label: description) |
|---|---|---|
| Poly mode | 1. How detailed should the 3D model be? | `1.1 Low-poly`: about 25,000 triangles, light, best for games, built with the dream loop · `1.2 Medium-poly`: about 150,000 triangles, all controls and surface texture modelled, built with the dream loop · `1.3 High-poly`: about 500,000 triangles, every rib, screw and edge, for renders, built with the dream loop |
| Detail mode | 2. How many reference pictures do you want to make? | `2.1 Low: 1 picture`: one sheet with all views, fastest, dream loop included · `2.2 Medium: 20 pictures`: 4 angles in each picture, dream loop included · `2.3 High: one per view`: 33 to 37 individual pictures, the closest match, dream loop included |

Without that tool, send this and stop:

```text
Choose one from each line and reply with the two numbers, for example "1.3 2.3":

1 POLY MODE: 1.1 Low-poly · 1.2 Medium-poly · 1.3 High-poly
2 DETAIL MODE: 2.1 Low, 1 picture · 2.2 Medium, 20 pictures with 4 angles each · 2.3 High, an individual picture for each view and part

The dream loop is included in every mode.
```

- **Use only these words.** Keep earlier models out of the questions: never write "like the last one" or name a previous object in a question, an option or a finished prompt, unless that is the object itself.
- **Already answered?** If the request holds the codes or says it in words ("high poly, one photo"), take that and do not ask again. If only one mode is given, ask only for the other.
- **Every new object gets asked again.** Do not reuse the modes of the last model or pick a default.
- **Every combination is allowed.** Say one sentence when the choices pull apart, then carry on with what they chose:
  - 1.3 with 2.1: one picture cannot show enough for a high-poly model, so small details would be guesses. 2.2 or 2.3 fits better.
  - 1.1 with 2.3: works, but most close-ups show detail the light model will not have.
- Start the answer with the choice, for example `Modes: 1.3 high-poly, 2.3 individual pictures, dream loop on`, and write the same line into prompt B, so that the build later uses it.

Triangle guide for you only, not for the questions: a small hard-surface object of simple shapes is about 25,000 at low mode; a detailed object with ribbed or knurled parts reaches 150,000 to 500,000 at medium and high, most of it in repeated texture (ribs, grooves, grip patterns).

### The dream loop is on in every mode

There is no mode without it and it is not a question. Check this table before sending the prompts:

| Mode | Prompt | What its loop does |
|---|---|---|
| 2.1 | A | makes the sheet, compares all views with the master view, remakes the sheet until no mistake is left |
| 2.2 | A | makes 4 pictures (about 16 angles), compares each with image 1, remakes wrong ones, then NEXT |
| 2.3 | A | makes 4 pictures, compares each with image 1, remakes wrong ones, then NEXT |
| 1.1, 1.2, 1.3 | B | renders the model, scores it, compares close-ups side by side, fixes the 3 biggest differences, counts the triangles, repeats |

Before sending, read both finished prompts once more: each has "DREAM LOOP" in its title and a complete "THE LOOP" section. If one is missing, the prompt is not ready.

## 1. Write the prompts

Templates are in `references/prompts.md`. Read it, then take the pieces for the chosen modes:

| Choice | Take |
|---|---|
| 2.1 | Script 2.1 |
| 2.2 | Script 2.2 with the image list that fits the object |
| 2.3 | Script 2.3 with the image list that fits the object |
| 1.1 / 1.2 / 1.3 | the FOCUS line for the script, and the MODEL DETAIL block for prompt B |

Fill everything in and give the user text they can paste as it is.

- **Fit the list to the object.** The template lists are examples for a handheld and a long object. For anything else, keep the whole-object images first, then close-ups of every side, then one image per visible part, and end with a materials image. Every visible part appears once. Always 20 images in 2.2.
- **Give two prompts:** one for the image generator (prompt A, the photo script) and one for you (prompt B, the build). Say clearly which goes where, because the user may paste the generator prompt back here and expect pictures. If you have no free image generator, say so in the first sentence.
- **Always keep the dream loop.** Both prompts start with the title "DREAM LOOP: ..." and contain the complete THE LOOP section from the template, in every detail mode, also with one picture and also when you adapt the script to another object. A shortened loop was noticed at once.
- **Never write "low-poly", "medium-poly" or "high-poly" in prompt A.** Image generators would draw a faceted toy. The poly mode belongs in prompt B; prompt A only gets its FOCUS line.
- **Four separate image files per reply** in 2.2 and 2.3, once the master is approved. One image per reply meant dozens of replies. In 2.2 each file holds 4 angles; say both numbers clearly, because generators mix them up.
- **The whole object comes first and biggest.** A sheet whose whole object is only a few hundred pixels long cannot place small parts. Image 1 is always the whole object. For high-poly work, put only two views in image 1 (one above the other, each filling 95% of the width) so the object is about twice as long in pixels, and move the other whole-object views to image 2. Merge two part images to keep the count at 20.
- **Ask for the largest file the generator can make.** Resolution decides how much of the detail is measured and how much is guessed.
- **The user approves image 1 before anything else.** Every other image copies it, so a wrong master spoils them all. Offer to check it.
- Real photos work too, under the same rules: one object, straight on from far away with zoom, plain light background.

## 2. Check the pictures before building

Look in the project's `Reference` folder first. If it is empty, say so and ask where the pictures are: pictures dragged into the chat live in the app's session folder, not in the project. Never build from an older set of pictures instead of the one the user just announced.

```bash
python scripts/check_images.py FOLDER --master FILE --mm REAL_LENGTH --out TEMP_DIR
python scripts/check_images.py --compare LEFT RIGHT --mirror
```

Then look at the contact sheets yourself, because the script only measures outlines. It marks rows with "check": those need your eyes, they are not proof of a fault. Round and small parts often trigger it.

Look for:
- **Too few pictures for the chosen detail mode.** 2.1 is 1 file, 2.2 is 20, 2.3 is the number in its list. Name the missing ones.
- **No picture of the whole object.** Ask for it.
- **Top and bottom views rolled to one side.** Protruding parts (a handle, a magazine, a leg) must not show their side.
- **Parts that differ from the whole-object view** in shape, or with details at opposite ends in two views.
- **Invented details:** numbers, text, logos, extra parts, two parts joined as one.
- **Too few pixels.** If the whole object is under about 1,000 pixels long, small controls cannot be placed reliably.
- **Left and right that disagree** (under about 95% match). Pick the master side and say which pictures you will not follow.

Report it as a short list: image number, what is wrong, how much it matters, and the exact sentence that fixes it (see section 7 of the prompts file). Recommend the one or two images worth remaking. If the user says "start building", build: do not hold the work up over small parts.

Folder beats pasting: pasted pictures can be scaled down and use tokens every time. If they were pasted, save them to `<PROJECT>/Reference/` with clear names first.

## 3. Choose the master and the scale

1. Pick **one** master that decides every outline. It is the whole-object side view (in 2.1 and 2.2 the main view inside image 1), or the largest sheet if there is none. When pictures disagree, the master wins. Do not average them: two shapes averaged match neither.
2. Set mm per pixel from the one known real length.
3. If there is no whole-object view, lay the main sheets together at their own scales and check that the total equals the real length.
4. Write the measurements down as named numbers in the build script, so that a fix is one edit and a rebuild.
5. Tell the user which pictures you will not follow.

## 4. Build

Load `refmatch-hard-surface` and follow its tracing, building and material steps. On top of that:

- **Build to the chosen poly mode.** If nobody chose one, ask for it before building (only question 1; the pictures already show the detail mode).

| | 1.1 Low | 1.2 Medium | 1.3 High |
|---|---|---|---|
| Triangles, whole object | about 25,000 | about 150,000 | about 500,000 |
| Round parts, sides | 24-32 | 48-64 | 96 or more |
| Rounded edges, steps | 1-2 | 2-3 | 3-4 |
| Surface texture, engraving, screw slots | baked into textures | modelled | modelled |
| Ribs, stamped grooves, wear | main ribs only | modelled, light wear | all modelled, scratches and worn edges in the material |

  Count the triangles after each round and say the number. Going over is fine only in 1.3; in 1.1 and 1.2 cut the least visible detail first. Make a light version by lowering these settings in the build script, not with automatic reduction.
- **Trace, do not guess.** Cut each part's outline from the master at 4x upsampling and extrude it. Outlines drawn by eye plateau around 90% silhouette.
- **A flat outline is not a round part.** Extruding a side outline gives a block. Where the pictures show a curved section (tubes, handles, housings, grips), give the part its real cross-section: intersect the extrusion with a rounded-rectangle or elliptical section, or build it as a lathe or a sweep. Make the cutting shape 0.5 mm larger than the part so that no faces are coplanar; exact Booleans break on coplanar faces and leave hollow shells.
- **With one picture (2.1)** everything the sheet does not show is a guess. List those guesses for the user.
- **Rehearse in the background, then rebuild in the user's open Blender** part by part, so they can watch. `examples/beretta-m9/Scripts/live.py` does this with a timer, and `dry.py` rehearses the same build. Copy them and adapt the names.
- **Create and save the project file before saying you are building.** The user opened Blender, saw only the default cube and was rightly annoyed.
- **Round edges by local thickness.** A rounding radius above about a third of a thin part's thickness folds the surface over itself. For thin curved bows use a ring of quads between two outlines (`ring_plate` in the example).
- **Give mating parts one shared centre.** A button, its pocket and the cut-out around it must read the same constant.
- **Trim repeated textures** (checkering, knurling, ribbing) to a clean border instead of dropping whole cells, which leaves ragged steps.
- **Keep moving parts separate and grouped as rigid sub-assemblies**, each with its origin on its pivot: anything that folds, slides, rotates, opens or is removed. Move every group once to test it. Fixed small parts (screws, rivets, pins) are separate objects too.
- **Exterior only.** Leave out internal mechanisms, logos, maker names and serial numbers, and say that you did.

## 5. Check from close up, then score

**A good outline score does not mean a good model.** One model scored above 97% on both sides while the user said it did not look like the picture at all: the outline score cannot see round versus flat sections, missing gaps between parts, plain-box shapes or flat material. Always do the close-up comparison below first and let it overrule the number.

1. **Side-by-side close-ups, same framing.** Render the model from the same side as a close-up picture, framed the same way, and put the picture above and the render below in one image. Do this for every area: ends, joins, thin parts, each control, both sides. List the 3 biggest differences in shape, gaps, rounding and material, and fix them. Set the render camera by dimensions (distance and focal length give the visible width in mm); check the pair really shows the same area, or the comparison is worthless.
2. **Mesh health:** no open edges, nothing ungrouped, no hollow shells after Booleans.
3. **Outline score** for each view against the master, plus side-by-side pictures. Run it again after every geometry change; old scores are out of date.
4. Keep a change only if it looks better in the pair. If the outline score drops because the model became more like the picture (for example a visible gap now shows), say so and keep the change.
5. Stop when the pictures disagree with each other more than the model disagrees with them, and say so. Top, bottom, front and rear views rolled by the generator cannot be fixed by modelling; do not chase their scores.

Never crop, mask or edit a picture to raise a score. If you repair a mask, say what and why.

Report the modes, the triangle count, the sides, the weaker views, what still differs, what you had to guess and what was left out. Save and send a picture after each stage.

## 6. Copies for selling or for a game engine

Work on copies. Ask before any upload, because uploads can be permanent.

- **Selling:** remove brand names from the model, file names, title and tags. Look up current store rules, fees and comparable prices; do not rely on memory. Disclose that it was made with AI. Never include the reference pictures. Re-open every exported format to test it.
- **Game engine (Roblox or other):** the detailed model is too heavy. Make the light version from the build scripts with a low setting, then bake the detail into textures. Automatic reduction ruins fine shapes. Check the current triangle limit per mesh, then render from the exported file, not from the working file.
- **Baking and export:** the bake of a detailed model can take 10 to 20 minutes; run it headless on a copy and keep the working file. Re-import the exported file and print its size in metres, mesh count and material names.

## Working with this user

- They write short messages, often in capitals when something is wrong. "It doesn't look like the picture!" means do a side-by-side close-up comparison now and fix what you see, not defend the score.
- Send a picture at each stage and say plainly what is still wrong.
- Keep the projects in `Documents/guns/<NAME>_REPLICA/` with `Reference`, `Scripts`, `Renders` and `Final`. Keep a copy of the old version when starting a different poly mode on the same object, in a new folder.
