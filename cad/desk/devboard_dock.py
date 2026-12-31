#!/usr/bin/env python3
"""ESP32 DevKit dock — display/programming dock for the 30-pin DevKit V1.

Plate with four M2.5 self-tap standoffs at the VERIFIED 46.8 x 23.4 mm hole
pattern (same pattern as the firefly lantern). The board sits 5 mm proud; a
rounded USB passthrough notch at the -X edge lets the cable reach the board
port without lifting it (flash/power without removing standoffs).

Usage:
    python cad/desk/devboard_dock.py            # headless
    python cad/desk/devboard_dock.py --preview  # ocp-vscode (desktop)
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cadquery as cq

from cad.common.tolerances import M2_5_SELF_TAP_DIA

# --- Board: ESP32 DevKit V1 30-pin (verified specs) -------------------------
BOARD_HOLE_DX = 46.8
BOARD_HOLE_DY = 23.4
STANDOFF_OD = 7.0
STANDOFF_H = 5.0
PILOT_DEPTH = 4.0

# --- Plate (mm) ----------------------------------------------------------------
PLATE_X = 72.0
PLATE_Y = 46.0
PLATE_T = 4.0
FILLET_R = 4.0

# --- USB passthrough notch (-X edge, rounded inner end) ------------------------
NOTCH_W = 14.0          # slot width (Y)
NOTCH_DEPTH = 18.0      # slot total length along X from the edge

EXPORT_DIR = REPO_ROOT / "export"

STANDOFF_POSITIONS = [
    (sx * BOARD_HOLE_DX / 2.0, sy * BOARD_HOLE_DY / 2.0)
    for sx in (-1, 1) for sy in (-1, 1)
]


def make_dock() -> cq.Workplane:
    plate = (
        cq.Workplane("XY")
        .box(PLATE_X, PLATE_Y, PLATE_T, centered=(True, True, False))
        .edges("|Z")
        .fillet(FILLET_R)
    )
    # Rounded USB passthrough notch through the -X edge.
    notch = (
        cq.Workplane("XY", origin=(-PLATE_X / 2.0 + 4.0, 0, -1.0))
        .slot2D(NOTCH_DEPTH, NOTCH_W)
        .extrude(PLATE_T + 2.0)
    )
    plate = plate.cut(notch)

    for x, y in STANDOFF_POSITIONS:
        standoff = (
            cq.Workplane("XY", origin=(x, y, PLATE_T))
            .circle(STANDOFF_OD / 2.0)
            .extrude(STANDOFF_H)
        )
        plate = plate.union(standoff)
        pilot = (
            cq.Workplane("XY", origin=(x, y, PLATE_T + STANDOFF_H - PILOT_DEPTH))
            .circle(M2_5_SELF_TAP_DIA / 2.0)
            .extrude(PILOT_DEPTH + 1.0)
        )
        plate = plate.cut(pilot)
    return plate


def report_bb(name: str, part: cq.Workplane) -> None:
    bb = part.val().BoundingBox()
    fits = bb.xlen <= 256.0 and bb.ylen <= 256.0 and bb.zlen <= 256.0
    print(
        f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm "
        f"(fits 256x256x256 bed: {'yes' if fits else 'NO'})"
    )


def main() -> None:
    dock = make_dock()
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    path = EXPORT_DIR / "devboard_dock.step"
    cq.exporters.export(dock, str(path))
    print(f"Exported: {path}")
    report_bb("devboard_dock", dock)

    if "--preview" in sys.argv:
        try:
            from ocp_vscode import show  # noqa: PLC0415
        except ImportError:
            print("ocp_vscode not installed — run `uv sync --group desktop`.")
        else:
            show(dock, names={"dock": "devboard_dock"})


if __name__ == "__main__":
    main()