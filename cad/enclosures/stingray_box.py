#!/usr/bin/env python3
"""Project Stingray enclosure — parametric base + lid for the Bambu Lab A1.

Houses (per project_stingray docs/hardware):
  * Raspberry Pi 4 Model B Rev 1.1 on four M2.5 self-tap standoffs at the
    drawing-verified 58 x 49 mm hole pattern (board holes Ø2.7, centres
    3.5 mm from the board edges at (3.5, 3.5)/(61.5, 3.5)/(3.5, 52.5)/(61.5, 52.5)).
  * SPS30 PM sensor module (50 x 50 assumed footprint) in the +X vented zone.
  * SCD4x and SHT45+SGP41 2-in-1 breakouts in the -Y strip (footprints are
    PARAMETRIC — measure your boards and adjust).
  * USB SSD: velcro/tape anywhere in the open floor area (no fixed bosses).
  * ILI9341 display lives OUTSIDE the box; its wires exit through the
    Ø8 pass-through hole in the +Y wall.

The Pi port edge faces the -Y wall with a 10 mm cable gap; the USB-C power
cutout sits at the drawing-verified position (11.2 mm from the board's left
edge, measured along the port edge). Lid retention: 4x M3 screws into
heat-set inserts in corner bosses (lip aligns, screws retain).

Ventilation is the point: this is an air-quality box. Louvred-style slot
banks in the lid, floor (under the SPS30), and side walls give the SPS30
fan and the gas sensors diffusion paths to ambient air.

Usage:
    python cad/enclosures/stingray_box.py            # headless
    python cad/enclosures/stingray_box.py --preview  # ocp-vscode (desktop)
"""

import sys
from pathlib import Path

# Make `cad.common` importable when run as a plain script from anywhere.
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cadquery as cq

from cad.common.tolerances import (
    LID_CLEARANCE,
    M2_5_SELF_TAP_DIA,
    M3_HEAT_SET_DIA,
    PORT_CLEARANCE,
    WALL_THICKNESS,
)

# --- Shell dimensions (mm) ---------------------------------------------------
# Inner 140 x 100 x 40: SPS30 (50) + Pi 4B (85) side-by-side needs >= 137;
# 135 (the first-pass estimate) is 2 mm short. One-constant change if revisited.
INNER_X = 140.0
INNER_Y = 100.0
INNER_Z = 40.0

CORNER_FILLET = 3.0
LID_PLATE_T = 4.0
LIP_DEPTH = 3.0
LIP_THICKNESS = 2.0

OUTER_X = INNER_X + 2.0 * WALL_THICKNESS  # 143.2
OUTER_Y = INNER_Y + 2.0 * WALL_THICKNESS  # 103.2
BASE_H = INNER_Z + WALL_THICKNESS  # 41.6

# --- Lid screw bosses (M3 heat-set) ------------------------------------------
# Boss centres inset from the inner walls; inset chosen so the lid lip ring
# (0.25..2.25 mm from the wall) clears the bosses with margin.
BOSS_INSET = 6.5
BOSS_OD = 7.0
INSERT_HOLE_DEPTH = 6.0  # insert is 5 mm long; hole slightly deeper
LID_SCREW_CLEAR_DIA = 3.4  # M3 clearance in the lid
LID_CBORE_DIA = 6.5  # counterbore for M3 socket-head cap screws
LID_CBORE_DEPTH = 2.0

BOSS_CENTRES = [
    (sx * (INNER_X / 2.0 - BOSS_INSET), sy * (INNER_Y / 2.0 - BOSS_INSET))
    for sx in (-1, 1)
    for sy in (-1, 1)
]

# --- Raspberry Pi 4B placement ------------------------------------------------
# Board 85 x 56. Port edge (USB-C/Ethernet/HDMI/USB-A) faces the -Y wall.
# Board origin = port-edge LEFT corner in board coordinates; drawing-verified:
# mounting holes at (3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5);
# USB-C power centre 11.2 mm from the left edge of the port edge.
PI_BOARD_X = 85.0
PI_BOARD_Y = 56.0
PI_HOLE_DX = 58.0  # hole pattern
PI_HOLE_DY = 49.0
PI_HOLE_INSET = 3.5  # hole centre inset from board edges (drawing-verified)
PI_USB_C_FROM_LEFT = 11.2  # USB-C centre from the port-edge left corner

