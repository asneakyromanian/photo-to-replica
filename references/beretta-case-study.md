> Times are the user's local time. "You" is the user, "I" is Claude.

# How the Beretta was made

You sent 20 photo sheets and one long prompt at 18:43 on 18 December 2026. The model was in your Blender by 19:13, and after two rounds of your feedback it was fixed by 19:33. The sale and Roblox versions were finished later that night.

| Result | Value |
|---|---|
| Real length used | 217 mm |
| Parts | 34 separate meshes |
| Triangles | about 147,000 with the magazine (141,000 before the last polish) |
| Side outline match | **98.4%** left, **98.7%** right |
| Weakest views | front 87.9%, rear 90.7%, baseplate front 86.5% |
| File | `Documents\guns\M9_REPLICA\Final\m9_replica.blend` |

## Timeline

| Time | What happened |
|---|---|
| 18:43 | You sent the Beretta prompt with 20 sheets. |
| 18:45 | I answered with 21 finished prompts and a list of mistakes in the sheets. You wrote "start building" |
| 18:47 | Sheets saved to a project folder. Measuring started |
| 18:49 | Slide sheet and frame sheet laid together into one complete pistol to measure against |
| 18:55 | First full test build in the background |
| 19:01 | Outline fixed: 98.4% and 98.7% on the sides |
| 19:05 | You asked to open Blender |
| 19:06 | "i only see a cube": I had only been building in the background |
| 19:13 | The pistol was built live in your window, saved and grouped |
| 19:13 | "this isnt looking to good", with a screenshot |
| 19:24 | Trigger guard and checkering rebuilt. Then "the button!!!" |
| 19:33 | Magazine button rebuilt. You asked for a folder to sell it from |
| 19:56 | The app was closed during the texture work |
| 23:53 | Work continued |
| 00:04 | You asked for a Roblox version |
| 00:50 | Sale folder and Roblox version both finished |

## Step by step

### 1. The sheets were checked against each other
Before building I compared all 20 sheets. There was **no picture of the whole pistol from the side**, and several part sheets showed a different shape from the slide and frame sheets. The rule I used: the slide and frame sheets win. 

### 2. Pixels became millimetres
One real size, 217 mm, set the scale.

| Sheet | One pixel is worth |
|---|---|
| Slide | 0.36 mm |
| Markings | 0.45 mm |
| Frame | 0.72 mm |

My first scales left the slide 3–5 mm off the frame. The markings sheet shows the front of the gun with slide and frame together, so it tied the two scales to each other.

### 3. Two sheets became one target
The slide sheet was laid over the frame sheet at those scales. The model was measured against this picture (`Renders/target_left.png` in the project):

### 4. The outlines were traced and given thickness
Each outline was written down as points in millimetres, then turned into a solid. The widths came from the front, rear and top views. Grooves, holes, the open top and the pockets were cut at measured positions. This is the same method as the Glock.

### 5. Parts stayed separate
Slide, Frame, Barrel and Magazine each move on one handle. Trigger, hammer, slide stop, takedown lever, magazine button, grips and screws are separate, each with its own pivot.

### 6. One material per finish
Dark blued steel for the slide, slightly lighter steel for the barrel, a more matte frame, small steel controls and black polymer grips, plus white sight marks and one red dot. The photos gave the colours. They were never used as textures.

### 7. Test build, then live build
The whole build is a script. It ran in the background first, then part by part in your open Blender.

### 8. Scoring
Each view was compared with its sheet: how much the two outlines overlap.

| View | First test build | Final |
|---|---|---|
| Left side | 94.4% | **98.4%** |
| Right side | 95.0% | **98.7%** |
| Slide from the front | 87.1% | 87.9% |
| Slide from the rear | 90.0% | 90.7% |
| Slide from the top | 95.5% | 95.8% |
| Left grip | 97.4% | 96.4% |
| Right grip | 97.0% | 94.9% |
| Magazine, side | not scored yet | 98.5% |
| Baseplate, top | not scored yet | 99.4% |

- Part of the jump from 94% to 98% was a correction of the measuring itself. The first mask read shiny reflections on the slide as holes. With that corrected, the same first shape scored 98.1%.
- The grip scores went **down**. Most likely this is because I moved the cut-out around the button and the edge of the right grip away from the sheet, so that the parts fit each other.
- Front and rear stay low partly because the sheets disagree with each other. The sheet draws the slide narrower from the front than the other views allow.

