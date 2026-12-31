#!/usr/bin/env python3
"""Firefly Jar Lantern — cylindrical enclosure for the fireflyjar_wroom project.

Houses the ESP32-WROOM-32 30-pin DevKit plus the 10-channel RC firefly
circuit (GPIO -> 220-470R -> LED || 100-220uF cap -> GND). Ten 5 mm LEDs
seat in pockets in the wall at 36 deg spacing and glow outward through the
butter-paper liner of the glass jar (jar inner dia ~90-100 mm; enclosure
outer dia 72 mm leaves liner + wiring room).

- Board standoffs at the verified 46.8 x 23.4 mm hole pattern (holes Ø2.9
  = M2.5 clearance); M2.5 self-tap pilots in Ø6 x 4 standoffs.
- Lid: 4x M3 heat-set inserts in FREE-STANDING inboard bosses (r=28, angles
  45/135/225/315 — in the board's free angular sectors, clear of the lid lip).
- USB passthrough slot (18 deg) so flashing/ power needs NO opening.
- LED pockets: Ø5.2 through-holes at 0+36k deg, z=14.6 (mid-wall) — adjust to taste.

Usage:
    python cad/fun/firefly_jar_lantern.py            # headless
    python cad/fun/firefly_jar_lantern.py --preview  # ocp-vscode (desktop)
"""

import math
import sys
from pathlib import Path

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

# --- Shell ---------------------------------------------------------------
JAR_INNER_DIA = 92.0          # measured medium jar inner diameter (ASSUMED)
ENCLOSURE_OD = 72.0           # leaves ~8.5 mm radial room for liner + wires
INNER_R = ENCLOSURE_OD / 2.0 - WALL_THICKNESS  # 34.4
OUTER_R = ENCLOSURE_OD / 2.0                     # 36.0
INNER_Z = 26.0
BASE_H = INNER_Z + WALL_THICKNESS                # 27.6
LID_PLATE_T = 3.0
LIP_DEPTH = 2.5
LIP_THICKNESS = 2.0

# --- Board: ESP32 DevKit V1 30-pin (verified specs) ----------------------
BOARD_X = 51.5
BOARD_Y = 28.4
BOARD_HOLE_DX = 46.8   # hole pattern spacing
BOARD_HOLE_DY = 23.4
STANDOFF_OD = 6.0
STANDOFF_H = 4.0
STANDOFF_POSITIONS = [
    (sx * BOARD_HOLE_DX / 2.0, sy * BOARD_HOLE_DY / 2.0)
    for sx in (-1, 1)
    for sy in (-1, 1)
]

# --- Lid screw bosses (M3 heat-set, free-standing inboard) ---------------
# r=28 → boss outer edge 31.5, clears the lip inner radius (32.15) by 0.65.
# Angles 45/135/225/315 sit in the board's free angular sectors (the board
# rectangle blocks ~±22.4 deg around 0 and 180 deg at r=28); 22.6 deg margin.
BOSS_R = 28.0
BOSS_ANGLES = (45.0, 135.0, 225.0, 315.0)
BOSS_OD = 7.0
INSERT_HOLE_DEPTH = 6.0
LID_SCREW_CLEAR_DIA = 3.4
LID_CBORE_DIA = 6.5
LID_CBORE_DEPTH = 1.5

BOSS_CENTRES = [
    (BOSS_R * math.cos(math.radians(a)), BOSS_R * math.sin(math.radians(a)))
    for a in BOSS_ANGLES
]

# --- USB passthrough slot (18 deg, between LEDs at 0 and 36) -------------
USB_SLOT_ANGLE = 18.0
USB_SLOT_W = 14.0   # tangential opening width
USB_SLOT_H = 8.0    # radial extent of the cutter
# Slot is a vertical prism; its bottom Z. Micro-USB plug axis sits ~7 mm
# above the floor top; the prism spans USB_SLOT_Z .. +7.6 mm.
USB_SLOT_Z = WALL_THICKNESS + STANDOFF_H - 1.0  # 4.6

# --- LED firefly pockets --------------------------------------------------
LED_COUNT = 10
LED_HOLE_DIA = 5.2    # 5 mm LED slip fit; tighten to 4.9 for press fit
LED_Z = WALL_THICKNESS + INNER_Z / 2.0  # 14.6 — mid-wall, adjust to taste
LED_ANGLES = [k * 360.0 / LED_COUNT for k in range(LED_COUNT)]  # 0..324

EXPORT_DIR = REPO_ROOT / "export"


