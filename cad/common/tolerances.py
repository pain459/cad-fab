"""Shared tolerance constants — single source of truth for all cad-fab designs.

Target printer: Bambu Lab A1 (256 x 256 x 256 mm bed, 0.4 mm nozzle).
Materials: PETG / PLA / TPU. All units in millimetres.
"""

# --- Shell / fits -----------------------------------------------------------

# 4 wall loops at 0.4 mm nozzle.
WALL_THICKNESS = 1.6

# Per-side slip-fit clearance for lid-on-base features.
LID_CLEARANCE = 0.25

# Per-side clearance around USB-C and other connector cutouts.
PORT_CLEARANCE = 0.20

# --- Screw / insert pilot holes ---------------------------------------------

# Blind hole for M3 heat-set brass inserts (M3 x 4 mm long x 5 mm OD).
M3_HEAT_SET_DIA = 4.0

# Self-tapping pilot hole in PETG for M2 screws.
M2_SELF_TAP_DIA = 1.6

# Self-tapping pilot hole in PETG for M3 screws.
M3_SELF_TAP_DIA = 2.5

# --- Printer ----------------------------------------------------------------

# Build plate footprint of the Bambu Lab A1.
BUILD_PLATE_XY = 256.0