# Board placement inside the box (absolute mm, box centre = origin):
# port edge 10 mm off the -Y inner wall for cable bend radius.
PI_X0 = -(INNER_X / 2.0) + 2.0  # -68: 2 mm margin from the -X wall
PI_Y0 = -(INNER_Y / 2.0) + 10.5  # -39.5: port edge y; 10.5 mm cable gap

PI_HOLE_POSITIONS = [
    (PI_X0 + PI_HOLE_INSET, PI_Y0 + PI_HOLE_INSET),
    (PI_X0 + PI_HOLE_INSET + PI_HOLE_DX, PI_Y0 + PI_HOLE_INSET),
    (PI_X0 + PI_HOLE_INSET, PI_Y0 + PI_HOLE_INSET + PI_HOLE_DY),
    (PI_X0 + PI_HOLE_INSET + PI_HOLE_DX, PI_Y0 + PI_HOLE_INSET + PI_HOLE_DY),
]
# Sanity: holes must clear the corner screw bosses (r=3.5 each).
for hx, hy in PI_HOLE_POSITIONS:
    for bx, by in BOSS_CENTRES:
        assert ((hx - bx) ** 2 + (hy - by) ** 2) ** 0.5 > BOSS_OD / 2.0 + 3.0, \
            "Pi standoff collides with a lid screw boss"

# Standoffs: OD 6, height 5, M2.5 self-tap pilot (blind, full standoff depth).
STANDOFF_OD = 6.0
STANDOFF_H = 5.0

# USB-C cutout (in the -Y wall, centred under the port). Generous slot so the
# moulded plug + cable strain relief fits; position from the drawing.
USB_C_SLOT_W = 14.0
USB_C_SLOT_H = 6.0
USB_C_CENTRE_X = PI_X0 + PI_USB_C_FROM_LEFT  # -56.8
USB_C_CENTRE_Z = WALL_THICKNESS + 4.0  # plug axis ~4 mm above the floor top

# --- Sensor module zones (footprints PARAMETRIC — measure your boards) --------
# SPS30 module: 50 x 50 assumed; +X zone, clear of bosses and the Pi.
SPS30_FOOTPRINT = (50.0, 50.0)
SPS30_CENTRE = (44.0, 13.0)  # x in [19, 69], y in [-12, 38] — verified clear

# SCD4x breakout: assumed 40 x 25 (rotate to fit the -Y strip).
SCD4X_FOOTPRINT = (40.0, 25.0)
SCD4X_CENTRE = (38.0, -33.5)  # x in [18, 58], y in [-46, -21] — 2 mm clear of the corner boss

# SHT45+SGP41 2-in-1 breakout: assumed 25 x 20. Placed on the free floor
# area above the Pi (Pi board tops out at y=+16.5), near the +Y wall vents.
SHT_SGP_FOOTPRINT = (25.0, 20.0)
SHT_SGP_CENTRE = (-15.0, 30.0)  # x in [-27.5, -2.5], y in [20, 40]

# Display wire pass-through (+Y wall, above the Pi GPIO edge).
CABLE_PASS_DIA = 8.0
CABLE_PASS_X = -25.0
CABLE_PASS_Z = 32.0

# --- Vent slots (rounded-end, 2.5 mm wide — printable at 0.4 mm nozzle) -------
VENT_W = 2.5
VENT_L = 20.0

EXPORT_DIR = REPO_ROOT / "export"


def _slot(length: float, width: float, depth: float,
          plane: str, origin: tuple) -> cq.Workplane:
    """Rounded-end slot solid used for vent and port cutters."""
    return (
        cq.Workplane(plane, origin=origin)
        .slot2D(length, width)
        .extrude(depth)
    )


