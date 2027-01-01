#!/usr/bin/env python3
"""Liverpool FC keychain — round disc with keyring hole and engraved LFC.

Spec: ~2.5 inch disc (63.5 mm), 0.25 inch thick (6.35 mm), 0.25 inch
engraving depth (6.35 mm -> THROUGH-CUT). Keyring hole O5 mm near the rim.
Engravings: bold through-cut "LFC" (stencil style, no enclosed counters) +
the anthem "YOU'LL NEVER WALK ALONE" RECESSED 1.5 mm (through-cut small
letters would leave floating counter islands inside O/A/R) + a recessed
border ring groove. ANTHEM_DEPTH is parametric.

Print orientation: flat on the bed as modeled, no supports.

Usage:
    python cad/fun/liverpool_keychain.py            # headless
    python cad/fun/liverpool_keychain.py --preview  # ocp-vscode (desktop)
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cadquery as cq

# --- Size (mm) -------------------------------------------------------------------
DISC_DIA = 63.5          # 2.5 inch
PLATE_T = 6.35           # 0.25 inch thick
ENGRAVE_DEPTH = 6.35     # 0.25 inch -> through-cut; set < PLATE_T for recessed
OVERSHOOT = 0.5          # cut overshoot past faces (avoids coplanar faces)

# --- Keyring hole ------------------------------------------------------------------
HOLE_DIA = 5.0
HOLE_Y = 24.0            # near the rim; leaves ~5 mm of material to the edge

# --- Engravings ---------------------------------------------------------------------
FONT = "DejaVu Sans"
LFC_TXT = "LFC"
LFC_SIZE = 18.0          # font size (mm cap height)
LFC_Y = 2.0              # below the hole, centered
ANTHEM_TXT = "YOU'LL NEVER WALK ALONE"
ANTHEM_SIZE = 3.2
ANTHEM_Y = -14.0
ANTHEM_DEPTH = 1.5       # RECESSED: through-cut small letters leave floating
                         # counter islands (O/A/R enclosures); recess stays connected

# Recessed border ring groove (does not disconnect — recessed, not through).
RING_IN = 28.0
RING_OUT = 30.0
RING_DEPTH = 1.5

EXPORT_DIR = REPO_ROOT / "export"


def make_keychain() -> cq.Workplane:
    disc = (
        cq.Workplane("XY")
        .circle(DISC_DIA / 2.0)
        .extrude(PLATE_T)
        .edges("%CIRCLE")
        .fillet(1.0)
    )

    # Keyring hole.
    hole = (
        cq.Workplane("XY", origin=(0, HOLE_Y, -1.0))
        .circle(HOLE_DIA / 2.0)
        .extrude(PLATE_T + 2.0)
    )
    disc = disc.cut(hole)

    # LFC: through-cut (bold stencil letters, no enclosed counters).
    lfc = (
        cq.Workplane("XY", origin=(0, LFC_Y, PLATE_T - ENGRAVE_DEPTH - OVERSHOOT))
        .text(LFC_TXT, LFC_SIZE, ENGRAVE_DEPTH + 2.0 * OVERSHOOT,
              font=FONT, kind="bold", halign="center", valign="center")
    )
    disc = disc.cut(lfc)

    # Anthem: RECESSED (through-cut would leave floating counter islands).
    anthem = (
        cq.Workplane("XY", origin=(0, ANTHEM_Y, PLATE_T - ANTHEM_DEPTH))
        .text(ANTHEM_TXT, ANTHEM_SIZE, ANTHEM_DEPTH + OVERSHOOT,
              font=FONT, kind="bold", halign="center", valign="center")
    )
    disc = disc.cut(anthem)

    # Recessed border ring groove.
    ring = (
        cq.Workplane("XY", origin=(0, 0, PLATE_T - RING_DEPTH))
        .circle(RING_OUT)
        .circle(RING_IN)
        .extrude(RING_DEPTH + OVERSHOOT)
    )
    disc = disc.cut(ring)
    return disc


def report_bb(name: str, part: cq.Workplane) -> None:
    bb = part.val().BoundingBox()
    fits = bb.xlen <= 256.0 and bb.ylen <= 256.0 and bb.zlen <= 256.0
    print(
        f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm "
        f"(fits 256x256x256 bed: {'yes' if fits else 'NO'})"
    )


def main() -> None:
    keychain = make_keychain()
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    path = EXPORT_DIR / "liverpool_keychain.step"
    cq.exporters.export(keychain, str(path))
    print(f"Exported: {path}")
    report_bb("liverpool_keychain", keychain)

    if "--preview" in sys.argv:
        try:
            from ocp_vscode import show  # noqa: PLC0415
        except ImportError:
            print("ocp_vscode not installed — run `uv sync --group desktop`.")
        else:
            show(keychain, names={"keychain": "liverpool_keychain"})


if __name__ == "__main__":
    main()