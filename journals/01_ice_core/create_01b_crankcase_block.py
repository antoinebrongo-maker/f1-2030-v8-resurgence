# -*- coding: utf-8 -*-
"""
F1 2030 V8 Power Unit (2.1L Twin-Turbo Hot-V)
Module: 01B_Crankcase_Block_TopOpt (ICE Core)
Target: Siemens NX 2412 (Python NXOpen, Millimeters)

Descrizione:
    Genera il basamento portante (Stressed Member) V8 90° 2.1L in 2 corpi solidi
    divisi sul piano asse albero motore (Z = 90,0 mm) in coordinate assolute FIA:
    - BODY 1 — UPPER_BLOCK_TOPOPT (Layer 24, AlSi10Mg/Scalmaloy DMLS):
        * Bancate V8 90° Closed-Deck fino a Deck = 168,0 mm (sfalsamento RH +20 mm)
        * 8 alesaggi Ø80,0 mm, 32 passaggi acqua closed-deck, 20 fori prigionieri testa
        * 5 paratie di banco Ø45,05 mm + 6 finestre di respirazione bay-to-bay
        * 4 camere manovella shrink-wrapped (R = 61,5 mm) + valle centrale Hot-V
        * Esoscheletro esterno a tralicci diagonali X-Truss a vista sui fianchi LH/RH
        * Paratia anteriore monoscocca (X = 0, 4 attacchi sup./lat.) + flangia cambio (X = 540)
        * Culla integrata con bracci triangolati DMLS sul fianco LH per MGU-K (Opzione A)
    - BODY 2 — LOWER_BEDPLATE_DRYSUMP (Layer 25, Lega Al-Li/Titanio):
        * Sotto-basamento strutturale carter secco (Z = 18..90 mm) con 4 camere R = 61,5 mm
        * 5 semicuscinetti di banco Ø45,05 mm + 10 colonne bulloni di banco
        * 4 bocche di aspirazione olio scavenge sul fianco destro basso (-Y)
        * 2 attacchi strutturali inferiori monoscocca (X = 0) + flangia cambio inferiore

Prerequisito in NX 2412:
    Aprire una nuova parte vuota in MILLIMETRI salvata come '01B_Crankcase_Block_TopOpt.prt'.
"""

import math
import traceback
import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities
import NXOpen.Layer


# ==============================================================================
# UTILITY & GEOMETRY HELPERS (Battle-tested on NX 2412)
# ==============================================================================

def log(session, message):
    lw = session.ListingWindow
    if not lw.IsOpen:
        lw.Open()
    lw.WriteFullline(str(message))


def get_unit(work_part, unit_name):
    if not unit_name:
        return NXOpen.Unit.Null
    return work_part.UnitCollection.FindObject(unit_name)


def set_or_create_expression(work_part, name, rhs, unit_name="MilliMeter"):
    unit = get_unit(work_part, unit_name)
    try:
        expr = work_part.Expressions.FindObject(name)
        work_part.Expressions.EditWithUnits(expr, unit, str(rhs))
        return expr
    except NXOpen.NXException:
        return work_part.Expressions.CreateWithUnits(f"{name}={rhs}", unit)


def style_bodies(session, bodies, layer, color, translucency=0):
    valid = [b for b in bodies if b is not None and isinstance(b, NXOpen.DisplayableObject)]
    if not valid:
        return
    disp_mod = session.DisplayManager.NewDisplayModification()
    disp_mod.ApplyToAllFaces = True
    disp_mod.ApplyToOwningParts = False
    disp_mod.NewLayer = layer
    disp_mod.NewColor = color
    disp_mod.NewTranslucency = translucency
    disp_mod.Apply(valid)
    disp_mod.Dispose()


def hide_objects(session, objs):
    valid = [o for o in objs if o is not None and isinstance(o, NXOpen.DisplayableObject)]
    if valid:
        session.DisplayManager.BlankObjects(valid)


def create_line_2pt(work_part, p1, p2):
    res = work_part.Curves.CreateLine(p1, p2)
    return res[0] if isinstance(res, tuple) else res


def make_single_curve_rule(work_part, curve):
    opts = work_part.ScRuleFactory.CreateRuleOptions()
    opts.SetSelectedFromInactive(False)
    try:
        for fn in (
            lambda: work_part.ScRuleFactory.CreateRuleCurveDumb([curve], opts),
            lambda: work_part.ScRuleFactory.CreateRuleBaseCurveDumb([curve], opts),
            lambda: work_part.ScRuleFactory.CreateRuleCurveDumb([curve]),
            lambda: work_part.ScRuleFactory.CreateRuleBaseCurveDumb([curve]),
        ):
            try:
                return fn()
            except TypeError:
                continue
        return work_part.ScRuleFactory.CreateRuleCurveDumb([curve], opts)
    finally:
        opts.Dispose()


