# 3D bubble alphabet

26 uppercase bubble letters for children's magnetic letters. Flat back, sealed magnets, pastel palette.

| Folder | What is in it |
|---|---|
| `proposal/` | Illustrated client proposal (PDF) |
| `deliverables/` | STL packs (mm) and `letter-specs.csv` |
| `renders/` | Product images |
| `page/` | Interactive 3D page |
| `source/` | Scripts that generate everything |

## STL packs

- **solid**: one piece, plain flat back. For masters, resin or 3D-printed samples, or magnetic sheet.
- **shell** + **backplate**: production pair. Magnets go in the plate's cups, then the plate is welded or bonded into the shell's recess.

Parts lie with the flat back at z = 0. Shell and plate share one origin, so they import already assembled.
Magnets: ferrite disc 8 x 3 mm, 0.3 mm edge chamfer, Br 0.33 T or less.

## Limits

- Checked on the 3D models only. Nothing has been printed, moulded or tested.
- Grip against sliding (2.3x weight or more) is an estimate assuming friction 0.3 on bare, thick steel.
- Files are meshes, not STEP. A toolmaker still has to add draft, weld ridges, gates and shrinkage.
- Magnetic toys for under-3s need accredited lab testing before sale.

## Rebuild

    pip install numpy scipy scikit-image trimesh manifold3d fast-simplification networkx rtree bpy
    cd source && mkdir -p /tmp/hi && HIRES=/tmp/hi python build.py && python verify.py && python package.py
    python render.py grid /tmp/hi ../renders/grid.png 72

Shapes live in `source/letters.py`; wall, magnet and plate sizes are at the top of `source/build.py`.
