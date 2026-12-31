#!/usr/bin/env python3
"""Phone / tablet stand — wedge cradle with cable passthrough.

Phone rests in a front groove and leans on a 60-deg backrest; a rounded slot
in the backrest passes the charging cable. Parametric device thickness.

PRINT ORIENTATION: as modeled (base flat on the bed). The 60-deg backrest is
30 deg from vertical — self-supporting, no supports.

Usage:
    python cad/desk/phone_stand.py            # headless
    python cad/desk/phone_stand.py --preview  # ocp-vscode (desktop)
"""

import math
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cadquery as cq

# --- Base (mm) -------------------------------------------------------------------
BASE_X = 85.0
BASE_Y = 75.0
BASE_T = 6.0
FILLET_R = 6.0

# --- Cradle groove (mm) -----------------------------------------------------------
GROOVE_W = 9.5       # device thickness + clearance
GROOVE_L = 60.0
GROOVE_DEPTH = 4.0
GROOVE_Y = -20.0     # front of the base

# --- Backrest ----------------------------------------------------------------------
BACKREST_ANGLE_DEG = 60.0   # from horizontal
BACKREST_W = 70.0
BACKREST_T = 6.0
BACKREST_H = 110.0
HINGE_Y = 15.0               # backrest hinge line (rear of the base)

# --- Cable slot in the backrest (mm) -----------------------------------------------
CABLE_SLOT_L = 18.0
CABLE_SLOT_W = 10.0

EXPORT_DIR = REPO_ROOT / "export"


def make_stand() -> cq.Workplane:
    base = (
        cq.Workplane("XY")
        .box(BASE_X, BASE_Y, BASE_T, centered=(True, True, False))
        .edges("|Z")
        .fillet(FILLET_R)
    )
    groove = (
        cq.Workplane("XY", origin=(0, GROOVE_Y, BASE_T - GROOVE_DEPTH))
        .box(GROOVE_W, GROOVE_L, GROOVE_DEPTH + 1.0, centered=(True, True, False))
    )
    base = base.cut(groove)

    # Backrest panel, modeled vertical then rotated back by (90 - angle).
    panel = (
        cq.Workplane("XY", origin=(0, HINGE_Y + BACKREST_T / 2.0, 0))
        .box(BACKREST_W, BACKREST_T, BACKREST_H + 4.0, centered=(True, True, False))
        .translate((0, 0, -4.0))
    )
    slot = (
        cq.Workplane("XZ", origin=(0, HINGE_Y + BACKREST_T + 2.0, 25.0))
        .slot2D(CABLE_SLOT_L, CABLE_SLOT_W)
        .extrude(10.0)
    )
    axis = ((0, HINGE_Y + BACKREST_T / 2.0, 0), (1, HINGE_Y + BACKREST_T / 2.0, 0))
    angle = -(90.0 - BACKREST_ANGLE_DEG)
    panel = panel.rotate(*axis, angle)
    slot = slot.rotate(*axis, angle)
    stand = base.union(panel).cut(slot)
    return stand


def report_bb(name: str, part: cq.Workplane) -> None:
    bb = part.val().BoundingBox()
    fits = bb.xlen <= 256.0 and bb.ylen <= 256.0 and bb.zlen <= 256.0
    print(
        f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm "
        f"(fits 256x256x256 bed: {'yes' if fits else 'NO'})"
    )


def main() -> None:
    stand = make_stand()
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    path = EXPORT_DIR / "phone_stand.step"
    cq.exporters.export(stand, str(path))
    print(f"Exported: {path}")
    report_bb("phone_stand", stand)

    if "--preview" in sys.argv:
        try:
            from ocp_vscode import show  # noqa: PLC0415
        except ImportError:
            print("ocp_vscode not installed — run `uv sync --group desktop`.")
        else:
            show(stand, names={"stand": "phone_stand"})


if __name__ == "__main__":
    main()