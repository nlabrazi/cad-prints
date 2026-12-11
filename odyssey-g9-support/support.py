"""Samsung Odyssey G9 OLED adjustable desk stabilizer (PLA, support-free, Bambu Lab A1).

Three-piece non-rotating jack-stand design (print 2 sets: left & right):
1. base_pillar   - wide flared desk base + M24x4 45-deg printable thread with anti-rotation flats
2. adjust_collar - ergonomic fluted nut ring for fine height adjustment (140..172 mm cradle floor)
3. cradle_top    - non-rotating padded-channel cradle (~24 mm wide for ~15 mm bezel + soft foam/felt)

Also exposes `thread_test` (~15 min PLA tolerance check), `print_plate` (all 3 parts flat on Z=0),
and `assembly` (full preview with live height slider).

Check:
  cad model dfm "$ID" --process printing --technology fdm --material pla --build-volume 256x256x256
"""

import math
import build123d as bd
from cad import model

# Tunable user parameters (editable live in the text-to-cad viewer)
TARGET_HEIGHT = model.param("target_height", 156.0, min=140.0, max=172.0, step=0.5, unit="mm")
CRADLE_INNER_DEPTH = model.param("cradle_inner_depth", 16.0, min=14.0, max=30.0, step=1.0, unit="mm")
CRADLE_WIDTH = model.param("cradle_width", 46.0, min=36.0, max=60.0, step=2.0, unit="mm")
THREAD_CLEARANCE = model.param("thread_clearance", 0.30, min=0.20, max=0.45, step=0.05, unit="mm")
SLIDE_CLEARANCE = model.param("slide_clearance", 0.35, min=0.20, max=0.50, step=0.05, unit="mm")
BASE_DIAMETER = model.param("base_diameter", 66.0, min=54.0, max=80.0, step=2.0, unit="mm")

# Structural constants (mm)
PITCH = 4.0
THREAD_MAJOR_R = 12.0  # M24x4 external major radius (Ø 24 mm)
THREAD_DEPTH = 1.3  # 45-deg printable trapezoidal thread depth (leaves >= 0.6 mm crest >= 3 layers)
THREAD_MINOR_R = THREAD_MAJOR_R - THREAD_DEPTH  # 10.7 mm
FLAT_HALF_Y = 9.6  # Double anti-rotation flats across Y = 19.2 mm (1.1 mm clear of minor core)

BASE_FLANGE_H = 8.0
BASE_TAPER_TOP_Z = 34.0
NECK_R = 13.0  # Ø 26 mm stop shoulder under threads
PILLAR_THREAD_START = 60.0  # Exact multiple of PITCH (4.0) for phase-locked nut engagement
PILLAR_THREAD_END = 120.0  # Exact multiple of PITCH (4.0): 15 full turns, guides cradle to max height
PILLAR_GUIDE_TOP = 124.0  # 4 mm chamfered pilot tip at THREAD_MINOR_R so collar threads on from top

COLLAR_H = 20.0
COLLAR_OUTER_R = 21.0  # Ø 42 mm knurled collar

CRADLE_BOTTOM_R = 16.0  # Ø 32 mm bearing face resting cleanly on Ø 42 mm collar
CRADLE_SOCKET_STRAIGHT_H = 45.5  # Guided socket depth (clears guide top at 140 mm min height)
CRADLE_FLOOR_H = 60.0  # Cradle floor height above collar top (leaves >= 4 mm solid roof)
CRADLE_LIP_H = 5.0
CRADLE_LIP_THICK = 4.0


def _pla_material():
    from bd_materials import plastics
    from bd_materials.processes import fdm

    return plastics.pla(process=fdm(layer_height_mm=0.2))


def _ensure_positive_solid(shape, name: str):
    """Ensure a solid is valid and outward-oriented (positive volume)."""
    assert shape is not None, f"{name}: produced None"
    solids = shape.solids()
    assert solids, f"{name}: produced empty geometry"
    part = solids[0] if len(solids) == 1 else shape
    if part.volume < 0:
        part = -part
    assert part.volume > 0, f"{name}: non-positive volume ({part.volume})"
    return part


def _revolve_xz_profile(pts):
    """Revolve an (r, z) polyline in XZ around Axis.Z with guaranteed outward normals."""
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Polyline(*pts, close=True)
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z)
    return _ensure_positive_solid(bp.part, "revolve_xz")