def make_base() -> cq.Workplane:
    """Hollow base: Pi standoffs, screw bosses, USB-C cutout, vents, pass-through."""
    base = (
        cq.Workplane("XY")
        .box(OUTER_X, OUTER_Y, BASE_H, centered=(True, True, False))
        .edges("|Z")
        .fillet(CORNER_FILLET)
    )

    # Cavity (filleted with the same radius → uniform wall thickness).
    cavity = (
        cq.Workplane("XY", origin=(0, 0, WALL_THICKNESS))
        .box(INNER_X, INNER_Y, INNER_Z + 10.0, centered=(True, True, False))
        .edges("|Z")
        .fillet(CORNER_FILLET)
    )
    base = base.cut(cavity)

    # Pi standoffs with M2.5 self-tap pilots (blind).
    for hx, hy in PI_HOLE_POSITIONS:
        standoff = (
            cq.Workplane("XY", origin=(hx, hy, WALL_THICKNESS))
            .circle(STANDOFF_OD / 2.0)
            .extrude(STANDOFF_H)
        )
        base = base.union(standoff)
        pilot = (
            cq.Workplane("XY", origin=(hx, hy, WALL_THICKNESS + STANDOFF_H))
            .circle(M2_5_SELF_TAP_DIA / 2.0)
            .extrude(-STANDOFF_H)
        )
        base = base.cut(pilot)

    # Lid screw bosses: full-height columns rising to the rim, M3 heat-set
    # insert holes from the top.
    for bx, by in BOSS_CENTRES:
        boss = (
            cq.Workplane("XY", origin=(bx, by, WALL_THICKNESS))
            .circle(BOSS_OD / 2.0)
            .extrude(INNER_Z)
        )
        base = base.union(boss)
        insert_hole = (
            cq.Workplane("XY", origin=(bx, by, WALL_THICKNESS + INNER_Z))
            .circle(M3_HEAT_SET_DIA / 2.0)
            .extrude(-INSERT_HOLE_DEPTH)
        )
        base = base.cut(insert_hole)

    # USB-C cutout through the -Y wall under the Pi port edge.
    # (XZ plane normal is -Y; extrude negatively to cut toward +Y through
    # the wall at y in [-51.6, -50].)
    usb_cut = (
        cq.Workplane("XZ", origin=(USB_C_CENTRE_X, -(INNER_Y / 2.0) - 5.0, USB_C_CENTRE_Z))
        .slot2D(USB_C_SLOT_W, USB_C_SLOT_H)
        .extrude(-(WALL_THICKNESS + 10.0))
    )
    base = base.cut(usb_cut)

    # Display wire pass-through in the +Y wall.
    pass_through = (
        cq.Workplane("XZ", origin=(CABLE_PASS_X, INNER_Y / 2.0 + 5.0, CABLE_PASS_Z))
        .circle(CABLE_PASS_DIA / 2.0)
        .extrude(WALL_THICKNESS + 10.0)
    )
    base = base.cut(pass_through)

    # Vent slots: -Y wall below/behind the Pi (intake side), +X wall upper
    # bank (SPS30 airflow side), +Y wall upper bank.
    vent_z_lower = WALL_THICKNESS + 6.0
    vent_z_upper = WALL_THICKNESS + INNER_Z - 6.0
    for vx in (-40.0, -15.0):  # -Y wall, behind the Pi zone
        cutter = (
            cq.Workplane("XZ", origin=(vx, -(INNER_Y / 2.0) - 5.0, vent_z_lower))
            .slot2D(VENT_L, VENT_W)
            .extrude(-(WALL_THICKNESS + 10.0))
        )
        base = base.cut(cutter)
    for vy in (-10.0, 15.0, 40.0):  # +X wall, SPS30 zone (airflow exhaust side)
        cutter = (
            cq.Workplane("YZ", origin=(INNER_X / 2.0 - 5.0, vy, vent_z_upper))
            .slot2D(VENT_L, VENT_W)
            .extrude(WALL_THICKNESS + 10.0)
        )
        base = base.cut(cutter)
    for vy in (-20.0, 10.0):  # +Y wall upper bank
        cutter = (
            cq.Workplane("XZ", origin=(vy, INNER_Y / 2.0 + 5.0, vent_z_upper))
            .slot2D(VENT_L, VENT_W)
            .extrude(WALL_THICKNESS + 10.0)
        )
        base = base.cut(cutter)

    # Floor vents under the SPS30 zone (its fan pulls air through the floor).
    for fx in (34.0, 44.0, 54.0):
        floor_cutter = (
            cq.Workplane("XY", origin=(fx, SPS30_CENTRE[1], -1.0))
            .slot2D(VENT_L, VENT_W, 90)
            .extrude(WALL_THICKNESS + 2.0)
        )
        base = base.cut(floor_cutter)

    return base