def create_cyl(work_part, origin_xyz, dir_xyz, dia, height,
               bool_type=NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create,
               target_body=None, name=None):
    builder = work_part.Features.CreateCylinderBuilder(NXOpen.Features.Feature.Null)
    builder.Type = NXOpen.Features.CylinderBuilder.Types.AxisDiameterAndHeight
    builder.Origin = NXOpen.Point3d(float(origin_xyz[0]), float(origin_xyz[1]), float(origin_xyz[2]))
    builder.Direction = NXOpen.Vector3d(float(dir_xyz[0]), float(dir_xyz[1]), float(dir_xyz[2]))
    builder.Diameter.RightHandSide = f"{float(dia):.6f}" if isinstance(dia, (int, float)) else str(dia)
    builder.Height.RightHandSide = f"{float(height):.6f}" if isinstance(height, (int, float)) else str(height)

    builder.BooleanOption.Type = bool_type
    if target_body is not None and bool_type != NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create:
        builder.BooleanOption.SetTargetBodies([target_body])

    feat = builder.CommitFeature()
    if name:
        feat.SetName(name)
    builder.Destroy()

    bodies = list(feat.GetBodies())
    return bodies[0] if bodies else target_body


def extrude_polygon_3d(session, work_part, pts_xyz, dir_xyz, start_dist, end_dist,
                       bool_type=NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create,
                       target_body=None, name=None):
    """Crea una polilinea chiusa 3D da una lista di tuple (x,y,z), la estrude e nasconde le curve."""
    nx_pts = [NXOpen.Point3d(float(p[0]), float(p[1]), float(p[2])) for p in pts_xyz]
    n = len(nx_pts)
    curves = [create_line_2pt(work_part, nx_pts[i], nx_pts[(i + 1) % n]) for i in range(n)]

    section = work_part.Sections.CreateSection(0.001, 0.001, 0.05)
    section.SetAllowedEntityTypes(NXOpen.Section.AllowTypes.OnlyCurves)
    for c in curves:
        rule = make_single_curve_rule(work_part, c)
        section.AddToSection(
            [rule], c, NXOpen.NXObject.Null, NXOpen.NXObject.Null,
            NXOpen.Point3d(0.0, 0.0, 0.0), NXOpen.Section.Mode.Create, False
        )

    builder = work_part.Features.CreateExtrudeBuilder(NXOpen.Features.Feature.Null)
    builder.Section = section
    builder.Direction = work_part.Directions.CreateDirection(
        NXOpen.Point3d(0.0, 0.0, 0.0),
        NXOpen.Vector3d(float(dir_xyz[0]), float(dir_xyz[1]), float(dir_xyz[2])),
        NXOpen.SmartObject.UpdateOption.WithinModeling
    )
    builder.Limits.StartExtend.Value.RightHandSide = f"{float(start_dist):.6f}"
    builder.Limits.EndExtend.Value.RightHandSide = f"{float(end_dist):.6f}"

    builder.BooleanOperation.Type = bool_type
    if target_body is not None and bool_type != NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create:
        builder.BooleanOperation.SetTargetBodies([target_body])

    feat = builder.CommitFeature()
    if name:
        feat.SetName(name)
    builder.Destroy()

    hide_objects(session, curves)
    bodies = list(feat.GetBodies())
    return bodies[0] if bodies else target_body


# ==============================================================================
# 3D VECTOR HELPERS
# ==============================================================================

