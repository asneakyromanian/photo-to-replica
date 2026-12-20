# photo-to-replica

A Claude skill: from reference pictures to a detailed 3D replica of any physical object in Blender.
It asks the poly mode (1.1 low, 1.2 medium, 1.3 high) and the detail mode (2.1 one picture, 2.2 twenty pictures, 2.3 one picture per view), writes the prompts for an image generator, checks the pictures, builds the model live in Blender, scores it with side-by-side close-ups, and prepares copies for selling or for a game engine.

Install: copy this folder to `~/.claude/skills/photo-to-replica`. It is meant to be used together with a hard-surface modelling skill that provides `hs_lib.py` (the example scripts load it from `~/.claude/skills/refmatch-hard-surface/scripts/`; that skill is not included here).

Contents: `SKILL.md` (the workflow), `references/` (prompt templates and a worked case), `scripts/check_images.py`, `examples/` (a worked build).

License: MIT (see `LICENSE`).
