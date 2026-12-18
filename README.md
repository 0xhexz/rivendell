# Rivendell, built in Sculta

Rivendell generated from scratch as [Sculta](https://www.npmjs.com/package/sculta-3d) geometry —
a pure-Rust headless 3D modelling engine driven by its `Sculta-Pipe` language.

Everything here is parametric: the gorge, the cliff terraces, the arcades, the pavilion tower,
the cascades and the planting are all emitted from Python into `.sculta` scripts, which Sculta
evaluates into watertight meshes.

## Contents

| Path | What it is |
| --- | --- |
| `gen.py` | noise, colour and emitters shared by the scene modules |
| `terrain.py` | gorge walls, the river Bruinen, talus, ridge backdrop |
| `arch.py` | terraces, arcades, balustrades, stairs, pavilion, towers, hall, bridge, falls, groves |
| `main.py` | assembles a scene and renders it |
| `make_video.py` | encodes `out/rivendell.mp4` from the stills |
| `out/rivendell_wide.sculta` | the whole valley (150 parts, 578 instances) |
| `out/rivendell_detail.sculta` | the upper terraces, framed as a close-up |
| `out/*.glb` | glTF exports, watertight, materials included |
| `out/*_iso.png` | 2000px and 1600px studio renders |
| `out/rivendell.mp4` | 1920x1080, 30fps, 23s |

## Rebuild

```bash
npm install sculta-3d@0.4.7
python3 main.py wide   iso 2000     # valley establishing render
python3 main.py detail iso 1600     # terrace close-up render
python3 make_video.py               # write out/rivendell.mp4
```

Both scenes pass Sculta strict mode: every part reports `WT=ok NM=0` (watertight, no
non-manifold edges) with no `PART_INTERSECTION` findings.

## Honest limitations

Sculta's built-in PNG preview is a flat-shaded CAD studio renderer: no cast shadows, no sky,
no textures, no reflections. Motion comes from Ken Burns moves and dissolves over the two
stills, because Sculta exposes only fixed orthographic views and no camera.

So `out/rivendell.mp4` shows the *model*, not a photographed location. The composed geometry
is real; the "photographed on location" look is not achievable in this engine. For that,
render the exported GLBs in a PBR renderer (Blender/Cycles, or any gLTF viewer with an HDRI,
sky and displacement).

## Notes on how it was built

A few things learned the hard way, kept here because they cost the most time:

- `extrude2d(holes=[...])` is broken in 0.4.7 — it fails manifold checks even for a simple
  square hole in any winding. Solid arch-shaped prisms cut with booleans work instead, and a
  spandrel profile rotated `rot(90,0,0)` gives real arches without booleans at all.
- `sheet()` needs thickness well under its own curvature or it self-intersects; discontinuous
  displacement (e.g. `floor()`) tears it, so terracing uses a smoothstep shelf curve.
- `vcolor(..., sun=dir, ao=1)` bakes directional light and crevice darkening into `COLOR_0`,
  and the preview does honour it — that is the only way to get any light into the render.
- The studio iso camera sits at `(-X, -Y, +Z)`, so `+X` reads lower-right and `+Y` upper-right.
- Convex icospheres always read as pebbles; noise-displaced sheets read as rock.