## What went wrong, and the fix

### "i only see a cube"
I had been testing in the background, so no Beretta file existed yet. **Rule now:** create and save the project file before saying the build has started.

### "this isnt looking to good"

- **Trigger guard:** it is only about 2.5 mm thick there, and my edge rounding was larger than that can hold, so the surface folded over itself. I rebuilt it as one smooth ring whose rounding follows the thickness.
- **Checkering:** whole diamonds were dropped at the border. Now the pattern is trimmed to a clean line.

The outline score was already above 98% at that moment. **An outline cannot show a bad surface.** This is the most important lesson of the project.

### "the button!!!"
The grip covered almost half of the magazine button, and the button sat off-centre. On the frame sheet the button is only about 12 pixels wide, so its position could not be read well. Now the button, its pocket and the grip cut-out share one centre point.

### The automatic low version ruined the grips
Reducing the model automatically for Roblox destroyed the grips. I made the light version from the build script instead and baked the detail into textures: 12 parts and 75,279 triangles.

### Selling on Sketchfab
Its store closed in October 2024, so the sale folder is made for Fab. Both copies say "CAL. 9mm" and use no brand name.

## What was left out on purpose
- Maker's name, logo and the invented number "65490" from sheet 20
- All internal parts: it is an exterior-only model
- Sheet details that clash with the rest: the boxy barrel, the tall baseplate rails as a fitted part, the clamp under the front sight

## Why it worked
1. **The slide sheet was good.** The slide is 555 pixels long there, and its left and right views agree.
2. **One real size** made everything measurable.
3. **Sheets had a ranking,** so disagreements were settled the same way every time.
4. **Your short feedback with a screenshot** pointed straight at what the scores had missed.

## The 20 pictures, and how far each could be trusted

| # | Sheet | Verdict | What was wrong or missing |
|---|---|---|---|
| 01 | Slide | Best sheet of the set | The front view makes the slide narrower than the other views do, so front and rear scored only 88–91%. |
| 02 | Frame | Important, but too small | The frame is only 267 px long and fills under half of its box. The magazine button is about 12 px wide, which is why I placed it badly at first ("the button!!!"). |
| 03 | Barrel | Not followed | It is a different type of barrel from the one on the slide sheet. The generator designed a new part instead of copying the gun. |
| 04 | Slide details | Second look only | It repeats sheet 01 instead of showing the bare slide without barrel and sights. |
| 05 | Left grip | Good | Left and right grips are joined into one piece in the front, rear, top and bottom views. The medallion has the maker's logo, which I left plain. |
| 06 | Right grip | Good | Joined panels again. Its front edge did not fit the frame sheet, so I moved it in by about 2 mm. |
| 07 | Trigger guard | Second look only | The opening has a different shape from the frame sheet, and the cut edge shows inner slots that are not needed. |
| 08 | Dust cover | Second look only | It fades out at the trigger guard, and the rear profile does not match the frame sheet. |
| 09 | Trigger | Very good | It also shows a rear arm that is hidden inside the gun. I left that out. |
| 10 | Hammer | Partly followed | The lower half is an internal part. The hammer also sits about 5 mm differently on the slide and frame sheets. |
| 11 | Safety lever | Partly followed | The lever is longer and wider than the one on the slide sheet, and the joining rod is internal. |
| 12 | Slide stop | Good, with one mistake | The long pin is at opposite ends in the top and bottom views. I skipped a small tab on top that the gun does not show. |
| 13 | Takedown lever | Not followed | On the frame sheet the same lever is a short teardrop shape. |
| 14 | Magazine button | Very good close-up | It shows the part alone, so it cannot say where the button sits. |
| 15 | Front sight | Partly followed | The M9's front sight is one piece with the slide. The clamp underneath is invented. |
| 16 | Rear sight | Good | It is taller than the one on the slide sheet. |
| 17 | Magazine | Good | Left and right views agree only about 93% because the top edge differs. |
| 18 | Magazine baseplate | Followed, but does not fit | You asked for a plate flush with the magazine, and the tall rails make that impossible. |
| 19 | Grip screw | Good | Nothing important. The thread is never visible. |
| 20 | Markings and whole gun | More useful than planned | The side views are cut off behind the trigger. It includes the invented number "65490" and the maker's name. I left both out. |
