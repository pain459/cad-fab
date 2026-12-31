#!/usr/bin/env python3
"""Cigarette storage box — 20 Indian king-size cigarettes, flip-top pack style.

Real-pack experience: a flap hinged at ONE SHORT END (61.2 mm side), tucking
shut at the opposite short end — no hardware, cap-style flip from the short
side. The hinge is a TONGUE-AND-SLOT tab joint: a thin vertical tongue on the
flap's -X end edge plugs into a slot in the box's -X end rim; the tongue root
flexes when the flap opens/closes (flex stress runs within layer planes, so
living-hinge durability is good). The +X tuck tab + catch pocket hold the
flap shut.

Stack 7+6+7 staggered rows (real king-pack packing): cavity 86 x 58 x 24 mm.
Cigarette: king size 84 mm long, ~7.9 mm dia (24.7 mm circumference / pi).

PRINT ORIENTATIONS (both print-ready in export/):
  * base:  open-side up, as modeled.
  * flap:  plate flat on the bed, tongue + tuck tab pointing UP (as modeled).
           In use the flap flips: plate onto the rim, tongue/tab hang down.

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
CIG_LEN = 84.0   # king size (Indian standard)
CIG_DIA = 7.9    # ~24.7 mm circumference / pi; verify your brand
ROW_PITCH = CIG_DIA * 0.866  # staggered row pitch (sqrt(3)/2)

# --- Box (mm) ----------------------------------------------------------------
CAV_X = 86.0     # cigarette length + 2 clearance
CAV_Y = 58.0     # 7 columns x 7.9 + clearance
CAV_Z = 24.0     # staggered 7+6+7 stack height + clearance
OUTER_X = CAV_X + 2.0 * WALL_THICKNESS   # 89.2
OUTER_Y = CAV_Y + 2.0 * WALL_THICKNESS   # 61.2
BASE_H = CAV_Z + WALL_THICKNESS          # 25.6
CORNER_FILLET = 3.0

FLAP_T = 2.4     # flap plate thickness

# --- Tongue-and-slot hinge (rear rim) ----------------------------------------
HINGE_W = 40.0        # tongue width along X
TONGUE_T = 0.6        # tongue thickness (Y)
TONGUE_DEPTH = 7.8    # tongue depth into the slot (Z)
SLOT_T = 0.7          # slot width (Y) — 0.05 clearance per side
SLOT_DEPTH = 8.0      # slot depth (Z) — 0.2 bottom clearance
HINGE_SIDE_CLEAR = 0.5  # per-side X clearance tongue vs slot

# --- Tuck tab + catch (front rim) --------------------------------------------
TAB_W = 8.0
TAB_T = 1.0
TAB_H = 2.0
CATCH_CLEAR = 0.2

EXPORT_DIR = REPO_ROOT / "export"


def make_base() -> cq.Workplane:
    """Box shell, open-side up, with the rear hinge slot and front tuck catch."""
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

    # Hinge slot in the -X short-end rim (centered in the end wall thickness).
    slot = (
        cq.Workplane("XY", origin=(-(CAV_X + OUTER_X) / 4.0, 0, BASE_H - SLOT_DEPTH))
        .box(SLOT_T, HINGE_W + 2.0 * HINGE_SIDE_CLEAR, SLOT_DEPTH + 1.0,
             centered=(True, True, False))
    )
    base = base.cut(slot)

    # Tuck-tab catch pocket in the +X short-end rim.
    catch = (
        cq.Workplane("XY", origin=((CAV_X + OUTER_X) / 4.0, 0,
                                   BASE_H - TAB_H - CATCH_CLEAR))
        .box(TAB_T + 2.0 * CATCH_CLEAR, TAB_W + 2.0 * CATCH_CLEAR,
             TAB_H + CATCH_CLEAR + 1.0, centered=(True, True, False))
    )
    base = base.cut(catch)
    return base


def make_flap() -> cq.Workplane:
    """Flap in PRINT orientation: plate flat, tongue + tuck tab pointing up."""
    flap = (
        cq.Workplane("XY")
        .box(OUTER_X, OUTER_Y, FLAP_T, centered=(True, True, False))
        .edges("|Z")
        .fillet(CORNER_FILLET)
    )
    # Hinge tongue on the -X short end (root fuses to the plate's top face).
    tongue = (
        cq.Workplane("XY", origin=(-(CAV_X + OUTER_X) / 4.0, 0, FLAP_T))
        .box(TONGUE_T, HINGE_W, TONGUE_DEPTH, centered=(True, True, False))
    )
    flap = flap.union(tongue)
    # Tuck tab on the +X short end (snaps into the catch pocket in use).
    tab = (
        cq.Workplane("XY", origin=((CAV_X + OUTER_X) / 4.0, 0, FLAP_T))
        .box(TAB_T, TAB_W, TAB_H, centered=(True, True, False))
    )
    flap = flap.union(tab)
    return flap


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
    old_lid = EXPORT_DIR / "cigarette_box_lid.step"
    if old_lid.exists():
        old_lid.unlink()  # superseded by the flip-top flap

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