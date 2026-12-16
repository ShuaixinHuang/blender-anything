<div align="center">

# BLENDER-ANYTHING

**Film a place on your phone. Get it back as a Blender scene, at real size.**

Give your coding agent a video. It works out where the camera was, measures the scene,<br />
rebuilds it in Blender, matches the light, and tells you what it measured and what it guessed.

<img src="docs/assets/hero.gif" alt="Two square videos playing in step. On the left, a phone pans across a room: a hanging egg chair, patterned curtains, a red wardrobe, a cuckoo clock. On the right, the same shot made in Blender, following it frame by frame." width="726" />

<sub>Left: a phone video. Right: the Blender scene rebuilt from it, filmed by a camera that follows the same path.</sub>

</div>

## What it does

- **Solves the camera** for each frame, along with walls, ground, roofs and objects, in one go.
- **Works in metres.** Floor tiles, bricks or one known door height set the scale.
- **Matches the light.** It fits the phone's changing exposure and lens glow, then corrects colours against the footage.
- **Replays the shot.** The scene includes a camera that follows your phone's path.
- **Shows its evidence.** Every object is listed as measured, estimated or guessed, with an error in centimetres.

It is an agent skill plus ordinary Python scripts. Everything runs on your computer. Your agent does see the frames it looks at, so its provider's privacy terms apply to them.

## Get started

You need [Blender 5](https://www.blender.org/download/), [ffmpeg](https://ffmpeg.org/download.html) and Python 3.10 or newer.

In Claude Code:

```
/plugin marketplace add TiElixir/blender-anything
/plugin install blender-anything@blender-anything
```

Install the Python packages once:

```bash
pip install numpy scipy pillow
```

Then ask:

> Rebuild this room in Blender from D:\videos\living-room.mp4. The floor tiles are 60 cm.

Other agents that read `SKILL.md` folders can use `skills/blender-anything` directly. Only Claude Code has been tried so far.

**No video to hand?** Clone the repository and try a sample: *"Rebuild examples/courtyard/clip.mp4 in Blender. The paving slabs are 80 by 50 cm."*

## Film it well

Five minutes of care here matters more than anything later.

- **Walk, don't just turn.** Depth comes from seeing a thing from two places.
- Move slowly, and keep the lights on. Blurred frames cannot be measured.
- Overlap. Each part of the scene should stay in view for a few seconds.
- Include the floor, and something of known size.
- Finish where you started.

## How well it works

<img src="docs/assets/examples.jpg" alt="Six pairs of pictures, each with the original film frame on the left and the rebuilt Blender render on the right: three of a room lit by an LED strip and three of a sunny courtyard. Walls, furniture, shadows and the glow of the lamp line up." width="900" />

<sub>The two sample scenes, film frame on the left and rebuilt scene on the right. They are made up, so their true dimensions are known and every error below is a real measurement.</sub>

| | night room | courtyard |
|---|---|---|
| cameras solved | 24 of 24 | 24 of 24 |
| typical position error | 0.8 cm | 1.6 cm |
| focal length | 636 px, true 640 | 642 px, true 640 |
| exposure, against the true value | within 0.2 stops | within 0.01 stops |

These are clean test films where a script places the marks, with human-sized slips added. Real footage has blur and clutter. On the real 33-second clip at the top of this page, 32 of 38 frames solved from rough guesses, with marks 1.6 px off at the median. Room sizes came out within about 5% of a careful hand-tuned solve of the same clip.

**Works well:** rooms, shops, facades, streets, courtyards, furniture, boxy objects.

**Works badly:** trees, terrain, water, crowds, mirrors and glass walls. Use photogrammetry or Gaussian splatting for those.

**Stays approximate:** cloth folds, small clutter and patterns are made to resemble the original, not copied. Anything the video never shows is a guess, and is labelled as one.

The room at the top also went through several rounds of corrections by hand, and its frame-by-frame path was refined for the demo by aligning renders to the video.

It is not one-click. The agent marks points, reads error reports and goes round several times. A detailed room can take an hour or more.

## How it works

1. **Look.** Pull frames, find out when it was filmed and what lights it.
2. **Mark.** Note where corners, screws and tile joints appear in each frame.
3. **Solve.** Find the cameras and surfaces that explain all the marks at once.
4. **Build.** A Python script makes the scene from those measurements.
5. **Match.** Fit exposure and glow, then correct colours.
6. **Compare.** Put renders beside frames, fix what differs, repeat.

### The scripts

They work without an agent too.

| script | what it does |
|---|---|
| `frames.py` | extract frames, contact sheets, pixel grids for marking |
| `solve_scene.py` | cameras, surfaces and points, with standard errors |
| `measure.py` | turn a pixel into a position; find the sun from a shadow |
| `flatten.py` | look straight at any floor or wall |
| `fit_look.py` | the phone's exposure and lens glow |
| `compare.py` | side-by-side sheets and colour ratios |
| `blender/kit.py` | build surfaces, objects, cloth, cushions, fur, light, cameras |
| `blender/render_views.py` | render from the solved cameras |
| `blender/snapshot.py` | see what someone changed in a .blend before replacing it |

## Documentation

- [The workflow](skills/blender-anything/SKILL.md), as your agent reads it
- [scene.json](skills/blender-anything/references/scene-config.md): the solver's input, and how to mark points well
- [Light, materials and soft things](skills/blender-anything/references/light-and-materials.md): what reads as real and what does not

## Please film kindly

A video of a home shows how someone lives. Film places you are allowed to film, and ask before sharing a model of someone else's. The skill tells your agent to leave people out and to replace readable screens, letters and number plates.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). New kinds of test scene are especially welcome.

## Thanks

The shape of this project, an agent that looks inside something, shows its evidence and then rebuilds it, is inspired by [REA: Reverse Engineer Anything](https://github.com/morluto/rea). No code is shared, and the projects are not affiliated. This project is also not affiliated with or endorsed by the Blender Foundation.

## License

[MIT](LICENSE)