def _make_single_thread_turn(
    minor_r: float,
    major_r: float,
    pitch: float,
    overlap: float = 0.22,
    is_internal: bool = False,
):
    """Build one exact 360-deg 45-degree trapezoidal helical turn (OCCT-safe, zero multi-turn drift)."""
    depth = major_r - minor_r
    crest_half = 0.38 if is_internal else 0.32
    root_half = crest_half + depth  # <= 1.68 mm at r = minor_r
    r_in = minor_r - overlap
    z_in = root_half + overlap
    r_out = major_r

    pts = [
        (r_in, -z_in),
        (r_in, z_in),
        (r_out, crest_half),
        (r_out, -crest_half),
    ]

    helix = bd.Helix(pitch=pitch, height=pitch, radius=minor_r, center=(0, 0, 0))
    with bd.BuildPart() as tp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Polyline(*pts, close=True)
            bd.make_face()
        bd.sweep(path=helix, is_frenet=True)
    return _ensure_positive_solid(tp.part, "single_thread_turn")


def _build_external_thread_on_core(core, minor_r: float, major_r: float, pitch: float, z0: float, z1: float):
    """Fuse exact single-turn external threads onto core over [z0, z1] (z0, z1 multiples of pitch)."""
    one = _make_single_thread_turn(minor_r, major_r, pitch, is_internal=False)
    n_turns = int(round((z1 - z0) / pitch))
    trim_box = bd.Pos(0, 0, (z0 + z1) / 2.0) * bd.Box(
        (major_r + 6.0) * 2.0, (major_r + 6.0) * 2.0, z1 - z0
    )
    res = core
    for k in range(-1, n_turns + 1):
        turn = bd.Pos(0, 0, z0 + k * pitch) * one
        clipped = turn & trim_box
        if clipped is not None and clipped.solids() and clipped.volume > 1.0:
            res = _ensure_positive_solid(res + clipped, f"ext_thread_turn_{k}")
    return res


def _cut_internal_thread_in_ring(ring, minor_r: float, major_r: float, pitch: float, height: float):
    """Cut exact single-turn internal threads through ring over [0, height] (phase-locked to Z=0)."""
    one = _make_single_thread_turn(minor_r, major_r, pitch, is_internal=True)
    n_turns = int(math.ceil(height / pitch))
    res = ring
    for k in range(-1, n_turns + 1):
        turn = bd.Pos(0, 0, k * pitch) * one
        res = _ensure_positive_solid(res - turn, f"int_thread_turn_{k}")
    assert res.volume < ring.volume - 100.0, (
        f"Internal thread cut removed too little volume (ring={ring.volume:.1f}, res={res.volume:.1f})"
    )
    return res


def _apply_double_flats(solid, half_y: float, z_min: float, z_max: float):
    """Trim front and back Y planes above z_min using a single symmetric keep-envelope."""
    base_keep = bd.Pos(0, 0, z_min / 2.0 - 0.5) * bd.Box(120.0, 120.0, z_min + 1.0)
    upper_keep = bd.Pos(0, 0, (z_min + z_max) / 2.0) * bd.Box(
        120.0, half_y * 2.0, z_max - z_min + 2.0
    )
    keep_env = _ensure_positive_solid(base_keep + upper_keep, "flat_keep_env")
    res = _ensure_positive_solid(solid & keep_env, "double_flats")
    # Verify both +Y and -Y flats were applied cleanly without extra booleans
    upper_ys = [v.Y for v in res.vertices() if v.Z > z_min + 2.0]
    assert upper_ys, "Double flats check found no upper vertices"
    assert min(upper_ys) >= -half_y - 0.05 and max(upper_ys) <= half_y + 0.05, (
        f"Double flats failed: Y bounds [{min(upper_ys):.2f}, {max(upper_ys):.2f}] exceed ±{half_y}"
    )
    return res


