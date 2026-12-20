<p align="center"><img src="docs/banner-m7.png" alt="photo-to-replica: reference pictures to a measured 3D replica in Blender, with a rifle render built this way" width="100%"></p>

# USE OPUS FOR BEST RESULTS

> **This skill needs a strong model.** It traces outlines, writes long Blender scripts and judges close-up comparisons, and weaker models skip the checks and call a flat blockout "done". Run it on **Claude Opus** (the strongest model you have), not on a small or fast one.
> In Claude Code type `/model` and pick Opus before you start. The skill also reminds you in its first reply.


# photo-to-replica

[![Built on dream-loop by @achimala](https://img.shields.io/badge/built%20on-dream--loop%20by%20%40achimala-2ea44f)](https://github.com/achimala/dream-loop) [![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

> The dream loop in this skill is based on [achimala/dream-loop](https://github.com/achimala/dream-loop) by [@achimala](https://github.com/achimala) (Anshu Chimala). Thank you for the idea.

A skill for Claude that turns reference pictures of a physical object into a **measured, checked 3D replica in Blender**: a tool, a device, a vehicle part, a prop, an instrument, an appliance.

It does not guess. Outlines are traced from the pictures in millimetres, parts are built separately, and the result is compared with the pictures twice: with an outline score and with side-by-side close-ups. The close-up comparison has the last word.

## Support the project

If this skill helped you, **please star the repo** (the star button at the top right). It tells me people find it useful, so I can build more projects and keep improving the skill. Bug reports and ideas are welcome in the Issues tab.

## What you get

- Two questions up front (how detailed, how many pictures) so nobody makes 37 pictures for a light game prop.
- Ready-to-paste prompts for an image generator, with a repeat-until-right loop inside them.
- A check of the pictures before any modelling: missing views, tilted views, left and right that disagree, invented text.
- A live build in your open Blender, in separate, grouped parts that can move.
- A report with real numbers: triangles, outline scores, what still differs, what was guessed, what was left off.
- Copies for selling or for a game engine.

## How it works, in one minute

1. **Ask.** Poly mode: `1.1` low (about 25,000 triangles), `1.2` medium (about 150,000), `1.3` high (about 500,000). Detail mode: `2.1` one sheet, `2.2` twenty pictures with four angles each, `2.3` one picture per view and part.
2. **Write two prompts.** Prompt A goes to the image generator and asks for straight-on, same-scale reference pictures on a plain background. Prompt B goes back to Claude and describes the build. Both contain the "dream loop": make, compare with the master, list the three biggest mistakes, fix, repeat.
3. **Check the pictures.** One picture is the master and it wins every disagreement. Pictures that disagree with it are reported with the exact sentence that fixes them.
4. **Measure.** One known real length turns pixels into millimetres.
5. **Build.** Each part's outline is traced from the master and extruded; round parts get a real round section; details are cut at measured positions; one material per finish.
6. **Compare and fix.** Render the model with the same framing as each picture, put the picture above and the render below, list the three biggest differences, fix them, count the triangles, repeat.
7. **Deliver.** Bake the detail into textures and export GLB and FBX, or make a light copy for a game engine.

The longer version, with the reasons behind each rule, is in [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md).

## Where the pictures and the project go

Every model gets its own project folder with four sub-folders. Claude creates it when you pick the object; you only need to put the pictures in `Reference`.

```text
Documents/guns/ <NAME>_REPLICA/
  Reference/    your pictures, numbered in the order of the list: 01_..., 02_..., ...
  Scripts/      the build scripts (Claude writes these)
  Renders/      renders, side-by-side pictures, scores (Claude writes these)
  Final/        the .blend file and the exports (GLB, FBX, textures)
```

Use any parent folder you like; `Documents/guns` is just the default in the skill. Keep one project per object, and when you start a different poly mode for the same object, use a new folder (for example `<NAME>_HIGH`) so the old version stays untouched.

**Giving Claude the pictures: two ways**

| Way | How | Good for |
|---|---|---|
| **Folder (best)** | Save the pictures into `Reference/` and write "the images are in". | Many or large pictures. Nothing gets scaled down, and Claude can re-read them any time without using the chat. |
| **Drag into the chat** | Drop the files into the message box (a batch at a time). | A few pictures, or a quick start. Claude saves them into `Reference/` first. |

If the folder is empty, Claude says so and asks where the pictures are. It never builds from an older set by mistake.

**Rules for the files**
- PNG, JPG or WebP. Landscape 16:9 at the highest resolution your generator allows. The whole object should be at least about 1,000 pixels long in the master picture; more is better, because smaller pictures turn small parts into guesses.
- Number them in the order of the list in prompt A, with a short name: `01_master_sides.png`, `02_whole_top_bottom.png`, `07_part_receiver.png`. The numbers are how Claude and you refer to a picture ("image 7 is wrong").
- One object per picture, straight on, plain light background, no labels or arrows drawn on the picture.
- Image 1 is the master. Approve it before making the others, because every other picture copies it.
- Keep the originals. Claude converts copies if it needs to.

**What to tell Claude with the pictures:** the real length of the object in millimetres (one number is enough), the modes you chose, and the project folder. Then paste prompt B.

## The dream loop

The dream loop is the heart of the skill, based on [achimala/dream-loop](https://github.com/achimala/dream-loop) by [@achimala](https://github.com/achimala). It is a fixed cycle of **make, compare, name the mistakes, fix only those, repeat**, and it appears in both prompts: the one for the image generator and the one for the build. It is called a dream loop because you start from the target you dream of (the reference picture) and keep closing the gap to it, one honest measurement at a time.

**In the picture-making prompt (prompt A)**
1. Make the images of the batch, using the approved master picture as the input.
2. Compare each one with the master: same proportions, same details in the same places, same colours, straight on, plain background?
3. Name the mistakes. If there is one, make that image again and change nothing else.
4. Write "IMAGE n DONE" only for images with no mistake, then wait for `NEXT`.

**In the build prompt (prompt B)**
1. Render the model in the same views and framing as the pictures.
2. Score the outline of every view and make side-by-side close-ups, picture above and render below.
3. Look very closely at thin edges, controls and joins. A good outline score does not mean the model looks like the picture.
4. List the three biggest differences, fix them, keep a change only if it is better.
5. Count the triangles against the chosen budget, then go back to step 1.

**When it stops:** when the side views reach about 97% and the close-ups look the same, or when the pictures disagree with each other more than the model disagrees with them. In both cases the skill says which one it was.

**Rules that keep it honest:** real scores only, never cropping or editing a picture to raise a score, the picture decides the shape and the model never "improves" it, and every stage is saved and shown.

## Install

The skill comes with two companions that it needs. Copy all three folders into your skills folder, then start Claude Code with Blender and a Blender MCP connection available.

```bash
git clone https://github.com/asneakyromanian/photo-to-replica
cd photo-to-replica
mkdir -p ~/.claude/skills/photo-to-replica
cp -r SKILL.md references scripts examples ~/.claude/skills/photo-to-replica/
cp -r companions/refmatch-hard-surface companions/start-3dmodel ~/.claude/skills/
```

On Windows PowerShell:

```powershell
git clone https://github.com/asneakyromanian/photo-to-replica
cd photo-to-replica
$s = "$HOME\.claude\skills"
New-Item -ItemType Directory -Force "$s\photo-to-replica" | Out-Null
Copy-Item -Recurse SKILL.md,references,scripts,examples "$s\photo-to-replica"
Copy-Item -Recurse companions\refmatch-hard-surface,companions\start-3dmodel $s
```

| Folder | What it is |
|---|---|
| `photo-to-replica` | The main skill: questions, prompts, checks, build, delivery |
| `refmatch-hard-surface` | The modelling tools: tracing, Booleans, materials, scoring, baking. The example scripts load `hs_lib.py` from here. Needs Python with OpenCV |
| `start-3dmodel` | The `/start-3dmodel` command that asks the two questions and starts a project |

Say what you want to model, or type `/start-3dmodel`. The scripts find the companion with `~/.claude/skills/...` and expand it themselves, so no path editing is needed.

## What is in the repository

| Path | What it is |
|---|---|
| `SKILL.md` | The skill: the whole workflow, step by step |
| `references/prompts.md` | The prompt templates: sheet, 20 pictures, one picture per view, one small part, and the build prompt |
| `references/beretta-case-study.md` | A full worked round with a timeline and every mistake |
| `scripts/check_images.py` | Checks a folder of pictures: sizes, scale, left against right, cropping |
| `examples/beretta-m9/` | The scripts and the 20 reference sheets of a finished pistol build (see its README) |
| `companions/` | The two skills it needs: `refmatch-hard-surface` and `start-3dmodel` |
| `docs/` | Banner and the long explanation |

## Lessons the skill is built on

- **A high outline score can still look wrong.** One model matched its pictures to about 97% on both sides and still looked like a flat blockout next to them. The outline cannot see round versus flat sections, missing gaps between parts or flat materials. So the close-up pair is the main check and the score is secondary.
- **Tracing beats drawing.** Outlines drawn by eye stopped at about 90%. Outlines cut from the picture at four times the resolution reached 97% quickly.
- **A flat outline extruded is a block.** Tubes, handles and housings need their real cross-section.
- **Pictures decide the ceiling.** If the whole object is under about 1,000 pixels long, small parts are guessed. For high detail the master view should be as large as the generator can make it.
- **Pictures from a generator disagree with each other.** Pick one master and say which pictures you will not follow.

## Limits

- It builds the outside only: no internal mechanism, no logos, no maker names, no serial numbers.
- It is as good as the pictures. Generated top, bottom, front and rear views are often rolled or inconsistent, and no modelling fixes that; the skill says so instead of chasing the number.
- A detailed bake can take 10 to 20 minutes.

## Credits

The **dream loop** idea (make a target, build toward it, have a critic compare the result with the target, loop until it matches) comes from the [dream-loop](https://github.com/achimala/dream-loop) skill by Anshu Chimala ([@achimala](https://github.com/achimala), [@anshuc](https://x.com/anshuc)), published under the MIT licence. This repository adapts that idea to reference pictures and measured 3D replicas in Blender: the loop here compares renders with reference pictures, scores outlines, and checks side-by-side close-ups. The adaptation and any mistakes in it are this repository's own.

## Licence

Code and text: MIT, see `LICENSE`. The images under `examples/` are generated pictures of a real product and are **not** covered by it; see the notice in `examples/beretta-m9/README.md`.
