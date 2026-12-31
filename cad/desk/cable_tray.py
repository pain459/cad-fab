#!/usr/bin/env python3
"""Under-desk cable tray — hooks over the desk edge, no hardware.

Tray hangs below the desk edge; two integral hooks capture the edge (desk
thickness parametric). The hook bar underside slopes at 45 deg so the whole
part prints support-free as modeled (tray open-side up).

PRINT ORIENTATION: as modeled — tray open-side up, hooks up. No supports.

Usage:
    python cad/desk/cable_tray.py            # headless
    python cad/desk/cable_tray.py --preview  # ocp-vscode (desktop)
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cadquery as cq

# --- Tray (mm) ------------------------------------------------------------------
TRAY_X = 130.0
TRAY_Y = 60.0
TRAY_Z = 35.0
TRAY_WALL = 2.4

# --- Hook / desk (mm) -----------------------------------------------------------
DESK_T = 18.0        # desk thickness (measure yours)
DESK_CLEAR = 0.6     # clearance over the desk top
HOOK_T = 6.0         # hook material thickness
HOOK_W = 40.0        # hook width along X
HOOK_X_CENTERS = (-35.0, 35.0)

EXPORT_DIR = REPO_ROOT / "export"


def make_tray() -> cq.Workplane:
    """Tray with open top at z=0; body z in [-TRAY_Z, 0]; desk edge at y=+TRAY_Y/2."""
    tray = (
        cq.Workplane("XY")
        .box(TRAY_X, TRAY_Y, TRAY_Z, centered=(True, True, False))
        .translate((0, 0, -TRAY_Z))
        .edges("|Z")
        .fillet(3.0)
    )
    cavity = (
        cq.Workplane("XY", origin=(0, 0, -TRAY_Z + TRAY_WALL))
        .box(TRAY_X - 2 * TRAY_WALL, TRAY_Y - 2 * TRAY_WALL,
             TRAY_Z - TRAY_WALL + 2.0, centered=(True, True, False))
        .edges("|Z")
        .fillet(1.5)
    )
    tray = tray.cut(cavity)

    # Desk occupies y < TRAY_Y/2, z in [0, DESK_T]. Hook polygon in the Y-Z
    # plane (u = global Y, v = global Z), extruded along +X:
    #   A(27.6,-12) B(36,-12) C(36,24.6) D(30,24.6)   member (fuses into tray wall)
    #   E(5.4,49.2) F(5.4,43.2)                        sloped bar over the desk (45 deg)
    #   G(30,18.6) H(30,-1)                            bar underside clears the desk top
    y_edge = TRAY_Y / 2.0            # 30.0 desk edge
    z_bar = DESK_T + DESK_CLEAR      # 18.6 bar underside at the member
    top_z = z_bar + HOOK_T           # 24.6
    run = z_bar + HOOK_T - DESK_CLEAR - HOOK_T  # 45-deg slope run == 24.6
    far_y = y_edge - run             # 5.4
    pts = [
        (y_edge - 2.4, -12.0),       # A: inside tray wall (fuses), below desk
        (y_edge + HOOK_T, -12.0),    # B
        (y_edge + HOOK_T, top_z),    # C
        (y_edge, top_z),             # D
        (far_y, top_z + run),        # E: sloped bar top (45 deg)
        (far_y, z_bar + run),        # F: sloped bar underside (45 deg)
        (y_edge, z_bar),             # G
        (y_edge, -1.0),              # H
    ]
    for xc in HOOK_X_CENTERS:
        hook = (
            cq.Workplane("YZ", origin=(xc - HOOK_W / 2.0, 0, 0))
            .polyline(pts).close()
            .extrude(HOOK_W)
        )
        tray = tray.union(hook)
    return tray


def report_bb(name: str, part: cq.Workplane) -> None:
    bb = part.val().BoundingBox()
    fits = bb.xlen <= 256.0 and bb.ylen <= 256.0 and bb.zlen <= 256.0
    print(
        f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm "
        f"(fits 256x256x256 bed: {'yes' if fits else 'NO'})"
    )


def main() -> None:
    tray = make_tray()
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    path = EXPORT_DIR / "cable_tray.step"
    cq.exporters.export(tray, str(path))
    print(f"Exported: {path}")
    report_bb("cable_tray", tray)

    if "--preview" in sys.argv:
        try:
            from ocp_vscode import show  # noqa: PLC0415
        except ImportError:
            print("ocp_vscode not installed — run `uv sync --group desktop`.")
        else:
            show(tray, names={"tray": "cable_tray"})


if __name__ == "__main__":
    main()