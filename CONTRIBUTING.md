# Contributing

Bug reports, fixes and new kinds of scene are all welcome.

## Set up

```bash
pip install -r requirements.txt
python -m unittest discover tests -v
```

The tests need no Blender or RealityScan and take a few minutes. To check the whole chain, film one of the made-up scenes and rebuild it (a few minutes on a GPU):

```bash
blender -b -P examples/make_example.py -- courtyard work/courtyard
python skills/blender-anything/scripts/solve_scene.py work/courtyard/scene.json work/courtyard/solution.json
blender -b -P examples/rebuild_example.py -- courtyard work/courtyard/solution.json work/courtyard/scene.blend
blender -b work/courtyard/scene.blend -P skills/blender-anything/scripts/blender/render_views.py -- work/courtyard/renders --frames 2,7,19
python skills/blender-anything/scripts/compare.py sheet work/courtyard/renders work/courtyard/frames work/courtyard/compare.jpg 2 7 19
```

## Ground rules

- **Never commit real footage** of homes or people, or anything derived from it. (The README demo is the maintainer's own room, shared on purpose.) Use made-up scenes; `examples/make_example.py` is the place to add one.
- A change to the solver needs a test scene with a known answer. So does a change to scan handling: `tests/test_scan.py` makes scans from a known room.
- Scans of homes are footage too: never commit one, or anything derived from it.
- Changes to the advice in `SKILL.md` or `references/` should say what was tried and what happened. "Reads as rock" beats "looks better".
- Solver and measuring scripts use numpy only. Fitting may use scipy. Blender scripts may use only what ships with Blender.
