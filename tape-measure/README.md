# 5 m x 25 mm tape measure

![The tape measure](tape_measure.png)

Metric, accuracy Class II, planned for 10,000 units first and 50,000 a year after. Ready for supplier quotes and first prototypes. **Not released for production.** A qualified engineer must check it first.

| Start here | What it is |
|---|---|
| `manufacturing/manufacturing_guide.pdf` | Picture guide: materials, processes, assembly flowchart, quality checks, prototypes, costs, points to confirm |
| `drawings/tape_measure_drawings.pdf` | 13 A3 sheets with tolerances. DXF per part in `drawings/dxf/` |
| `cad/tape_measure_assembly.step` | Full assembly. Single parts in `cad/step/`, prototype prints in `cad/stl/` |
| `manufacturing/bom_and_costs.xlsx` | Parts list and costs at 1,000, 10,000 and 100,000. Change the blue cells |
| `engineering/` | Spring, fatigue, blade, lock and accuracy calculations with charts |

## Prove these first

- **Spring:** only 0.33 N of spare pull with the blade fully in, and a fatigue factor of 1.07. Needs a measured torque curve and a 10,000-cycle test.
- **Accuracy limits:** taken from search excerpts of EU Annex X and OIML R 35. Check the official text for your country of sale.
- **Prices:** assumptions and online listings, no quotes yet.

## Rebuild

Needs Python with cadquery, ezdxf, matplotlib and openpyxl. Run in this order: `engineering/calculations.py`, `drawings/make_drawings.py`, `manufacturing/make_costs.py` (then open and save the workbook once so its values are stored), `manufacturing/make_guide.py`. The files in `cad/source/` are the parametric model used by the 3D Builds tool.
