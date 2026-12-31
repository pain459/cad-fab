# cad-fab

This place I will be storing my designs for 3D prints.

Parametric CAD designs built with [CadQuery](https://cadquery.readthedocs.io/)
(Python + OpenCascade), targeting the **Bambu Lab A1** (256 × 256 × 256 mm
bed, 0.4 mm nozzle, PETG/PLA/TPU). Models are exported as `.step` files and
sliced in **Bambu Studio**.

Licensed under the MIT + No Capture License (MITNC-1.1) — see `LICENSE`.

## Repository layout

```text
cad/
├── common/tolerances.py   # Shared Bambu A1 / 0.4 mm nozzle tolerance constants
├── enclosures/            # Enclosure designs (sample_box.py)
├── organizers/            # Organizer designs (placeholder)
└── fun/                   # Fun designs (placeholder)
export/                    # Generated .step files (tracked)
print/                     # Saved Bambu Studio .3mf projects
```

## Setup

### Linux server (headless)

```bash
uv venv --python 3.12      # uv provisions Python 3.12 automatically
uv sync                    # installs cadquery only (no preview extras)
```

### macOS + VS Code (with live preview)

```bash
uv venv --python 3.12
uv sync --group desktop    # adds ocp-vscode for interactive preview
```

Then run a design with `--preview` to open the live 3D view in VS Code
(requires the OcpCAD / ocp-vscode extension):

```bash
uv run python cad/enclosures/sample_box.py --preview
```

## Running the sample enclosure

```bash
uv run python cad/enclosures/sample_box.py
```

Exports `export/sample_box_base.step` and `export/sample_box_lid.step`, and
prints each part's bounding box so build-plate fit (256 × 256 × 256 mm) can
be verified.

## Bambu Studio print checklist

1. Open Bambu Studio → **File → Import → Import STEP**, select the `.step` file
   (A1 preset: 256 × 256 × 256 bed).
2. Position the part on the bed; **lay the lid flat with its top face down**
   (no supports needed for the lip side up; the plate's flat bottom prints on
   the bed).
3. Material: **PETG** (or PLA), 0.4 mm nozzle.
4. Walls: **3–4** (matches the 1.6 mm shared `WALL_THICKNESS`).
5. Infill: **15–20 % Gyroid**.
6. For saved projects, export a `.3mf` into `print/` (gcode siblings ignored).