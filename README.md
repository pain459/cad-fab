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

## Firefly Jar Lantern (esp32_fun_experiments / fireflyjar_wroom)

`cad/fun/firefly_jar_lantern.py` — a Ø72 mm cylindrical "lantern" that sits
**inside the glass jar** (jar inner Ø ~90–100 mm, lined with butter paper).
The ESP32-WROOM-32 30-pin DevKit and the 10-channel RC firefly circuit live
inside; **ten 5 mm LEDs seat in pockets in the wall** at 36° spacing and glow
outward through the butter paper — fireflies.

```bash
uv run python cad/fun/firefly_jar_lantern.py
```

Exports `export/firefly_jar_lantern_base.step` and
`export/firefly_jar_lantern_lid.step`.

Design facts:

- Board standoffs at the verified **46.8 × 23.4 mm** DevKit V1 hole pattern
  (Ø2.9 holes = M2.5 clearance) → **M2.5 × 8 screws**, Ø2.1 pilots in Ø6 × 4
  standoffs. Board 51.5 × 28.4 mm — verify your board revision with calipers.
- **USB passthrough slot** (14 mm wide at 18°): power and flashing **without
  opening the box** — the cable exits to the jar rim.
- Lid retention: **4× M3 × 10 SHCS into heat-set inserts** (Ø4.0 × 6 mm holes)
  in free-standing inboard bosses at 45/135/225/315° — clear of the board and
  the lid lip.
- LED pockets are Ø5.2 (slip fit); tighten to Ø4.9 (`LED_HOLE_DIA`) for a
  press fit. Wiring per channel: GPIO → 220–470 Ω → (LED ∥ 100–220 µF cap) →
  GND, per the fireflyjar_wroom README.
- The jar's butter-paper liner is the diffuser — keep the paper between the
  wall and the jar glass; the LED pockets face outward.

## Cigarette storage box (20 king-size, flip-top)

`cad/organizers/cigarette_box.py` — a pack-style box for **20 standard Indian
king-size cigarettes** (84 mm long, ~7.9 mm diameter) with a **real-pack
flip-top lid**: a flap hinged at one short end (61.2 mm side) and tucking
shut at the opposite short end — cap-style, no hardware.

```bash
uv run python cad/organizers/cigarette_box.py
```

Exports `export/cigarette_box_base.step` and `export/cigarette_box_flap.step`
(**print-ready orientations**: base open-side-up; flap plate flat with the
tongue/tab pointing up — flip the flap in use so tongue/tab hang down).

- Cavity **86 × 58 × 24 mm**; stack **7 + 6 + 7 staggered** rows (row pitch =
  Ø × √3/2) — the packing real king-size packs use.
- **Hinge**: tongue-and-slot tab joint on ONE SHORT END (61.2 mm side) — a
  0.6 × 40 × 7.8 mm tongue on the flap's -X end edge plugs into a slot in the
  -X end rim; the tongue root flexes (flex stress runs within layer planes →
  good living-hinge durability). 0.5 mm side clearance, 0.2 mm bottom
  clearance. Cap-style flip from the short side.
- **Tuck catch**: an 8 × 1 × 2 mm tab on the flap's +X end edge snaps into a
  catch pocket in the +X end rim (0.2 mm clearance) — lift the tab to open.
- Verify your brand's diameter with calipers (`CIG_DIA`) — brands vary.
- **Material**: PLA gives the best hinge fatigue life; PETG works but expect
  fewer open/close cycles. Print both parts as oriented above, no supports.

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