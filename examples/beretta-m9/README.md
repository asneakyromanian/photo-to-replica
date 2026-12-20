# Worked example: a pistol built from 20 reference sheets

This is the build that the skill was written from. The 20 images in `reference/` are the sheets that were used: one per part (barrel, slide, frame, grips, trigger, hammer, sights, safety, screws, magazine and so on), each with 8 views (left, right, front, rear, top, bottom, three-quarter, macro detail). They were made with an AI image generator from the prompts in `../../references/prompts.md`.

## How the model was built from them

1. **Check the sheets first.** They were compared with each other before any modelling. There was no picture of the whole pistol from the side, and some part sheets disagreed with the slide and frame sheets. The slide and frame sheets decided the main shape; the other sheets decided details only. See `../../references/beretta-case-study.md` for the full list of mistakes found.
2. **One scale from one real length.** The slide and frame were laid together into one complete side view and scaled from the known real length (217 mm).
3. **Trace, extrude, cut.** Each part's outline was traced from its sheet in millimetres, extruded, and then cut with Boolean operations at measured positions (windows, serrations, pockets).
4. **Separate parts.** 34 separate meshes, grouped as rigid sub-assemblies (slide, frame, barrel, magazine), with the trigger, hammer, levers, buttons, grips and screws each on their own pivot.
5. **Score and look.** The outline of each view was compared with the sheet (silhouette overlap), and then close-ups were compared side by side. `reference/result_outline_check_left.png` is one such check: grey is where model and sheet agree, cyan is model only, red is sheet only (left side about 98%).
6. **Materials and export.** One material per finish (steel, polymer, grip texture), then a baked copy for selling and a light copy for a game engine.

The scripts in `Scripts/` are the real build scripts, kept as they were; they load a modelling helper library (`hs_lib.py`) from a separate skill that is not part of this repository.

## Notice about the images

The images are AI-generated and show a real, trademarked product, so some of them contain its maker's name and markings. They are included only to show how reference sheets look and how they are used. They are **not** covered by the MIT licence of this repository, which applies to the code and text. Do not use them to sell or label a model; remove all brand names and markings from your own work.
