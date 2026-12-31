#!/usr/bin/env python3
"""Cigarette storage box — 20 Indian king-size cigarettes, sleeve + end flip lid.

Modeled on the classic hard pack (references/image.png): the box is a SLEEVE —
the cigarette bundle (7+6+7 staggered, ~55 x 22 mm cross-section) slides in
along the long axis, and a HINGED FLIP LID caps the small end face (58 x 24 mm
opening = the bundle cross-section). Open the lid and the top row is exposed —
dispense one at a time, like a real pack.

- Sleeve: cavity 86 x 58 x 24, closed floor + closed top wall, open only at the
  +X end. A raised COLLAR (8 mm) frames the opening so the hinge slot and tuck
  catch have material to bite into.
- Hinge: tongue-and-slot on the collar's -Y member — a 0.5 x 18 x 6.3 mm tongue
  on the lid's edge plugs into a 0.7 x 19 x 6.5 mm slot; the tongue root flexes
  (flex stress within layer planes → durable living hinge).
- Tuck: an 8 x 1 x 2.8 mm tab on the lid's +Y edge snaps into a catch pocket in
  the collar's +Y member (0.2 mm clearances) — lift the tab to open.
- Stack: 7 + 6 + 7 staggered rows (row pitch = dia x sqrt(3)/2). King size
  84 mm long, ~7.9 mm dia. Verify your brand with calipers (CIG_DIA).

PRINT ORIENTATIONS (both print-ready in export/):
  * base: sleeve flat on the bed, collar protruding at +X, as modeled.
  * flap: plate flat (64.4 x 27.2 x 2.4), tongue + tab pointing UP, as modeled.
          In use the lid flips onto the collar face; tongue/tab plug in.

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

from cad.common.tolerances import WALL_THICKNESS

# --- Cigarette spec (mm) ----------------------------------------------------
CIG_LEN = 84.0
CIG_DIA = 7.9
ROW_PITCH = CIG_DIA * 0.866  # staggered row pitch

# --- Sleeve (mm) -------------------------------------------------------------
CAV_X = 86.0   # bundle length + clearance
CAV_Y = 58.0   # bundle cross-section width
CAV_Z = 24.0   # bundle cross-section height
OUTER_X = CAV_X + 2.0 * WALL_THICKNESS   # 89.2
OUTER_Y = CAV_Y + 2.0 * WALL_THICKNESS   # 61.2
BASE_H = CAV_Z + 2.0 * WALL_THICKNESS    # 27.2 (floor + top wall)
Z_MID = WALL_THICKNESS + CAV_Z / 2.0     # 13.6 opening centre height
CORNER_FILLET = 3.0

# --- Collar framing the +X opening -------------------------------------------
COLLAR_T = 8.0                  # collar protrusion along X
COLLAR_Y_OUT = CAV_Y / 2 + 3.2  # 32.2 collar half-width (3.2 mm members)

# --- Lid + hinge + tuck (mm) --------------------------------------------------
FLAP_T = 2.4
HINGE_RUN = 18.0    # tongue run along Z
TONGUE_T = 0.5
SLOT_T = 0.7
HINGE_DEPTH = 6.3   # tongue plug depth
SLOT_DEPTH = 6.5
SLOT_RUN = 19.0
TAB_W = 8.0
TAB_T = 1.0
TAB_H = 8.0
TAB_DEPTH = 2.8
CATCH_DEPTH = 3.0
CATCH_CLEAR = 0.2

LID_W = 2.0 * COLLAR_Y_OUT  # 64.4 lid plate width  (box Y)
LID_H = BASE_H              # 27.2 lid plate height (box Z)

EXPORT_DIR = REPO_ROOT / "export"


def make_base() -> cq.Workplane:
    """Sleeve with collar; hinge slot (-Y member) and tuck pocket (+Y member)."""
    body = (
        cq.Workplane("XY")
        .box(OUTER_X, OUTER_Y, BASE_H, centered=(True, True, False))
        .edges("|Z")
        .fillet(CORNER_FILLET)
    )
    collar = (
        cq.Workplane("XY", origin=(OUTER_X / 2.0, 0, 0))
        .box(COLLAR_T, 2.0 * COLLAR_Y_OUT, BASE_H, centered=(False, True, False))
        .edges("|Z")
        .fillet(CORNER_FILLET)
    )
    base = body.union(collar)

    # Cavity: closed at -X, open through the collar at +X, bounded top/bottom.
    cav_len = CAV_X / 2.0 + OUTER_X / 2.0 + COLLAR_T + 2.0
    cavity = (
        cq.Workplane("XY", origin=(-CAV_X / 2.0, 0, WALL_THICKNESS))
        .box(cav_len, CAV_Y, CAV_Z, centered=(False, True, False))
        .edges("|Z")
        .fillet(CORNER_FILLET - WALL_THICKNESS)  # keeps walls uniform at corners
    )
    base = base.cut(cavity)

    # Hinge slot in the collar's -Y member (opens at the collar face, +X).
    slot = (
        cq.Workplane("XY", origin=(OUTER_X / 2.0 + COLLAR_T - SLOT_DEPTH,
                                   -OUTER_Y / 2.0, Z_MID - SLOT_RUN / 2.0))
        .box(SLOT_DEPTH + 1.0, SLOT_T, SLOT_RUN, centered=(False, True, False))
    )
    base = base.cut(slot)

    # Tuck pocket in the collar's +Y member.
    pocket = (
        cq.Workplane("XY", origin=(OUTER_X / 2.0 + COLLAR_T - CATCH_DEPTH,
                                   OUTER_Y / 2.0, Z_MID - TAB_H / 2.0 - CATCH_CLEAR / 2.0))
        .box(CATCH_DEPTH + 1.0, TAB_T + 2.0 * CATCH_CLEAR,
             TAB_H + 2.0 * CATCH_CLEAR, centered=(False, True, False))
    )
    base = base.cut(pocket)
    return base


def make_flap() -> cq.Workplane:
    """Lid in PRINT orientation: plate flat, tongue + tab standing up."""
    plate = (
        cq.Workplane("XY")
        .box(LID_W, LID_H, FLAP_T, centered=(False, False, False))
        .edges("|Z")
        .fillet(1.0)
    )
    # Tongue on the -Y edge (print X = box Y + COLLAR_Y_OUT).
    tongue = (
        cq.Workplane("XY", origin=(-OUTER_Y / 2.0 + COLLAR_Y_OUT, Z_MID, FLAP_T))
        .box(TONGUE_T, HINGE_RUN, HINGE_DEPTH, centered=(True, True, False))
    )
    plate = plate.union(tongue)
    # Tuck tab on the +Y edge.
    tab = (
        cq.Workplane("XY", origin=(OUTER_Y / 2.0 + COLLAR_Y_OUT, Z_MID, FLAP_T))
        .box(TAB_T, TAB_H, TAB_DEPTH, centered=(True, True, False))
    )
    plate = plate.union(tab)
    return plate


def report_bb(name: str, part: cq.Workplane) -> None:
    bb = part.val().BoundingBox()
    fits = bb.xlen <= 256.0 and bb.ylen <= 256.0 and bb.zlen <= 256.0
    print(
        f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm "
        f"(fits 256x256x256 bed: {'yes' if fits else 'NO'})"
    )


def main() -> None:
    base = make_base()
    flap = make_flap()

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    base_path = EXPORT_DIR / "cigarette_box_base.step"
    flap_path = EXPORT_DIR / "cigarette_box_flap.step"

    cq.exporters.export(base, str(base_path))
    cq.exporters.export(flap, str(flap_path))

    print("Exported:")
    print(f"  {base_path}")
    print(f"  {flap_path}")
    print("Bounding boxes:")
    report_bb("cigarette_box_base", base)
    report_bb("cigarette_box_flap", flap)

    if "--preview" in sys.argv:
        try:
            from ocp_vscode import show  # noqa: PLC0415
        except ImportError:
            print(
                "ocp_vscode not installed — run `uv sync --group desktop` "
                "(macOS + VS Code only) for live preview."
            )
        else:
            show(base, flap, names={"base": "cigarette_box_base", "flap": "cigarette_box_flap"})


if __name__ == "__main__":
    main()