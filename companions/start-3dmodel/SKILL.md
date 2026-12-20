---
name: start-3dmodel
description: Starts a new 3D model by asking the user the poly mode and detail mode questions, then writes the reference photo script. Use it when the user types /start-3dmodel, with or without the name of an object.
argument-hint: "[object, for example: medieval axe]"
---

# /start-3dmodel

Object given with the command (may be empty): $ARGUMENTS

The user typed this command to be asked. So ask first, before any file, script or plan.

1. Load the `photo-to-replica` skill and follow its section 0. Ask these together, with the AskUserQuestion tool:
   - **1 Poly mode:** 1.1 Low-poly · 1.2 Medium-poly · 1.3 High-poly
   - **2 Detail mode:** 2.1 Low: 1 picture · 2.2 Medium: 20 pictures, 4 angles in each · 2.3 High: one picture per view
   - **What should I model?** Only if no object came with the command. Offer a few simple objects; the user can type their own.
2. Use only these words for the modes. Never name earlier models in the questions.
3. Skip a question only if the command already answers it, for example `/start-3dmodel axe 1.1 2.1`. Never reuse the modes of the last model.
4. After the answers:
   - no pictures yet: section 1 of `photo-to-replica`. Give both scripts, each with DREAM LOOP in the title and the full THE LOOP section;
   - pictures already sent or in a folder: section 2, check them first.

Do not start building in Blender from this command alone. Building starts when the pictures are in and the user says so.
