#!/usr/bin/env python3
"""Cigarette storage box — 20 standard Indian king-size cigarettes.

Pack-style box mirroring a real king-size pack's staggered 7+6+7 hexagonal
arrangement (that is how 20 cigarettes fit a ~55 x 22 mm cross-section):

  * Cigarette: king size 84 mm long, ~7.9 mm diameter (24.7 mm circumference
    / pi — Godfrey Phillips spec sheet). Verify your brand with calipers.
  * Stack 7 + 6 + 7 staggered rows: width 7 x 7.9 = 55.3 mm, staggered height
    2 x (7.9 x sqrt(3)/2) + 7.9 = 21.7 mm.
  * Cavity: 86 x 58 x 24 mm (cigarette + ~2 mm clearance per axis).

Lid: friction slip-fit lip (LID_CLEARANCE) + a thumb notch scalloped into the
front rim so the lid lifts without hardware — a cigarette case gets opened
constantly, so no screws.

Usage:
    python cad/organizers/cigarette_box.py            # headless
    python cad/organizers/cigarette_box.py --preview  # ocp-vscode (desktop)
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cadquery as cq

from cad.common.tolerances import LID_CLEARANCE, WALL_THICKNESS

# --- Cigarette spec (mm) ----------------------------------------------------
CIG_LEN = 84.0   # king size (Indian standard, verified 2026-12-31)
CIG_DIA = 7.9    # ~24.7 mm circumference / pi; verify your brand

# Stack: 7 + 6 + 7 staggered rows (hexagonal packing, as in real packs).
STACK_ROWS = (7, 6, 7)
ROW_PITCH = CIG_DIA * 0.866  # sqrt(3)/2 staggered row spacing

# --- Cavity (mm) -------------------------------------------------------------
CAV_X = CIG_LEN + 2.0                              # 86: length + 2 clearance
CAV_Y = STACK_ROWS[0] * CIG_DIA + 2.0               # 57.3 -> rounded below
CAV_Y = 58.0
CAV_Z = 2.0 * ROW_PITCH + CIG_DIA + 2.0             # ~23.6 -> rounded below
CAV_Z = 24.0

OUTER_X = CAV_X + 2.0 * WALL_THICKNESS              # 89.2
OUTER_Y = CAV_Y + 2.0 * WALL_THICKNESS              # 61.2
BASE_H = CAV_Z + WALL_THICKNESS                     # 25.6

CORNER_FILLET = 3.0
LID_PLATE_T = 3.0
LIP_DEPTH = 3.0
LIP_THICKNESS = 2.0

# --- Thumb notch (front = -Y long wall) --------------------------------------
NOTCH_R = 8.0          # scoop radius
NOTCH_LEN = 24.0       # localized scoop width along X
NOTCH_Z_OVER = 2.5     # cylinder centre height above the rim

EXPORT_DIR = REPO_ROOT / "export"


def make_base() -> cq.Workplane:
    """Hollow box with a thumb-notch scallop in the front rim."""
    base = (
        cq.Workplane("XY")
        .box(OUTER_X, OUTER_Y, BASE_H, centered=(True, True, False))
        .edges("|Z")
        .fillet(CORNER_FILLET)
    )

    cavity = (
        cq.Workplane("XY", origin=(0, 0, WALL_THICKNESS))
        .box(CAV_X, CAV_Y, CAV_Z + 10.0, centered=(True, True, False))
        .edges("|Z")
        .fillet(CORNER_FILLET)
    )
    base = base.cut(cavity)

    # Thumb notch: horizontal cylinder (axis along X) centred above the front
    # rim, scalloping a localized scoop into the rim/wall top for lid lifting.
    notch = (
        cq.Workplane("YZ", origin=(-NOTCH_LEN / 2.0, -(OUTER_Y / 2.0), BASE_H + NOTCH_Z_OVER))
        .circle(NOTCH_R)
        .extrude(NOTCH_LEN)
    )
    base = base.cut(notch)
    return base


def make_lid() -> cq.Workplane:
    """Matching lid plate with an alignment lip (friction slip fit)."""
    lid = (
        cq.Workplane("XY")
        .box(OUTER_X, OUTER_Y, LID_PLATE_T, centered=(True, True, False))
        .edges("|Z")
        .fillet(CORNER_FILLET)
    )

    lip_w = CAV_X - 2.0 * LID_CLEARANCE
    lip_l = CAV_Y - 2.0 * LID_CLEARANCE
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
    return lid.union(ring.cut(ring_hollow))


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
    base_path = EXPORT_DIR / "cigarette_box_base.step"
    lid_path = EXPORT_DIR / "cigarette_box_lid.step"
    cq.exporters.export(base, str(base_path))
    cq.exporters.export(lid, str(lid_path))

    print("Exported:")
    print(f"  {base_path}")
    print(f"  {lid_path}")
    print("Bounding boxes:")
    report_bb("cigarette_box_base", base)
    report_bb("cigarette_box_lid", lid)

    if "--preview" in sys.argv:
        try:
            from ocp_vscode import show  # noqa: PLC0415
        except ImportError:
            print(
                "ocp_vscode not installed — run `uv sync --group desktop` "
                "(macOS + VS Code only) for live preview."
            )
        else:
            show(base, lid, names={"base": "cigarette_box_base", "lid": "cigarette_box_lid"})


if __name__ == "__main__":
    main()