def v_add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def v_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def v_scale(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def v_dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def v_norm(a):
    L = math.sqrt(v_dot(a, a))
    return (a[0] / L, a[1] / L, a[2] / L)


def bank_pt(x, r, t, crank_z, u_bank, t_bank):
    """Converte coordinate locali bancata (x, r lungo asse cilindro, t trasversale) in (X,Y,Z) FIA."""
    base = (x, 0.0, crank_z)
    return v_add(base, v_add(v_scale(u_bank, r), v_scale(t_bank, t)))


def add_diagonal_strut(session, work_part, target_body, p1_xr, p2_xr, half_w,
                       t_start, t_end, crank_z, u_bank, t_bank, name):
    """
    Aggiunge una nervatura/puntone diagonale sul fianco esterno della bancata
    tra p1_xr=(x1, r1) e p2_xr=(x2, r2), estrusa lungo t_bank da t_start a t_end.
    """
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
    dx = p2_xr[0] - p1_xr[0]
    dr = p2_xr[1] - p1_xr[1]
    L = math.hypot(dx, dr)
    # Vettore perpendicolare nel piano (x, r)
    nx = -dr / L
    nr = +dx / L

    # Estende leggermente alle estremità di 3 mm per incastro perfetto nei longheroni
    ux, ur = dx / L, dr / L
    x1, r1 = p1_xr[0] - 3.0 * ux, p1_xr[1] - 3.0 * ur
    x2, r2 = p2_xr[0] + 3.0 * ux, p2_xr[1] + 3.0 * ur

    corners_xr = [
        (x1 + half_w * nx, r1 + half_w * nr),
        (x2 + half_w * nx, r2 + half_w * nr),
        (x2 - half_w * nx, r2 - half_w * nr),
        (x1 - half_w * nx, r1 - half_w * nr),
    ]
    pts_3d = [bank_pt(cx, cr, t_start, crank_z, u_bank, t_bank) for (cx, cr) in corners_xr]
    return extrude_polygon_3d(
        session, work_part, pts_3d, t_bank, 0.0, t_end - t_start,
        BOOL_UNITE, target_body, name
    )


# ==============================================================================
# BODY 1: UPPER CRANKCASE BLOCK (CLOSED-DECK + X-TRUSS TOPOPT + MGU-K CRADLE)
# ==============================================================================

def build_upper_crankcase_block(session, work_part, p):
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
    BOOL_SUB = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract

    zc = p["crank_z"]
    L_blk = p["block_len"]
    bore = p["bore"]
    pitch = p["pitch"]
    deck_h = p["deck_h"]
    bank_off = p["bank_offset"]
    x_cyl1_lh = p["x_cyl1_lh"]
    bay_r = p["bay_r"]
    bay_len = p["bay_len"]
    main_dia = p["main_dia"]

    half_v = math.radians(p["half_v"])
    s45, c45 = math.sin(half_v), math.cos(half_v)
    u_lh = (0.0, +s45, +c45)
    t_lh = (0.0, +c45, -s45)  # verso l'esterno-basso bancata LH (+Y)
    u_rh = (0.0, -s45, +c45)
    t_rh = (0.0, -c45, -s45)  # verso l'esterno-basso bancata RH (-Y)

    # 1. Spina dorsale inferiore del basamento superiore (Z = 90..150, X = 0..540)
    saddle_yz = [
        (0.0, -84.0, zc),
        (0.0, +84.0, zc),
        (0.0, +84.0, zc + 38.0),
        (0.0, +64.0, zc + 58.0),
        (0.0, -64.0, zc + 58.0),
        (0.0, -84.0, zc + 38.0),
    ]
    block = extrude_polygon_3d(
        session, work_part, saddle_yz, (1.0, 0.0, 0.0), 0.0, L_blk,
        BOOL_CREATE, None, "BLK_LOWER_SADDLE"
    )

    # 2. Due Bancate Closed-Deck V8 90° (r = 32..168 mm, larghezza ±56 mm)
    bank_half_w = 56.0
    for lbl, x_start, x_end, u_b, t_b in (
        ("LH", 50.0, 492.0, u_lh, t_lh),
        ("RH", 70.0, 512.0, u_rh, t_rh),
    ):
        pts_bank = [
            bank_pt(x_start, 32.0, -bank_half_w, zc, u_b, t_b),
            bank_pt(x_start, deck_h, -bank_half_w, zc, u_b, t_b),
            bank_pt(x_start, deck_h, +bank_half_w, zc, u_b, t_b),
            bank_pt(x_start, 32.0, +bank_half_w, zc, u_b, t_b),
        ]
        block = extrude_polygon_3d(
            session, work_part, pts_bank, (1.0, 0.0, 0.0), 0.0, x_end - x_start,
            BOOL_UNITE, block, f"BLK_BANK_{lbl}_CORE"
        )

    # 3. Paratia anteriore strutturale Monoscocca (X = 0..26 mm) + ponti di collegamento bancate
    front_yz = [
        (0.0, -84.0, zc),
        (0.0, +84.0, zc),
        (0.0, +138.0, zc + 54.0),
        (0.0, +156.0, zc + 128.0),
        (0.0, +94.0, zc + 162.0),
        (0.0, +46.0, zc + 92.0),
        (0.0, -46.0, zc + 92.0),
        (0.0, -94.0, zc + 162.0),
        (0.0, -156.0, zc + 128.0),
        (0.0, -138.0, zc + 54.0),
    ]
    block = extrude_polygon_3d(
        session, work_part, front_yz, (1.0, 0.0, 0.0), 0.0, 26.0,
        BOOL_UNITE, block, "BLK_FRONT_MONOCOQUE_BULKHEAD"
    )
    # Ponti strutturali tra paratia X=0 e faccia anteriore bancate
    for lbl, x_reach, u_b, t_b in (("LH", 56.0, u_lh, t_lh), ("RH", 76.0, u_rh, t_rh)):
        bridge_pts = [
            bank_pt(20.0, 48.0, +18.0, zc, u_b, t_b),
            bank_pt(20.0, 152.0, +18.0, zc, u_b, t_b),
            bank_pt(20.0, 152.0, +56.0, zc, u_b, t_b),
            bank_pt(20.0, 48.0, +56.0, zc, u_b, t_b),
        ]
        block = extrude_polygon_3d(
            session, work_part, bridge_pts, (1.0, 0.0, 0.0), 0.0, x_reach - 20.0,
            BOOL_UNITE, block, f"BLK_FRONT_BRIDGE_{lbl}"
        )

    # 4 Boccole strutturali Monoscocca superiori/laterali a X = 0
    front_mounts = [
        ("UPPER_LH", +126.0, zc + 136.0),
        ("UPPER_RH", -126.0, zc + 136.0),
        ("MID_LH", +108.0, zc + 44.0),
        ("MID_RH", -108.0, zc + 44.0),
    ]
    for m_lbl, my, mz in front_mounts:
        block = create_cyl(
            work_part, (0.0, my, mz), (1.0, 0.0, 0.0),
            34.0, 32.0, BOOL_UNITE, block, f"BLK_MONO_BOSS_{m_lbl}"
        )

    # 4. Flangia posteriore strutturale Campana Cambio (X = 514..540 mm)
    rear_yz = [
        (514.0, -88.0, zc),
        (514.0, +88.0, zc),
        (514.0, +154.0, zc + 64.0),
        (514.0, +160.0, zc + 128.0),
        (514.0, +96.0, zc + 162.0),
        (514.0, +48.0, zc + 96.0),
        (514.0, -48.0, zc + 96.0),
        (514.0, -96.0, zc + 162.0),
        (514.0, -160.0, zc + 128.0),
        (514.0, -154.0, zc + 64.0),
    ]
    block = extrude_polygon_3d(
        session, work_part, rear_yz, (1.0, 0.0, 0.0), 0.0, L_blk - 514.0,
        BOOL_UNITE, block, "BLK_REAR_GEARBOX_FLANGE"
    )
    # Ponti strutturali tra retro bancate e flangia cambio X=540
    for lbl, x_from, u_b, t_b in (("LH", 486.0, u_lh, t_lh), ("RH", 506.0, u_rh, t_rh)):
        bridge_pts = [
            bank_pt(x_from, 48.0, +18.0, zc, u_b, t_b),
            bank_pt(x_from, 152.0, +18.0, zc, u_b, t_b),
            bank_pt(x_from, 152.0, +56.0, zc, u_b, t_b),
            bank_pt(x_from, 48.0, +56.0, zc, u_b, t_b),
        ]
        block = extrude_polygon_3d(
            session, work_part, bridge_pts, (1.0, 0.0, 0.0), 0.0, 520.0 - x_from,
            BOOL_UNITE, block, f"BLK_REAR_BRIDGE_{lbl}"
        )

    rear_mounts = [
        ("TOP_LH", +126.0, zc + 136.0),
        ("TOP_RH", -126.0, zc + 136.0),
        ("MID_LH", +136.0, zc + 64.0),
        ("MID_RH", -136.0, zc + 64.0),
        ("LOW_LH", +82.0, zc + 18.0),
        ("LOW_RH", -82.0, zc + 18.0),
    ]
    for g_lbl, gy, gz in rear_mounts:
        block = create_cyl(
            work_part, (510.0, gy, gz), (1.0, 0.0, 0.0),
            28.0, 30.0, BOOL_UNITE, block, f"BLK_GBX_BOSS_{g_lbl}"
        )

    # 5. ESOSCHELETRO A TRALICCI DIAGONALI X-TRUSS (DMLS A VISTA SU ENTRAMBI I FIANCHI!)
    log(session, "   -> Generazione esoscheletro DMLS a tralicci diagonali X-Truss (LH & RH)...")
    t_in = bank_half_w - 5.0    # 51.0 mm (penetra 5 mm nella parete bancata)
    t_rail = bank_half_w + 8.5  # 64.5 mm (sporge 8.5 mm dal fianco)
    r_low, r_high = 58.0, 158.0

    for lbl, x_off, u_b, t_b in (
        ("LH", 0.0, u_lh, t_lh),
        ("RH", bank_off, u_rh, t_rh),
    ):
        x_nodes = [22.0] + [x_cyl1_lh + x_off - pitch / 2.0 + k * pitch for k in range(5)] + [518.0]
        # Longherone superiore (lungo il bordo deck) e longherone inferiore
        for rail_lbl, r_a, r_b in (("TOP", 154.0, 166.0), ("BOT", 50.0, 62.0)):
            rail_pts = [
                bank_pt(20.0, r_a, t_in, zc, u_b, t_b),
                bank_pt(20.0, r_b, t_in, zc, u_b, t_b),
                bank_pt(520.0, r_b, t_in, zc, u_b, t_b),
                bank_pt(520.0, r_a, t_in, zc, u_b, t_b),
            ]
            block = extrude_polygon_3d(
                session, work_part, rail_pts, t_b, 0.0, t_rail - t_in,
                BOOL_UNITE, block, f"BLK_TRUSS_{lbl}_RAIL_{rail_lbl}"
            )

        # Montanti verticali sulle paratie di banco + diagonali incrociate a X su ogni campata
        bay_nodes = [x_cyl1_lh + x_off - pitch / 2.0 + k * pitch for k in range(5)]
        for k, xn in enumerate(bay_nodes):
            post_pts = [
                bank_pt(xn - 4.5, r_low, t_in, zc, u_b, t_b),
                bank_pt(xn - 4.5, r_high, t_in, zc, u_b, t_b),
                bank_pt(xn + 4.5, r_high, t_in, zc, u_b, t_b),
                bank_pt(xn + 4.5, r_low, t_in, zc, u_b, t_b),
            ]
            block = extrude_polygon_3d(
                session, work_part, post_pts, t_b, 0.0, t_rail - t_in - 0.5,
                BOOL_UNITE, block, f"BLK_TRUSS_{lbl}_POST_{k + 1}"
            )

        # Campate diagonali a X (inclusi i raccordi verso monoscocca e cambio)
        full_bays = [(22.0, bay_nodes[0])] + [
            (bay_nodes[k], bay_nodes[k + 1]) for k in range(4)
        ] + [(bay_nodes[4], 518.0)]
        for b_idx, (xa, xb) in enumerate(full_bays):
            if xb - xa < 25.0:
                continue
            block = add_diagonal_strut(
                session, work_part, block, (xa, r_low), (xb, r_high), 4.2,
                t_in, t_rail, zc, u_b, t_b, f"BLK_TRUSS_{lbl}_DIAG_A_{b_idx + 1}"
            )
            block = add_diagonal_strut(
                session, work_part, block, (xa, r_high), (xb, r_low), 4.2,
                t_in, t_rail, zc, u_b, t_b, f"BLK_TRUSS_{lbl}_DIAG_B_{b_idx + 1}"
            )

    # 6. CULLA / BRACCI INTEGRATI SUPPORTO MGU-K (Fianco LH posteriore, Opzione A)
    log(session, "   -> Generazione culla strutturale DMLS MGU-K sul fianco LH...")
    mx, my, mz = p["mguk_x"], p["mguk_y"], p["mguk_z"]
    m_dia, m_len = p["mguk_dia"], p["mguk_len"]
    # Due bracci triangolati che partono dal fianco LH (Y = 95) fino al collare MGU-K (Y = 275)
    for arm_lbl, x_arm in (("FRONT", mx - m_len / 2.0 - 6.0), ("REAR", mx + m_len / 2.0 - 8.0)):
        arm_yz = [
            (x_arm, 95.0, zc + 24.0),
            (x_arm, 95.0, zc + 78.0),
            (x_arm, my - 58.0, mz + 66.0),
            (x_arm, my - 72.0, mz - 32.0),
        ]
        block = extrude_polygon_3d(
            session, work_part, arm_yz, (1.0, 0.0, 0.0), 0.0, 14.0,
            BOOL_UNITE, block, f"BLK_MGUK_ARM_{arm_lbl}"
        )
    # Collare anulare parziale attorno alla MGU-K (Ø198 OD, poi alesato Ø180.4)
    block = create_cyl(
        work_part, (mx - m_len / 2.0 - 6.0, my, mz), (1.0, 0.0, 0.0),
        m_dia + 18.0, 14.0, BOOL_UNITE, block, "BLK_MGUK_RING_FRONT"
    )
    block = create_cyl(
        work_part, (mx + m_len / 2.0 - 8.0, my, mz), (1.0, 0.0, 0.0),
        m_dia + 18.0, 14.0, BOOL_UNITE, block, "BLK_MGUK_RING_REAR"
    )
    # Traversa superiore di irrigidimento tra i due anelli MGU-K
    tie_yz = [
        (mx - m_len / 2.0 - 4.0, my - 78.0, mz + 44.0),
        (mx - m_len / 2.0 - 4.0, my - 52.0, mz + 78.0),
        (mx - m_len / 2.0 - 4.0, my - 40.0, mz + 68.0),
        (mx - m_len / 2.0 - 4.0, my - 66.0, mz + 34.0),
    ]
    block = extrude_polygon_3d(
        session, work_part, tie_yz, (1.0, 0.0, 0.0), 0.0, m_len + 8.0,
        BOOL_UNITE, block, "BLK_MGUK_CRADLE_SPINE"
    )
    # Alesatura sede MGU-K Ø180.4 mm
    block = create_cyl(
        work_part, (mx - m_len / 2.0 - 10.0, my, mz), (1.0, 0.0, 0.0),
        m_dia + 0.4, m_len + 20.0, BOOL_SUB, block, "BLK_MGUK_BORE"
    )

    # 7. LAVORAZIONI INTERNE: CAMERE MANOVELLA, BANCHI, FINESTRE BAY-TO-BAY, 8 CANNE, CLOSED-DECK
    log(session, "   -> Lavorazioni interne: 4 camere manovella, 5 banchi, 6 finestre bay-to-bay, 8 canne...")

    # Nota: le pareti interne t=-56 mm delle due bancate a ±45° e la sella inferiore (zc+58)
    # formano già naturalmente la valle Hot-V a 90° sigillata con 16 mm di parete piena sulle canne!

    # 4 Camere di manovella shrink-wrapped (R = 61.5 mm)
    throw_x = [x_cyl1_lh + bank_off / 2.0 + i * pitch for i in range(4)]
    for i, xt in enumerate(throw_x):
        block = create_cyl(
            work_part, (xt - bay_len / 2.0, 0.0, zc), (1.0, 0.0, 0.0),
            2.0 * bay_r, bay_len, BOOL_SUB, block, f"BLK_CRANK_BAY_{i + 1}"
        )

    # 5 Semicuscinetti di banco Ø45.05 mm + passaggio codolo anteriore Ø38 mm + vano volano Ø96 mm
    block = create_cyl(
        work_part, (22.0, 0.0, zc), (1.0, 0.0, 0.0),
        main_dia, 476.0, BOOL_SUB, block, "BLK_MAIN_BEARING_TUNNEL"
    )
    block = create_cyl(
        work_part, (-2.0, 0.0, zc), (1.0, 0.0, 0.0),
        38.0, 32.0, BOOL_SUB, block, "BLK_FRONT_SNOUT_PASS"
    )
    block = create_cyl(
        work_part, (492.0, 0.0, zc), (1.0, 0.0, 0.0),
        96.0, 52.0, BOOL_SUB, block, "BLK_REAR_FLYWHEEL_BORE"
    )

    # 6 Finestre di respirazione interne Bay-to-Bay sulle 3 paratie centrali (Main 2, 3, 4)
    for b_idx, xm in enumerate((175.5, 276.5, 377.5)):
        for s_lbl, ys in (("LH", +46.0), ("RH", -46.0)):
            block = create_cyl(
                work_part, (xm - 16.0, ys, zc + 18.0), (1.0, 0.0, 0.0),
                24.0, 32.0, BOOL_SUB, block, f"BLK_BREATHER_{b_idx + 2}_{s_lbl}"
            )

    # 8 Alesaggi Cilindri Ø80.0 mm + 32 Feritoie Acqua Closed-Deck + 20 Fori Prigionieri Testa
    for lbl, x_off, u_b, t_b in (
        ("LH", 0.0, u_lh, t_lh),
        ("RH", bank_off, u_rh, t_rh),
    ):
        for i in range(4):
            xc = x_cyl1_lh + x_off + i * pitch
            # Alesaggio cilindro Ø80.0 mm (da r=52 mm fino a oltre il deck)
            orig_bore = bank_pt(xc, 52.0, 0.0, zc, u_b, t_b)
            block = create_cyl(
                work_part, orig_bore, u_b, bore, deck_h - 48.0,
                BOOL_SUB, block, f"BLK_CYL_BORE_{lbl}_{i + 1}"
            )
            # 4 Passaggi acqua Closed-Deck attorno a ogni cilindro (raggio 48.5 mm dal centro canna)
            for p_idx, (dx_w, dt_w) in enumerate((
                (+34.0, +34.0), (+34.0, -34.0), (-34.0, +34.0), (-34.0, -34.0)
            )):
                orig_w = bank_pt(xc + dx_w, deck_h - 26.0, dt_w, zc, u_b, t_b)
                block = create_cyl(
                    work_part, orig_w, u_b, 8.5, 30.0,
                    BOOL_SUB, block, f"BLK_WATER_{lbl}_{i + 1}_{p_idx + 1}"
                )

        # 10 Fori prigionieri testa per bancata (5 esterni + 5 interni sulle paratie)
        for k in range(5):
            xs = x_cyl1_lh + x_off - pitch / 2.0 + k * pitch
            for side_s, ts in (("OUT", +45.0), ("IN", -45.0)):
                orig_s = bank_pt(xs, deck_h - 32.0, ts, zc, u_b, t_b)
                block = create_cyl(
                    work_part, orig_s, u_b, 9.5, 36.0,
                    BOOL_SUB, block, f"BLK_HEADSTUD_{lbl}_{k + 1}_{side_s}"
                )

    # Fori boccole Monoscocca (X=0) e Cambio (X=540)
    for m_lbl, my, mz in front_mounts:
        block = create_cyl(
            work_part, (-2.0, my, mz), (1.0, 0.0, 0.0),
            16.0, 38.0, BOOL_SUB, block, f"BLK_MONO_HOLE_{m_lbl}"
        )
    for g_lbl, gy, gz in rear_mounts:
        block = create_cyl(
            work_part, (506.0, gy, gz), (1.0, 0.0, 0.0),
            14.0, 38.0, BOOL_SUB, block, f"BLK_GBX_HOLE_{g_lbl}"
        )

    style_bodies(session, [block], layer=24, color=198, translucency=0)
    return block


# ==============================================================================
# BODY 2: LOWER STRUCTURAL BEDPLATE (CARTER SECCO + 4 SCAVENGE + 2 MONO MOUNTS)
# ==============================================================================

def build_lower_bedplate(session, work_part, p):
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
    BOOL_SUB = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract

    zc = p["crank_z"]
    L_blk = p["block_len"]
    pitch = p["pitch"]
    bank_off = p["bank_offset"]
    x_cyl1_lh = p["x_cyl1_lh"]
    bay_r = p["bay_r"]
    bay_len = p["bay_len"]
    main_dia = p["main_dia"]
    z_bot = 18.0  # 18 mm sopra Reference Plane FIA Z = 0

    # 1. Monolite inferiore rastremato (Z = 18..90, X = 0..540)
    bed_yz = [
        (0.0, -64.0, z_bot),
        (0.0, +64.0, z_bot),
        (0.0, +84.0, zc - 22.0),
        (0.0, +84.0, zc),
        (0.0, -84.0, zc),
        (0.0, -84.0, zc - 22.0),
    ]
    bed = extrude_polygon_3d(
        session, work_part, bed_yz, (1.0, 0.0, 0.0), 0.0, L_blk,
        BOOL_CREATE, None, "BED_MAIN_STRUCTURE"
    )

    # 2. 2 Boccole strutturali inferiori Monoscocca (X = 0) + 2 Cambio (X = 540)
    low_mounts_y = (+82.0, -82.0)
    low_mount_z = 44.0
    for idx, ym in enumerate(low_mounts_y):
        lbl = "LH" if ym > 0 else "RH"
        bed = create_cyl(
            work_part, (0.0, ym, low_mount_z), (1.0, 0.0, 0.0),
            32.0, 28.0, BOOL_UNITE, bed, f"BED_MONO_BOSS_LOW_{lbl}"
        )
        bed = create_cyl(
            work_part, (512.0, ym, low_mount_z), (1.0, 0.0, 0.0),
            28.0, 28.0, BOOL_UNITE, bed, f"BED_GBX_BOSS_LOW_{lbl}"
        )

    # 3. 10 Colonne esterne di serraggio supporti di banco (Main 1..5, LH & RH)
    main_centers = [74.5, 175.5, 276.5, 377.5, 478.5]
    for idx, xm in enumerate(main_centers):
        for s_lbl, ys in (("LH", +78.0), ("RH", -78.0)):
            bed = create_cyl(
                work_part, (xm, ys, z_bot + 6.0), (0.0, 0.0, 1.0),
                20.0, zc - (z_bot + 6.0), BOOL_UNITE, bed, f"BED_MAIN_CAP_BOSS_{idx + 1}_{s_lbl}"
            )

    # 4. 4 Bocche di pescaggio olio Scavenge sul fianco destro basso (-Y, lato pompe)
    throw_x = [x_cyl1_lh + bank_off / 2.0 + i * pitch for i in range(4)]
    for i, xt in enumerate(throw_x):
        bed = create_cyl(
            work_part, (xt, -50.0, 34.0), (0.0, -1.0, 0.0),
            24.0, 42.0, BOOL_UNITE, bed, f"BED_SCAVENGE_BOSS_{i + 1}"
        )

    # 5. Lavorazioni interne (4 camere manovella R=61.5, 5 semicuscinetti Ø45.05, scavenge, fori)
    for i, xt in enumerate(throw_x):
        bed = create_cyl(
            work_part, (xt - bay_len / 2.0, 0.0, zc), (1.0, 0.0, 0.0),
            2.0 * bay_r, bay_len, BOOL_SUB, bed, f"BED_CRANK_BAY_{i + 1}"
        )
        # Condotto aspirazione scavenge Ø15 mm fin dentro il fondo della camera manovella
        bed = create_cyl(
            work_part, (xt, -95.0, 34.0), (0.0, 1.0, 0.0),
            15.0, 75.0, BOOL_SUB, bed, f"BED_SCAVENGE_PORT_{i + 1}"
        )

    bed = create_cyl(
        work_part, (22.0, 0.0, zc), (1.0, 0.0, 0.0),
        main_dia, 476.0, BOOL_SUB, bed, "BED_MAIN_BEARING_TUNNEL"
    )
    bed = create_cyl(
        work_part, (-2.0, 0.0, zc), (1.0, 0.0, 0.0),
        38.0, 32.0, BOOL_SUB, bed, "BED_FRONT_SNOUT_PASS"
    )
    bed = create_cyl(
        work_part, (492.0, 0.0, zc), (1.0, 0.0, 0.0),
        96.0, 52.0, BOOL_SUB, bed, "BED_REAR_FLYWHEEL_BORE"
    )

    # Fori boccole Monoscocca inf. e Cambio inf. + 10 fori bulloni di banco dal basso
    for ym in low_mounts_y:
        lbl = "LH" if ym > 0 else "RH"
        bed = create_cyl(
            work_part, (-2.0, ym, low_mount_z), (1.0, 0.0, 0.0),
            16.0, 34.0, BOOL_SUB, bed, f"BED_MONO_HOLE_LOW_{lbl}"
        )
        bed = create_cyl(
            work_part, (508.0, ym, low_mount_z), (1.0, 0.0, 0.0),
            14.0, 36.0, BOOL_SUB, bed, f"BED_GBX_HOLE_LOW_{lbl}"
        )
    for idx, xm in enumerate(main_centers):
        for s_lbl, ys in (("LH", +78.0), ("RH", -78.0)):
            bed = create_cyl(
                work_part, (xm, ys, z_bot + 4.0), (0.0, 0.0, 1.0),
                10.5, zc - z_bot, BOOL_SUB, bed, f"BED_MAIN_BOLT_{idx + 1}_{s_lbl}"
            )

    style_bodies(session, [bed], layer=25, color=203, translucency=0)
    return bed


# ==============================================================================
# MAIN JOURNAL ENTRY POINT
# ==============================================================================

def main():
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    if work_part is None:
        log(session, "[ERRORE] Nessuna parte attiva. Crea una parte vuota in millimetri (01B_Crankcase_Block_TopOpt.prt).")
        return

    if work_part.PartUnits != NXOpen.BasePart.Units.Millimeters:
        log(session, "[ERRORE] La parte attiva non è in MILLIMETRI. Crea una parte in mm prima di eseguire lo script.")
        return

    mark_id = session.SetUndoMark(
        NXOpen.Session.MarkVisibility.Visible,
        "F1_2030_V8_Create_01B_Crankcase_Block_TopOpt"
    )

    log(session, "=== F1 2030 V8 Power Unit — Creazione 01B_Crankcase_Block_TopOpt ===")

    # 0. PULIZIA AUTOMATICA EVENTUALI FEATURE PRECEDENTI (BLK_* / BED_*)
    old_feats = [
        f for f in work_part.Features
        if getattr(f, "Name", "") and (f.Name.startswith("BLK_") or f.Name.startswith("BED_"))
    ]
    if old_feats:
        log(session, f"0/3 - Rimozione automatica {len(old_feats)} feature precedenti...")
        del_mark = session.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "Clean_Old_01B")
        session.UpdateManager.ClearErrorList()
        session.UpdateManager.AddObjectsToDeleteList(old_feats)
        session.UpdateManager.DoUpdate(del_mark)

    # 1. EXPRESSIONS PARAMETRICHE
    log(session, "1/3 - Creazione Expressions basamento e interfacce FIA...")
    set_or_create_expression(work_part, "ICE_Bore", "80.0", "MilliMeter")
    set_or_create_expression(work_part, "ICE_Pitch", "101.0", "MilliMeter")
    set_or_create_expression(work_part, "ICE_V_Angle", "90.0", "Degrees")
    set_or_create_expression(work_part, "ICE_Half_V", "ICE_V_Angle / 2", "Degrees")
    set_or_create_expression(work_part, "ICE_Deck_Height", "168.0", "MilliMeter")
    set_or_create_expression(work_part, "ICE_Bank_Offset", "20.0", "MilliMeter")
    set_or_create_expression(work_part, "Crank_Z", "90.0", "MilliMeter")
    set_or_create_expression(work_part, "X_Cyl1_LH", "115.0", "MilliMeter")
    set_or_create_expression(work_part, "Block_Length", "540.0", "MilliMeter")

    set_or_create_expression(work_part, "Crank_Main_Bore", "45.05", "MilliMeter")
    set_or_create_expression(work_part, "Crank_Bay_Inner_R", "61.5", "MilliMeter")
    set_or_create_expression(work_part, "Crank_Bay_Len", "77.0", "MilliMeter")

    set_or_create_expression(work_part, "MGUK_X", "455.0", "MilliMeter")
    set_or_create_expression(work_part, "MGUK_Y", "275.0", "MilliMeter")
    set_or_create_expression(work_part, "MGUK_Z", "145.0", "MilliMeter")
    set_or_create_expression(work_part, "MGUK_Dia", "180.0", "MilliMeter")
    set_or_create_expression(work_part, "MGUK_Len", "85.0", "MilliMeter")

    session.UpdateManager.DoUpdate(mark_id)

    def val(name):
        return work_part.Expressions.FindObject(name).Value

    params = {
        "bore": val("ICE_Bore"),
        "pitch": val("ICE_Pitch"),
        "half_v": val("ICE_Half_V"),
        "deck_h": val("ICE_Deck_Height"),
        "bank_offset": val("ICE_Bank_Offset"),
        "crank_z": val("Crank_Z"),
        "x_cyl1_lh": val("X_Cyl1_LH"),
        "block_len": val("Block_Length"),
        "main_dia": val("Crank_Main_Bore"),
        "bay_r": val("Crank_Bay_Inner_R"),
        "bay_len": val("Crank_Bay_Len"),
        "mguk_x": val("MGUK_X"),
        "mguk_y": val("MGUK_Y"),
        "mguk_z": val("MGUK_Z"),
        "mguk_dia": val("MGUK_Dia"),
        "mguk_len": val("MGUK_Len"),
    }

    # 2. BLOCCO SUPERIORE CLOSED-DECK + TRALICCI X-TRUSS + CULLA MGU-K (Layer 24)
    log(session, "2/3 - Costruzione Blocco Superiore Closed-Deck TopOpt (Layer 24)...")
    build_upper_crankcase_block(session, work_part, params)

    # 3. BEDPLATE INFERIORE CARTER SECCO (Layer 25)
    log(session, "3/3 - Costruzione Bedplate Inferiore Carter Secco (Layer 25)...")
    build_lower_bedplate(session, work_part, params)

    for lyr in (24, 25):
        work_part.Layers.SetState(lyr, NXOpen.Layer.State.Selectable)

    session.UpdateManager.DoUpdate(mark_id)
    work_part.ModelingViews.WorkView.Fit()

    log(session, "=== COMPLETATO: 01B_Crankcase_Block_TopOpt generato con successo! ===")
    log(session, "Layer 24: Blocco Superiore Closed-Deck X-Truss | Layer 25: Bedplate Inferiore Carter Secco")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        _s = NXOpen.Session.GetSession()
        _err = traceback.format_exc()
        log(_s, "[ERRORE NXOpen] Eccezione durante l'esecuzione:")
        log(_s, _err)
        try:
            NXOpen.UI.GetUI().NXMessageBox.Show(
                "Errore NXOpen 01B", NXOpen.NXMessageBox.DialogType.Error, _err
            )
        except Exception:
            pass
