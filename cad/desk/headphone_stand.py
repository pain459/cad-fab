#!/usr/bin/env python3
"""Headphone stand — weighted base, post, and a J-cradle hook.

Headphones hang on the hook (arm out from the post top, 90-deg bend up-and-back,
retaining tip). Tall post prints fine on the A1 (256 mm bed); cylinder
surfaces are self-supporting — no supports.

Usage:
    python cad/desk/headphone_stand.py            # headless
    python cad/desk/headphone_stand.py --preview  # ocp-vscode (desktop)
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cadquery as cq
from OCP.gp import gp_Vec

# --- Base / post (mm) -------------------------------------------------------------
BASE_DIA = 110.0
BASE_T = 12.0
POST_DIA = 24.0
POST_H = 190.0          # post rises from z = BASE_T - 2 (fused) to POST_TOP_Z

# --- Hook (mm) ----------------------------------------------------------------------
HOOK_TUBE_DIA = 16.0    # hook rod diameter
ARM_LEN = 60.0          # horizontal arm length from the post axis
BEND_R = 25.0           # bend centerline radius (90-deg bend)
TIP_H = 20.0            # retaining tip height

POST_TOP_Z = BASE_T - 2.0 + POST_H   # 200.0
# Bend centerline: torus center sits BEND_R above the arm end so the bend
# starts tangent to the arm (+Y) and curves 90 deg up-and-back (-Y).
BEND_CENTER = (0.0, ARM_LEN, POST_TOP_Z + BEND_R)  # (0, 60, 225)

EXPORT_DIR = REPO_ROOT / "export"


def make_stand() -> cq.Workplane:
    base = (
        cq.Workplane("XY")
        .circle(BASE_DIA / 2.0)
        .extrude(BASE_T)
        .edges("%CIRCLE")
        .fillet(2.0)
    )
    post = (
        cq.Workplane("XY", origin=(0, 0, BASE_T - 2.0))
        .circle(POST_DIA / 2.0)
        .extrude(POST_H)
    )
    r = HOOK_TUBE_DIA / 2.0
    # Horizontal arm from the post out along +Y at the post top.
    arm = cq.Solid.makeCylinder(
        r, ARM_LEN + POST_DIA / 2.0,
        gp_Vec(0, -POST_DIA / 2.0, POST_TOP_Z), gp_Vec(0, 1, 0),
    )
    # 90-deg bend (inward J-cradle): circular profile swept along an arc edge.
    # Arc angles 90..180 run from the tip end (ARM_LEN - BEND_R, POST_TOP_Z +
    # BEND_R) down to the arm end (ARM_LEN, POST_TOP_Z) — tangent to both.
    bend_arc = cq.Edge.makeCircle(
        BEND_R, gp_Vec(*BEND_CENTER), gp_Vec(1, 0, 0), 90.0, 180.0
    )
    start = bend_arc.startPoint()
    tan = bend_arc.tangentAt(0)
    prof = cq.Workplane(
        cq.Plane(origin=(start.x, start.y, start.z), xDir=(1, 0, 0),
                 normal=cq.Vector(tan.x, tan.y, tan.z))
    ).circle(r)
    bend_wire = cq.Wire.assembleEdges([bend_arc])
    bend = prof.sweep(cq.Workplane("XY").newObject([bend_wire]), isFrenet=True).val()
    # Retaining tip: vertical rod up from the bend end.
    tip = cq.Solid.makeCylinder(
        r, TIP_H,
        gp_Vec(0, BEND_CENTER[1] - BEND_R, BEND_CENTER[2]), gp_Vec(0, 0, 1),
    )
    # Raw Shape.fuse (no clean()): keeps tangent junction faces intact.
    # Extract the single solid (a bare compound confuses solid classifiers).
    fused = base.val().fuse(post.val()).fuse(arm).fuse(bend).fuse(tip)
    solids = fused.Solids()
    if len(solids) != 1:
        raise RuntimeError(f"expected 1 fused solid, got {len(solids)}")
    return cq.Workplane("XY").newObject([solids[0]])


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
    path = EXPORT_DIR / "headphone_stand.step"
    cq.exporters.export(stand, str(path))
    print(f"Exported: {path}")
    report_bb("headphone_stand", stand)

    if "--preview" in sys.argv:
        try:
            from ocp_vscode import show  # noqa: PLC0415
        except ImportError:
            print("ocp_vscode not installed — run `uv sync --group desktop`.")
        else:
            show(stand, names={"stand": "headphone_stand"})


if __name__ == "__main__":
    main()