def make_lid() -> cq.Workplane:
    """Lid: plate with screw clearance + counterbores, alignment lip, vent slots."""
    lid = (
        cq.Workplane("XY")
        .box(OUTER_X, OUTER_Y, LID_PLATE_T, centered=(True, True, False))
        .edges("|Z")
        .fillet(CORNER_FILLET)
    )

    # Alignment lip (inset per side by LID_CLEARANCE), NOTched at the corners
    # is unnecessary: bosses sit inboard of the lip ring (BOSS_INSET > lip span).
    lip_w = INNER_X - 2.0 * LID_CLEARANCE
    lip_l = INNER_Y - 2.0 * LID_CLEARANCE
    lip_fillet = CORNER_FILLET - LID_CLEARANCE
    ring = (
        cq.Workplane("XY", origin=(0, 0, -LIP_DEPTH))
        .box(lip_w, lip_l, LIP_DEPTH, centered=(True, True, False))
        .edges("|Z")
        .fillet(lip_fillet)
    )
    ring_hollow = (
        cq.Workplane("XY", origin=(0, 0, -LIP_DEPTH - 1.0))
        .box(
            lip_w - 2.0 * LIP_THICKNESS,
            lip_l - 2.0 * LIP_THICKNESS,
            LIP_DEPTH + 2.0,
            centered=(True, True, False),
        )
        .edges("|Z")
        .fillet(max(lip_fillet - LIP_THICKNESS, 0.5))
    )
    lid = lid.union(ring.cut(ring_hollow))

    # Screw clearance holes + counterbores at the boss positions.
    for bx, by in BOSS_CENTRES:
        clearance = (
            cq.Workplane("XY", origin=(bx, by, -LIP_DEPTH - 1.0))
            .circle(LID_SCREW_CLEAR_DIA / 2.0)
            .extrude(LIP_DEPTH + LID_PLATE_T + 2.0)
        )
        lid = lid.cut(clearance)
        cbore = (
            cq.Workplane("XY", origin=(bx, by, LID_PLATE_T - LID_CBORE_DEPTH))
            .circle(LID_CBORE_DIA / 2.0)
            .extrude(LID_CBORE_DEPTH + 1.0)
        )
        lid = lid.cut(cbore)

    # Vent slots over the Pi zone and the SPS30 zone.
    for vx in (-45.0, -20.0):  # over the Pi
        lid = lid.cut(_slot(VENT_L, VENT_W, LID_PLATE_T + 2.0, "XY",
                           (vx, -10.0, -1.0)))
    for vx in (34.0, 44.0, 54.0):  # over the SPS30
        lid = lid.cut(_slot(VENT_L, VENT_W, LID_PLATE_T + 2.0, "XY",
                           (vx, SPS30_CENTRE[1], -1.0)))

    return lid


def report_bb(name: str, part: cq.Workplane) -> None:
    bb = part.val().BoundingBox()
    fits = bb.xlen <= 256.0 and bb.ylen <= 256.0 and bb.zlen <= 256.0
    print(
        f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm "
        f"(fits 256x256x256 bed: {'yes' if fits else 'NO'})"
    )


def main() -> None:
    base = make_base()
    lid = make_lid()

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    base_path = EXPORT_DIR / "stingray_box_base.step"
    lid_path = EXPORT_DIR / "stingray_box_lid.step"
    cq.exporters.export(base, str(base_path))
    cq.exporters.export(lid, str(lid_path))

    print("Exported:")
    print(f"  {base_path}")
    print(f"  {lid_path}")
    print("Bounding boxes:")
    report_bb("stingray_box_base", base)
    report_bb("stingray_box_lid", lid)

    if "--preview" in sys.argv:
        try:
            from ocp_vscode import show  # noqa: PLC0415
        except ImportError:
            print(
                "ocp_vscode not installed — run `uv sync --group desktop` "
                "(macOS + VS Code only) for live preview."
            )
        else:
            show(base, lid, names={"base": "stingray_box_base", "lid": "stingray_box_lid"})


if __name__ == "__main__":
    main()