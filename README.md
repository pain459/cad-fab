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

## Project Stingray enclosure

`cad/enclosures/stingray_box.py` — enclosure for the project_stingray home
automation stack (Pi 4B + DFR0918 terminal HAT + SPS30 / SCD4x / SHT45+SGP41
sensors; ILI9341 display lives outside the box).

```bash
uv run python cad/enclosures/stingray_box.py
```

Exports `export/stingray_box_base.step` and `export/stingray_box_lid.step`.

Design facts (from the Pi 4B mechanical drawing and project_stingray docs):

- **Inner 140 × 100 × 40 mm** — SPS30 (50 × 50) + Pi 4B (85 mm) side-by-side
  needs ≥ 137 mm; the first-pass 135 mm estimate was 2 mm short.
- Pi standoffs at the drawing-verified **58 × 49 mm hole pattern** (holes
  Ø2.7, centres 3.5 mm from board edges); **M2.5 self-tap** pilots (Ø2.1) in
  Ø6 × 5 mm standoffs — use M2.5 × 8 screws.
- USB-C power cutout at the drawing-verified position (**11.2 mm from the
  port-edge left corner**), 14 × 6 mm slot, 10 mm cable gap behind the port.
- Lid retention: **4× M3 screws into heat-set inserts** (Ø4.0 × 6 mm holes in
  full-height corner bosses) — use M3 × 10 socket-head screws; the lid lip
  aligns, the screws retain.
- Vented for air-quality sampling: slot banks in the lid, floor (under the
  SPS30, whose fan pulls air through), and side walls. Ø8 pass-through in the
  +Y wall for the external display's wires. microSD is reachable by removing
  the lid (no bottom hatch).
- **Sensor footprints are parametric assumptions** (SPS30 50 × 50, SCD4x
  breakout 40 × 25, SHT45+SGP41 2-in-1 25 × 20) — measure your boards and
  adjust the `*_FOOTPRINT` / `*_CENTRE` constants before the first print.
- Print in **PETG** (Pi peaks ~56.5 °C; PLA's ~60 °C Tg is too close).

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