#!/usr/bin/env python3
"""Fun parametric geometry — Mobius strip, twisted prism, helix coil, trefoil knot.

Every shape is a watertight solid: the Mobius strip and twisted prism are
lofted from section wires; the coil and knot sweep a circular profile along
their paths. The Mobius strip is a genuine half-twist band: sections rotate
by theta/2 around the band path, closing on themselves after a full loop.

    python cad/fun/geometry_shapes.py                  # build all shapes
    python cad/fun/geometry_shapes.py --shape mobius   # build one shape
    python cad/fun/geometry_shapes.py --preview        # desktop preview

Shapes (export/geometry_<name>.step):
  * mobius      — Mobius strip, half-twist band (R=55, 18 x 2.5 mm section)
  * twistprism  — square prism twisted 180 deg over its height
  * coil        — helical coil (spring), circular wire section
  * knot        — trefoil torus knot (p=2, q=3), circular tube section
"""

import math
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cadquery as cq

# --- Mobius strip (mm) -----------------------------------------------------------
MOB_R = 55.0        # band path radius
MOB_W = 18.0        # band width
MOB_T = 2.5         # band thickness
MOB_SECTIONS = 72

# --- Twisted prism (mm) -----------------------------------------------------------
TWIST_SQ = 45.0
TWIST_H = 140.0
TWIST_DEG = 180.0
TWIST_SECTIONS = 60

# --- Helix coil (mm) ---------------------------------------------------------------
COIL_R = 28.0
COIL_WIRE_R = 3.0
COIL_PITCH = 14.0
COIL_TURNS = 5

# --- Trefoil knot (mm) --------------------------------------------------------------
KNOT_R = 32.0       # knot radius
KNOT_TUBE_R = 4.0   # tube radius
KNOT_SECTIONS = 300

EXPORT_DIR = REPO_ROOT / "export"


def _rect_wire(center, e1, e2, w, t):
    """Closed rectangular wire centered at `center`, spanned by unit axes e1/e2."""
    c = cq.Vector(*center)
    a, b = cq.Vector(*e1), cq.Vector(*e2)
    pts = [c + a * (w / 2) + b * (t / 2), c - a * (w / 2) + b * (t / 2),
           c - a * (w / 2) - b * (t / 2), c + a * (w / 2) - b * (t / 2)]
    edges = [cq.Edge.makeLine(pts[i], pts[(i + 1) % 4]) for i in range(4)]
    return cq.Wire.assembleEdges(edges)


def make_mobius() -> cq.Workplane:
    """Half-twist band: section frame rotates by theta/2 around the path tangent."""
    wires = []
    for i in range(MOB_SECTIONS + 1):
        th = 2.0 * math.pi * i / MOB_SECTIONS
        a = th / 2.0  # half-twist
        P = (MOB_R * math.cos(th), MOB_R * math.sin(th), 0.0)
        r = (math.cos(th), math.sin(th), 0.0)          # radial
        e1 = (r[0] * math.cos(a), r[1] * math.cos(a), -math.sin(a))
        e2 = (r[0] * math.sin(a), r[1] * math.sin(a), math.cos(a))
        wires.append(_rect_wire(P, e1, e2, MOB_W, MOB_T))
    solid = cq.Solid.makeLoft(wires, ruled=True)
    return cq.Workplane("XY").newObject([solid])


def make_twistprism() -> cq.Workplane:
    wires = []
    for i in range(TWIST_SECTIONS + 1):
        z = TWIST_H * i / TWIST_SECTIONS
        a = math.radians(TWIST_DEG * i / TWIST_SECTIONS)
        s = TWIST_SQ / 2.0
        corners = [(-s, -s), (s, -s), (s, s), (-s, s)]
        pts = [(x * math.cos(a) - y * math.sin(a),
                x * math.sin(a) + y * math.cos(a), z) for x, y in corners]
        edges = [cq.Edge.makeLine(cq.Vector(*pts[k]), cq.Vector(*pts[(k + 1) % 4]))
                 for k in range(4)]
        wires.append(cq.Wire.assembleEdges(edges))
    solid = cq.Solid.makeLoft(wires, ruled=True)
    return cq.Workplane("XY").newObject([solid])


def _helix_tangent(t):
    return (-COIL_R * math.sin(t), COIL_R * math.cos(t), COIL_PITCH / (2 * math.pi))


def make_coil() -> cq.Workplane:
    """Helical coil: circular profile swept along a helix path (Frenet frame)."""
    path = cq.Wire.makeHelix(COIL_PITCH, COIL_PITCH * COIL_TURNS, COIL_R)
    n0 = cq.Vector(*_helix_tangent(0)).normalized()
    prof = cq.Workplane(
        cq.Plane(origin=(COIL_R, 0, 0), xDir=(1, 0, 0), normal=n0)
    ).circle(COIL_WIRE_R)
    return prof.sweep(cq.Workplane("XY").newObject([path]), isFrenet=True)


def _knot_point(t):
    # Trefoil (p=2, q=3), scaled to KNOT_R.
    x = (2.0 + math.cos(3.0 * t)) * math.cos(2.0 * t)
    y = (2.0 + math.cos(3.0 * t)) * math.sin(2.0 * t)
    z = math.sin(3.0 * t)
    s = KNOT_R / 3.0
    return (x * s, y * s, z * s)


def make_knot() -> cq.Workplane:
    """Trefoil knot: circular tube swept along a closed polygonal path."""
    n = KNOT_SECTIONS
    pts = [cq.Vector(*_knot_point(2.0 * math.pi * i / n)) for i in range(n)]
    edges = [cq.Edge.makeLine(pts[i], pts[(i + 1) % n]) for i in range(n)]
    path = cq.Wire.assembleEdges(edges)
    h = 1e-4
    p0, p1 = _knot_point(-h), _knot_point(h)
    tan = cq.Vector(p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]).normalized()
    prof = cq.Workplane(
        cq.Plane(origin=cq.Vector(*_knot_point(0)), xDir=(1, 0, 0), normal=tan)
    ).circle(KNOT_TUBE_R)
    return prof.sweep(cq.Workplane("XY").newObject([path]), isFrenet=True)


SHAPES = {
    "mobius": make_mobius,
    "twistprism": make_twistprism,
    "coil": make_coil,
    "knot": make_knot,
}


def report_bb(name: str, part: cq.Workplane) -> None:
    bb = part.val().BoundingBox()
    fits = bb.xlen <= 256.0 and bb.ylen <= 256.0 and bb.zlen <= 256.0
    print(
        f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm "
        f"(fits 256x256x256 bed: {'yes' if fits else 'NO'})"
    )


def main() -> None:
    args = sys.argv[1:]
    shape_name = args[args.index("--shape") + 1] if "--shape" in args else None
    names = [shape_name] if shape_name else list(SHAPES)
    for name in names:
        if name not in SHAPES:
            raise SystemExit(f"unknown shape '{name}' — choose from {list(SHAPES)}")
        part = SHAPES[name]()
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        path = EXPORT_DIR / f"geometry_{name}.step"
        cq.exporters.export(part, str(path))
        print(f"Exported: {path}")
        report_bb(f"geometry_{name}", part)

    if "--preview" in sys.argv:
        try:
            from ocp_vscode import show  # noqa: PLC0415
        except ImportError:
            print("ocp_vscode not installed — run `uv sync --group desktop`.")
        else:
            for name in names:
                show(SHAPES[name](), names={name: f"geometry_{name}"})


if __name__ == "__main__":
    main()