def _build_base_pillar(base_d: float):
    base_r = base_d / 2.0
    # Base flange + flared cone + neck shoulder supporting thread start;
    # pilot nose above threads stays strictly at THREAD_MINOR_R so adjust_collar threads on from top
    profile_pts = [
        (0.0, 0.0),
        (base_r - 1.0, 0.0),
        (base_r, 1.0),
        (base_r, BASE_FLANGE_H),
        (NECK_R, BASE_TAPER_TOP_Z),
        (NECK_R, PILLAR_THREAD_START - 2.0),
        (THREAD_MAJOR_R, PILLAR_THREAD_START - 1.0),
        (THREAD_MAJOR_R, PILLAR_THREAD_START),
        (THREAD_MINOR_R, PILLAR_THREAD_START + THREAD_DEPTH),
        (THREAD_MINOR_R, PILLAR_GUIDE_TOP - 1.5),
        (THREAD_MINOR_R - 1.5, PILLAR_GUIDE_TOP),
        (0.0, PILLAR_GUIDE_TOP),
    ]
    core = _revolve_xz_profile(profile_pts)

    # Thread phase-locked on multiples of PITCH [60.0..120.0]; bottom supported by shoulder at 60.0
    pillar = _build_external_thread_on_core(
        core, THREAD_MINOR_R, THREAD_MAJOR_R, PITCH, PILLAR_THREAD_START, PILLAR_THREAD_END
    )
    # Cut symmetric anti-rotation flats across thread + pilot tip
    pillar = _apply_double_flats(
        pillar, FLAT_HALF_Y, PILLAR_THREAD_START, PILLAR_GUIDE_TOP
    )

    # Assembly-path check: unthreaded pilot tip above threads must fit inside adjust_collar minor bore
    tip_verts = [v for v in pillar.vertices() if v.Z > PILLAR_THREAD_END + 0.05]
    assert tip_verts, "Pilot tip above threads missing"
    max_tip_r = max(math.hypot(v.X, v.Y) for v in tip_verts)
    assert max_tip_r <= THREAD_MINOR_R + 0.05, (
        f"Pilot tip radius {max_tip_r:.2f} mm exceeds minor radius {THREAD_MINOR_R:.2f} mm"
    )

    pillar.label = "base_pillar"
    pillar.material = _pla_material()
    pillar.color = "#2b303a"
    return pillar


