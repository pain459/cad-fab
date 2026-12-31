#!/usr/bin/env python3
"""Parametric sample electronics enclosure for the Bambu Lab A1.

Builds two solids:
  * base — hollowed shell (80 x 50 x 25 mm inner), 3 mm outer vertical
    fillets, four M2 self-tap PCB standoffs, USB-C cutout on a short wall.
  * lid  — matching footprint top plate (4 mm, 3 mm fillets) with an inner
    lip inset by LID_CLEARANCE per side that drops into the base cavity.

Exports STEP files to export/ and prints bounding boxes for build-plate
fit verification.

Usage:
    python cad/enclosures/sample_box.py            # headless (Linux server)
    python cad/enclosures/sample_box.py --preview  # live preview via ocp-vscode
                                                 # (macOS + VS Code; needs
                                                 # `uv sync --group desktop`)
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
    M2_SELF_TAP_DIA,
    PORT_CLEARANCE,
    WALL_THICKNESS,
)

# --- Design parameters (mm) --------------------------------------------------

# Inner (usable) dimensions of the enclosure.
INNER_X = 80.0
INNER_Y = 50.0
INNER_Z = 25.0

# Outer vertical corner fillets (kept on both shell walls and lid plate;
# the cavity is filleted with the same radius to keep wall thickness even).
CORNER_FILLET = 3.0

# Lid: top-plate thickness and inner-lip depth.
LID_PLATE_T = 4.0
LIP_DEPTH = 3.0
LIP_THICKNESS = 2.0  # radial wall thickness of the lip ring

# PCB standoffs: symmetric pair pattern, OD sized for an M2 self-tap pilot.
STANDOFF_OD = 6.0  # >= M2_SELF_TAP_DIA + 2 * 2 mm wall
STANDOFF_H = 5.0
STANDOFF_SPACING_X = 60.0
STANDOFF_SPACING_Y = 30.0

# USB-C cutout: nominal 10 x 4 mm envelope, expanded per side by PORT_CLEARANCE.
USB_C_W = 10.0
USB_C_H = 4.0
USB_C_ABOVE_PCB = 2.0  # connector centre height above the standoff tops

# Derived outer geometry (must stay consistent with tolerances.py).
OUTER_X = INNER_X + 2.0 * WALL_THICKNESS  # 83.2
OUTER_Y = INNER_Y + 2.0 * WALL_THICKNESS  # 53.2
BASE_H = INNER_Z + WALL_THICKNESS  # 26.6 (floor = WALL_THICKNESS)

EXPORT_DIR = REPO_ROOT / "export"


def make_base() -> cq.Workplane:
    """Hollow base shell with standoffs and a USB-C cutout on one short wall."""
    base = (
        cq.Workplane("XY")
        .box(OUTER_X, OUTER_Y, BASE_H, centered=(True, True, False))
        .edges("|Z")
        .fillet(CORNER_FILLET)
    )

    # Cavity: cut from the floor top surface upward through the open rim.
    # Filleted with the same radius so wall thickness stays uniform.
    cavity = (
        cq.Workplane("XY", origin=(0, 0, WALL_THICKNESS))
        .box(INNER_X, INNER_Y, INNER_Z + 10.0, centered=(True, True, False))
        .edges("|Z")
        .fillet(CORNER_FILLET)
    )
    base = base.cut(cavity)

    # Four symmetric PCB standoffs on the cavity floor, each with an M2
    # self-tap pilot hole (blind, exactly the standoff height deep).
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx = sx * STANDOFF_SPACING_X / 2.0
            cy = sy * STANDOFF_SPACING_Y / 2.0
            standoff = (
                cq.Workplane("XY", origin=(cx, cy, WALL_THICKNESS))
                .circle(STANDOFF_OD / 2.0)
                .extrude(STANDOFF_H)
            )
            base = base.union(standoff)
            pilot = (
                cq.Workplane("XY", origin=(cx, cy, WALL_THICKNESS + STANDOFF_H))
                .circle(M2_SELF_TAP_DIA / 2.0)
                .extrude(-STANDOFF_H)
            )
            base = base.cut(pilot)

    # USB-C cutout through one short wall (wall normal to X), centred on Y.
    # Vertical centre sits above the standoff tops (PCB seating plane).
    z_centre = WALL_THICKNESS + STANDOFF_H + USB_C_H / 2.0 + USB_C_ABOVE_PCB
    slot = (
        cq.Workplane("YZ", origin=(-OUTER_X / 2.0 - 5.0, 0, z_centre))
        .slot2D(USB_C_W + 2.0 * PORT_CLEARANCE, USB_C_H + 2.0 * PORT_CLEARANCE)
        .extrude(OUTER_X + 10.0)
    )
    base = base.cut(slot)
    return base


def make_lid() -> cq.Workplane:
    """Matching top plate (4 mm, 3 mm fillets) with an inset inner lip."""
    lid = (
        cq.Workplane("XY")
        .box(OUTER_X, OUTER_Y, LID_PLATE_T, centered=(True, True, False))
        .edges("|Z")
        .fillet(CORNER_FILLET)
    )

    # Lip ring: outer profile inset by LID_CLEARANCE per side from the base
    # cavity so it drops in as a slip fit. Fillet tracks the cavity radius.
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
    return lid.union(ring.cut(ring_hollow))


def report_bb(name: str, part: cq.Workplane) -> None:
    bb = part.val().BoundingBox()
    fits = (
        bb.xlen <= 256.0 and bb.ylen <= 256.0 and bb.zlen <= 256.0
    )  # Bambu Lab A1 bed, Z margin generous in practice
    print(
        f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm "
        f"(fits 256x256x256 bed: {'yes' if fits else 'NO'})"
    )


def main() -> None:
    base = make_base()
    lid = make_lid()

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    base_path = EXPORT_DIR / "sample_box_base.step"
    lid_path = EXPORT_DIR / "sample_box_lid.step"
    cq.exporters.export(base, str(base_path))
    cq.exporters.export(lid, str(lid_path))

    print("Exported:")
    print(f"  {base_path}")
    print(f"  {lid_path}")
    print("Bounding boxes:")
    report_bb("sample_box_base", base)
    report_bb("sample_box_lid", lid)

    if "--preview" in sys.argv:
        try:
            from ocp_vscode import show  # noqa: PLC0415
        except ImportError:
            print(
                "ocp_vscode not installed — run `uv sync --group desktop` "
                "(macOS + VS Code only) for live preview."
            )
        else:
            show(base, lid, names={"base": "sample_box_base", "lid": "sample_box_lid"})


if __name__ == "__main__":
    main()