def make_base() -> cq.Workplane:
    """Cylindrical base: standoffs, screw bosses, USB slot, LED pockets."""
    base = cq.Workplane("XY").circle(OUTER_R).extrude(BASE_H)

    # Cavity (leaves the floor).
    cavity = (
        cq.Workplane("XY", origin=(0, 0, WALL_THICKNESS))
        .circle(INNER_R)
        .extrude(INNER_Z + 5.0)
    )
    base = base.cut(cavity)

    # Board standoffs with M2.5 self-tap pilots (blind).
    for sx, sy in STANDOFF_POSITIONS:
        post = (
            cq.Workplane("XY", origin=(sx, sy, WALL_THICKNESS))
            .circle(STANDOFF_OD / 2.0)
            .extrude(STANDOFF_H)
        )
        base = base.union(post)
        pilot = (
            cq.Workplane("XY", origin=(sx, sy, WALL_THICKNESS + STANDOFF_H))
            .circle(M2_5_SELF_TAP_DIA / 2.0)
            .extrude(-STANDOFF_H)
        )
        base = base.cut(pilot)

    # Free-standing lid screw bosses with M3 heat-set insert holes.
    for bx, by in BOSS_CENTRES:
        boss = (
            cq.Workplane("XY", origin=(bx, by, WALL_THICKNESS))
            .circle(BOSS_OD / 2.0)
            .extrude(INNER_Z)
        )
        base = base.union(boss)
        hole = (
            cq.Workplane("XY", origin=(bx, by, WALL_THICKNESS + INNER_Z))
            .circle(M3_HEAT_SET_DIA / 2.0)
            .extrude(-INSERT_HOLE_DEPTH)
        )
        base = base.cut(hole)

    # USB passthrough slot through the wall at USB_SLOT_ANGLE. The slot2D
    # long axis is rotated tangential (angle + 90) so the opening is wide
    # along the wall and narrow radially.
    usb = (
        cq.Workplane("XY")
        .slot2D(USB_SLOT_W, USB_SLOT_H)
        .extrude(WALL_THICKNESS + 6.0)
        .rotate((0, 0, 0), (0, 0, 1), USB_SLOT_ANGLE + 90.0)
        .translate((
            (INNER_R - 2.0) * math.cos(math.radians(USB_SLOT_ANGLE)),
            (INNER_R - 2.0) * math.sin(math.radians(USB_SLOT_ANGLE)),
            USB_SLOT_Z,
        ))
    )
    base = base.cut(usb)

    # LED firefly pockets: radial ØLED_HOLE_DIA through-holes.
    for a in LED_ANGLES:
        led = (
            cq.Workplane("XY")
            .circle(LED_HOLE_DIA / 2.0)
            .extrude(WALL_THICKNESS + 6.0)
            .rotate((0, 0, 0), (0, 1, 0), 90)  # axis along X
            .rotate((0, 0, 0), (0, 0, 1), a)
            .translate((
                (INNER_R - 2.0) * math.cos(math.radians(a)),
                (INNER_R - 2.0) * math.sin(math.radians(a)),
                LED_Z,
            ))
        )
        base = base.cut(led)

    return base


def make_lid() -> cq.Workplane:
    """Lid disc: alignment lip + screw clearance holes + counterbores."""
    lid = cq.Workplane("XY").circle(OUTER_R).extrude(LID_PLATE_T)

    lip_r_out = INNER_R - LID_CLEARANCE
    lip = (
        cq.Workplane("XY", origin=(0, 0, -LIP_DEPTH))
        .circle(lip_r_out)
        .circle(lip_r_out - LIP_THICKNESS)
        .extrude(LIP_DEPTH)
    )
    lid = lid.union(lip)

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
    base_path = EXPORT_DIR / "firefly_jar_lantern_base.step"
    lid_path = EXPORT_DIR / "firefly_jar_lantern_lid.step"
    cq.exporters.export(base, str(base_path))
    cq.exporters.export(lid, str(lid_path))

    print("Exported:")
    print(f"  {base_path}")
    print(f"  {lid_path}")
    print("Bounding boxes:")
    report_bb("firefly_jar_lantern_base", base)
    report_bb("firefly_jar_lantern_lid", lid)

    if "--preview" in sys.argv:
        try:
            from ocp_vscode import show  # noqa: PLC0415
        except ImportError:
            print(
                "ocp_vscode not installed — run `uv sync --group desktop` "
                "(macOS + VS Code only) for live preview."
            )
        else:
            show(base, lid, names={"base": "firefly_jar_lantern_base", "lid": "firefly_jar_lantern_lid"})


if __name__ == "__main__":
    main()