def _build_adjust_collar(clearance: float, height: float = COLLAR_H):
    # Plain cylinder with 16 circular grip flutes, cleanly chamfered via non-coplanar envelope
    chamf = 1.4
    raw = bd.Pos(0, 0, height / 2.0) * bd.Cylinder(COLLAR_OUTER_R, height + 2.0)
    # Rotate bore cylinder seam by 17 deg so it never coincides with the helix seam at angle 0 deg
    bore = (
        bd.Pos(0, 0, height / 2.0)
        * bd.Rot(0, 0, 17.0)
        * bd.Cylinder(THREAD_MINOR_R + clearance, height + 4.0)
    )
    fluted = _ensure_positive_solid(raw - bore, "collar_raw")

    n_flutes = 16
    flute_r = 2.0
    flute_orbit = COLLAR_OUTER_R + 1.25  # 0.75 mm deep smooth grip scallops (< chamf 1.4 mm -> zero thin slivers)
    flutes = []
    for i in range(n_flutes):
        ang = 2.0 * math.pi * i / n_flutes
        fx = flute_orbit * math.cos(ang)
        fy = flute_orbit * math.sin(ang)
        flutes.append(bd.Pos(fx, fy, height / 2.0) * bd.Cylinder(flute_r, height + 4.0))
    fluted = _ensure_positive_solid(fluted - flutes, "collar_fluted")

    env = _revolve_xz_profile(
        [
            (0.0, 0.0),
            (COLLAR_OUTER_R - chamf, 0.0),
            (COLLAR_OUTER_R, chamf),
            (COLLAR_OUTER_R, height - chamf),
            (COLLAR_OUTER_R - chamf, height),
            (0.0, height),
        ]
    )
    ring = _ensure_positive_solid(fluted & env, "collar_chamfered")

    collar = _cut_internal_thread_in_ring(
        ring,
        THREAD_MINOR_R + clearance,
        THREAD_MAJOR_R + clearance,
        PITCH,
        height,
    )

    lead_h = THREAD_DEPTH + 0.3
    lead_bot = bd.Pos(0, 0, -0.2) * bd.Cone(
        THREAD_MAJOR_R + clearance + 0.5,
        THREAD_MINOR_R + clearance,
        lead_h + 0.2,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    lead_top = bd.Pos(0, 0, height - lead_h) * bd.Cone(
        THREAD_MINOR_R + clearance,
        THREAD_MAJOR_R + clearance + 0.5,
        lead_h + 0.2,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    collar = _ensure_positive_solid(collar - [lead_bot, lead_top], "collar_thread_leads")

    collar.label = "adjust_collar"
    collar.material = _pla_material()
    collar.color = "#4a6fa5"
    return collar


def _build_cradle_top(inner_depth: float, width: float, slide_clr: float):
    """Build cradle_top with self-supporting 45-deg internal socket roof and zero external overhangs."""
    outer_y = inner_depth + 2.0 * CRADLE_LIP_THICK
    outer_x = width

    bore_r = THREAD_MAJOR_R + slide_clr
    bore_half_y = FLAT_HALF_Y + slide_clr
    bridge_r = 2.2  # 4.4 mm diameter top bridge (< 5 mm FDM limit, zero supports)
    roof_rise = bore_r - bridge_r  # ~10.15 mm -> exact 45-deg self-supporting roof

    # 1. Outer body built with unified 8-edge RectangleRounded topology (zero step/overhang!)
    bot_d = CRADLE_BOTTOM_R * 2.0  # 32.0 mm (matches outer_y=32.0 mm flush!)
    bot_r = CRADLE_BOTTOM_R - 0.6  # 15.4 mm corner radius (nearly circular bearing seat)

    with bd.BuildPart() as bot_chamf_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(0.0)):
            bd.RectangleRounded(bot_d - 1.6, bot_d - 1.6, bot_r - 0.8)
        with bd.BuildSketch(bd.Plane.XY.offset(0.8)):
            bd.RectangleRounded(bot_d, bot_d, bot_r)
        bd.loft(ruled=True)
    bot_chamf = _ensure_positive_solid(bot_chamf_bp.part, "cradle_bot_chamf")

    with bd.BuildPart() as lower_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(0.8)):
            bd.RectangleRounded(bot_d, bot_d, bot_r)
        bd.extrude(amount=9.2)
    lower = _ensure_positive_solid(lower_bp.part, "cradle_lower")

    with bd.BuildPart() as taper_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(10.0)):
            bd.RectangleRounded(bot_d, bot_d, bot_r)
        with bd.BuildSketch(bd.Plane.XY.offset(26.0)):
            bd.RectangleRounded(outer_x, outer_y, 5.0)
        bd.loft(ruled=True)
    taper = _ensure_positive_solid(taper_bp.part, "cradle_taper")

    with bd.BuildPart() as upper_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(26.0)):
            bd.RectangleRounded(outer_x, outer_y, 5.0)
        bd.extrude(amount=CRADLE_FLOOR_H - 26.0)
    upper = _ensure_positive_solid(upper_bp.part, "cradle_upper")

    body = _ensure_positive_solid(bot_chamf + lower + taper + upper, "cradle_body")

    # 2. Low-profile rounded retaining lips flush inside the rounded rectangle footprint (zero overhang)
    lip_len_x = outer_x - 10.0  # Strictly inside the R=5 mm corners of RectangleRounded
    lip_y_offset = inner_depth / 2.0 + CRADLE_LIP_THICK / 2.0
    lips = []
    for sign in (1.0, -1.0):
        lip = bd.Pos(0, sign * lip_y_offset, CRADLE_FLOOR_H + CRADLE_LIP_H / 2.0) * bd.Box(
            lip_len_x, CRADLE_LIP_THICK, CRADLE_LIP_H
        )
        lip = lip.fillet(1.4, lip.edges().filter_by(bd.Axis.Z))
        lip = lip.fillet(
            1.2,
            lip.edges().filter_by_position(
                bd.Axis.Z, CRADLE_FLOOR_H + CRADLE_LIP_H - 0.1, CRADLE_FLOOR_H + CRADLE_LIP_H + 0.1
            ),
        )
        lips.append(lip)
    body = _ensure_positive_solid(body + lips[0] + lips[1], "cradle_lips")

    # 3. Cut straight double-flat anti-rotation socket + 45-deg roof + entry chamfer
    with bd.BuildPart() as sock_bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.Circle(bore_r)
            bd.Rectangle(bore_r * 2.0 + 4.0, bore_half_y * 2.0, mode=bd.Mode.INTERSECT)
        bd.extrude(amount=CRADLE_SOCKET_STRAIGHT_H)
    socket_straight = _ensure_positive_solid(sock_bp.part, "socket_straight")

    top_half_y = bridge_r * (bore_half_y / bore_r)
    with bd.BuildPart() as roof_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(CRADLE_SOCKET_STRAIGHT_H)):
            bd.Circle(bore_r)
            bd.Rectangle(bore_r * 2.0 + 4.0, bore_half_y * 2.0, mode=bd.Mode.INTERSECT)
        with bd.BuildSketch(bd.Plane.XY.offset(CRADLE_SOCKET_STRAIGHT_H + roof_rise)):
            bd.Circle(bridge_r)
            bd.Rectangle(bridge_r * 2.0 + 4.0, top_half_y * 2.0, mode=bd.Mode.INTERSECT)
        bd.loft(ruled=True)
    socket_roof = _ensure_positive_solid(roof_bp.part, "socket_roof")

    entry_cone = bd.Cone(
        bore_r + 1.0,
        bore_r,
        1.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    cradle = _ensure_positive_solid(
        body - [socket_straight, socket_roof, entry_cone], "cradle_final"
    )

    cradle.label = "cradle_top"
    cradle.material = _pla_material()
    cradle.color = "#2b303a"
    return cradle


@model
def base_pillar():
    return _build_base_pillar(BASE_DIAMETER)


@model
def adjust_collar():
    return _build_adjust_collar(THREAD_CLEARANCE, COLLAR_H)


@model
def cradle_top():
    return _build_cradle_top(CRADLE_INNER_DEPTH, CRADLE_WIDTH, SLIDE_CLEARANCE)


@model
def assembly():
    p = base_pillar().shape
    c = adjust_collar().shape
    t = cradle_top().shape

    collar_top_z = TARGET_HEIGHT - CRADLE_FLOOR_H
    collar_bot_z = collar_top_z - COLLAR_H

    c_placed = bd.Pos(0, 0, collar_bot_z) * c
    t_placed = bd.Pos(0, 0, collar_top_z) * t
    p.label = "base_pillar"
    c_placed.label = "adjust_collar"
    t_placed.label = "cradle_top"
    return bd.Compound(children=[p, c_placed, t_placed], label="odyssey_g9_support")


@model
def print_plate():
    """All 3 parts laid out flat on Z=0 ready for single-plate Bambu Lab A1 printing."""
    p = base_pillar().shape
    c = bd.Pos(68.0, 0, 0) * adjust_collar().shape
    t = bd.Pos(126.0, 0, 0) * cradle_top().shape
    p.label = "base_pillar"
    c.label = "adjust_collar"
    t.label = "cradle_top"
    return bd.Compound(children=[p, c, t], label="odyssey_g9_print_plate")


@model
def thread_test():
    """Quick ~15 min PLA test print: short threaded stub + matching 12 mm nut collar side by side."""
    stub_h = 24.0
    core = _revolve_xz_profile(
        [
            (0.0, 0.0),
            (16.0 - 0.8, 0.0),
            (16.0, 0.8),
            (16.0, 2.0),
            (THREAD_MAJOR_R, 3.0),
            (THREAD_MAJOR_R, 4.0),
            (THREAD_MINOR_R, 4.0 + THREAD_DEPTH),
            (THREAD_MINOR_R, stub_h - 1.5),
            (THREAD_MINOR_R - 1.0, stub_h),
            (0.0, stub_h),
        ]
    )
    stub = _build_external_thread_on_core(
        core, THREAD_MINOR_R, THREAD_MAJOR_R, PITCH, 4.0, 20.0
    )
    stub = _apply_double_flats(stub, FLAT_HALF_Y, 4.0, stub_h)
    stub.label = "test_stub"
    stub.material = _pla_material()
    stub.color = "#2b303a"

    nut = _build_adjust_collar(THREAD_CLEARANCE, height=12.0)
    nut = bd.Pos(44.0, 0, 0) * nut
    nut.label = "test_collar"
    return bd.Compound(children=[stub, nut], label="thread_test_plate")


if __name__ == "__main__":
    assembly()
    print_plate()
    thread_test()
