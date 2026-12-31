#!/usr/bin/env python3
"""microSD card holder — desktop slot block for N microSD cards.

Cards stand upright in slots (15 x 11 x 1 mm cards); a thumb scallop over
each slot exposes the card top for removal. Parametric slot count.

Usage:
    python cad/desk/sd_card_holder.py            # headless
    python cad/desk/sd_card_holder.py --preview  # ocp-vscode (desktop)
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cadquery as cq
from OCP.gp import gp_Vec

# --- Card spec (mm) ----------------------------------------------------------
SD_L = 15.0
SD_W = 11.0
SD_T = 1.0

# --- Slot / block (mm) --------------------------------------------------------
SLOT_T = 1.6          # card thickness + 0.6 clearance
SLOT_L = 15.6         # card length + 0.6 clearance
SLOT_DEPTH = 8.0      # card stands ~3 mm proud for grip
RIB = 2.5             # material between slots
END_WALL = 4.0
SIDE_WALL = 3.0
FLOOR = 3.0
N_SLOTS = 6
SCALLOP_R = 7.0       # thumb scallop radius

L = 2.0 * END_WALL + N_SLOTS * SLOT_T + (N_SLOTS - 1) * RIB
D = SLOT_L + 2.0 * SIDE_WALL
H = FLOOR + SLOT_DEPTH

EXPORT_DIR = REPO_ROOT / "export"


def slot_centers():
    x0 = -L / 2.0 + END_WALL + SLOT_T / 2.0
    return [x0 + i * (SLOT_T + RIB) for i in range(N_SLOTS)]


def make_holder() -> cq.Workplane:
    block = (
        cq.Workplane("XY")
        .box(L, D, H, centered=(True, True, False))
        .edges("|Z")
        .fillet(2.0)
    )
    for xc in slot_centers():
        slot = (
            cq.Workplane("XY", origin=(xc, 0, H - SLOT_DEPTH))
            .box(SLOT_T, SLOT_L, SLOT_DEPTH + 1.0, centered=(True, True, False))
        )
        block = block.cut(slot)
        # Thumb scallop through the FRONT wall above each slot (top face intact).
        scallop = cq.Solid.makeCylinder(
            SCALLOP_R, SIDE_WALL + 2.0,
            gp_Vec(xc, -D / 2.0 - 1.0, H), gp_Vec(0, 1, 0),
        )
        block = block.cut(cq.Workplane("XY").newObject([scallop]))
    return block


def report_bb(name: str, part: cq.Workplane) -> None:
    bb = part.val().BoundingBox()
    fits = bb.xlen <= 256.0 and bb.ylen <= 256.0 and bb.zlen <= 256.0
    print(
        f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm "
        f"(fits 256x256x256 bed: {'yes' if fits else 'NO'})"
    )


def main() -> None:
    holder = make_holder()
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    path = EXPORT_DIR / "sd_card_holder.step"
    cq.exporters.export(holder, str(path))
    print(f"Exported: {path}")
    report_bb("sd_card_holder", holder)

    if "--preview" in sys.argv:
        try:
            from ocp_vscode import show  # noqa: PLC0415
        except ImportError:
            print("ocp_vscode not installed — run `uv sync --group desktop`.")
        else:
            show(holder, names={"holder": "sd_card_holder"})


if __name__ == "__main__":
    main()