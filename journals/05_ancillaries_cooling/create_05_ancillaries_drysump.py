# -*- coding: utf-8 -*-
"""
F1 2030 V8 Power Unit (2.1L Twin-Turbo Hot-V)
Module: 05_ANCILLARIES_COOLING_ASM + 06_STRUCTURAL_INTERFACES (05_Ancillaries_DrySump.prt)
Target: Siemens NX 2412 (Python NXOpen, Millimeters)

Descrizione:
    Completa al 100% tutti i 7 sotto-assiemi del progetto F1 2030 V8 Power Unit:
    - Layer 60 (Alluminio CNC Argento & Blu Motorsport) — Pompe Ausiliarie Fianco RH (-Y):
        * Treno Pompe Carter Secco 5-Stadi (4 stadi Scavenge + 1 Mandata Alta Pressione)
          collegato direttamente alle 4 bocche scavenge del Bedplate 01B (X=125..428)
        * 4 Manicotti aspirazione scavenge con fascette rapide Wiggins blu
        * Pompa Acqua Centrifuga CNC anteriore destra + collettore mandata liquido al blocco
    - Layer 61 (Carbonio, CNC Argento, Titanio & Blu AN-16) — Circuito Carter Secco F1:
        * Serbatoio Olio Verticale Conformale F1 ("Bell-Tank", X=-56, Y=0, Z=145..352 mm)
          con cupola superiore Separatore Centrifugo Aria/Olio (De-Aerator) CNC
        * 2 Tubazioni Olio rigide/intrecciate AN-16 G1-tangenti (Mandata & Ritorno) + raccordi blu
    - Layer 62 (Titanio Ti-6Al-4V Oro/Bronzo, color=36) — 06_Structural_Interfaces:
        * 6 Prigionieri Strutturali Monoscocca calibrati con dadi flangiati 12-punti (X = 0)
        * 8 Perno-Boccole Strutturali Flangia Campana Cambio (X = 540 mm)

Prerequisito in NX 2412:
    Aprire una nuova parte vuota in MILLIMETRI salvata come '05_Ancillaries_DrySump.prt'
    nella cartella 'Documenti\\V8_CAD'.
"""

import math
import traceback
import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities
import NXOpen.Layer


# ==============================================================================
# UTILITY & DETERMINISTIC ANALYTICAL BUILDERS (NX 2412)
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


def create_arc_3pt(work_part, p_start, p_mid, p_end):
    res = work_part.Curves.CreateArc(p_start, p_mid, p_end, False)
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


def make_body_rule(work_part, bodies):
    opts = work_part.ScRuleFactory.CreateRuleOptions()
    opts.SetSelectedFromInactive(False)
    try:
        for fn in (
            lambda: work_part.ScRuleFactory.CreateRuleBodyDumb(bodies, True, opts),
            lambda: work_part.ScRuleFactory.CreateRuleBodyDumb(bodies, True),
            lambda: work_part.ScRuleFactory.CreateRuleBodyDumb(bodies, opts),
            lambda: work_part.ScRuleFactory.CreateRuleBodyDumb(bodies),
        ):
            try:
                return fn()
            except TypeError:
                continue
        return work_part.ScRuleFactory.CreateRuleBodyDumb(bodies, True, opts)
    finally:
        opts.Dispose()


def boolean_body_op(work_part, target_body, tool_body, nx_feat_bool_type, name=None):
    try:
        builder = work_part.Features.CreateBooleanBuilderUsingCollector(NXOpen.Features.BooleanFeature.Null)
        builder.Type = nx_feat_bool_type
        builder.CopyTargets = False
        builder.CopyTools = False

        target_coll = work_part.ScCollectors.CreateCollector()
        target_coll.ReplaceRules([make_body_rule(work_part, [target_body])], False)
        builder.TargetBodyCollector = target_coll

        tool_coll = work_part.ScCollectors.CreateCollector()
        tool_coll.ReplaceRules([make_body_rule(work_part, [tool_body])], False)
        builder.ToolBodyCollector = tool_coll

        feat = builder.CommitFeature()
        if name:
            feat.SetName(name)
        builder.Destroy()
        return target_body
    except Exception:
        builder = work_part.Features.CreateBooleanBuilder(NXOpen.Features.BooleanFeature.Null)
        builder.Target = target_body
        builder.Tool = tool_body
        builder.Operation = nx_feat_bool_type
        feat = builder.CommitFeature()
        if name:
            feat.SetName(name)
        builder.Destroy()
        return target_body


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


def create_cone_frustum(session, work_part, origin_xyz, dir_xyz, base_dia, top_dia, height,
                        bool_type=NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create,
                        target_body=None, name=None):
    try:
        builder = work_part.Features.CreateConeBuilder(NXOpen.Features.Cone.Null)
    except Exception:
        builder = work_part.Features.CreateConeBuilder(None)
    builder.Type = NXOpen.Features.ConeBuilder.Types.DiametersAndHeight

    pt = work_part.Points.CreatePoint(
        NXOpen.Point3d(float(origin_xyz[0]), float(origin_xyz[1]), float(origin_xyz[2]))
    )
    vec = work_part.Directions.CreateDirection(
        NXOpen.Point3d(float(origin_xyz[0]), float(origin_xyz[1]), float(origin_xyz[2])),
        NXOpen.Vector3d(float(dir_xyz[0]), float(dir_xyz[1]), float(dir_xyz[2])),
        NXOpen.SmartObject.UpdateOption.WithinModeling
    )
    try:
        builder.Axis.Point = pt
        builder.Axis.Direction = vec
    except Exception:
        builder.Axis = work_part.Axes.CreateAxis(pt, vec, NXOpen.SmartObject.UpdateOption.WithinModeling)
    builder.BaseDiameter.RightHandSide = f"{float(base_dia):.6f}"
    builder.TopDiameter.RightHandSide = f"{float(top_dia):.6f}"
    builder.Height.RightHandSide = f"{float(height):.6f}"

    builder.BooleanOption.Type = bool_type
    if target_body is not None and bool_type != NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create:
        builder.BooleanOption.SetTargetBodies([target_body])

    feat = builder.CommitFeature()
    if name:
        feat.SetName(name)
    builder.Destroy()
    hide_objects(session, [pt])

    bodies = list(feat.GetBodies())
    return bodies[0] if bodies else target_body


# ==============================================================================
# 3D G1-TANGENT PIPE ROUTER
# ==============================================================================

def v_add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def v_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def v_scale(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def v_dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def v_len(a):
    return math.sqrt(v_dot(a, a))


def v_norm(a):
    L = v_len(a)
    return (a[0] / L, a[1] / L, a[2] / L)


def compute_g1_pipe_segments(waypoints, nominal_bend_r):
    m = len(waypoints)
    if m == 2:
        return [("LINE", waypoints[0], waypoints[1])]

    fillets = {}
    for k in range(1, m - 1):
        v1 = v_sub(waypoints[k], waypoints[k - 1])
        v2 = v_sub(waypoints[k + 1], waypoints[k])
        L1, L2 = v_len(v1), v_len(v2)
        d1, d2 = v_scale(v1, 1.0 / L1), v_scale(v2, 1.0 / L2)

        cos_phi = max(-0.9999, min(0.9999, v_dot(d1, d2)))
        phi = math.acos(cos_phi)
        if phi < math.radians(2.0):
            continue

        beta = 0.5 * phi
        tan_b = math.tan(beta)
        r_use = nominal_bend_r
        dt = r_use * tan_b
        dt_max = 0.42 * min(L1, L2)
        if dt > dt_max:
            dt = dt_max
            r_use = dt / tan_b

        t1 = v_sub(waypoints[k], v_scale(d1, dt))
        t2 = v_add(waypoints[k], v_scale(d2, dt))
        nb = v_norm(v_sub(d2, d1))
        mid_dist = r_use * (1.0 / math.cos(beta) - 1.0)
        mid = v_add(waypoints[k], v_scale(nb, mid_dist))
        fillets[k] = (t1, mid, t2)

    segs = []
    curr_pt = waypoints[0]
    for k in range(1, m - 1):
        if k in fillets:
            t1, mid, t2 = fillets[k]
            if v_len(v_sub(t1, curr_pt)) > 0.2:
                segs.append(("LINE", curr_pt, t1))
            segs.append(("ARC", t1, mid, t2))
            curr_pt = t2
        else:
            if v_len(v_sub(waypoints[k], curr_pt)) > 0.2:
                segs.append(("LINE", curr_pt, waypoints[k]))
            curr_pt = waypoints[k]

    if v_len(v_sub(waypoints[-1], curr_pt)) > 0.2:
        segs.append(("LINE", curr_pt, waypoints[-1]))
    return segs


def create_routed_line(session, work_part, waypoints, bend_r, outer_dia, name):
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    segs = compute_g1_pipe_segments(waypoints, bend_r)
    curves = []
    for kind, *pts in segs:
        if kind == "LINE":
            p_a, p_b = pts
            curves.append(create_line_2pt(work_part, NXOpen.Point3d(*p_a), NXOpen.Point3d(*p_b)))
        else:
            p_1, p_m, p_2 = pts
            curves.append(create_arc_3pt(
                work_part, NXOpen.Point3d(*p_1), NXOpen.Point3d(*p_m), NXOpen.Point3d(*p_2)
            ))

    try:
        builder = work_part.Features.CreateTubeBuilder(NXOpen.Features.Tube.Null)
    except Exception:
        builder = work_part.Features.CreateTubeBuilder(NXOpen.Features.Feature.Null)

    builder.Tolerance = 0.01
    builder.OuterDiameter.RightHandSide = f"{float(outer_dia):.6f}"
    builder.InnerDiameter.RightHandSide = "0.0"
    builder.PathSection.DistanceTolerance = 0.01
    builder.PathSection.ChainingTolerance = 0.0095
    try:
        builder.OutputOption = NXOpen.Features.TubeBuilder.Output.MultipleSegments
    except Exception:
        pass

    for c in curves:
        rule = make_single_curve_rule(work_part, c)
        builder.PathSection.AddToSection(
            [rule], c, NXOpen.NXObject.Null, NXOpen.NXObject.Null,
            NXOpen.Point3d(0.0, 0.0, 0.0), NXOpen.Section.Mode.Create, False
        )

    builder.BooleanOption.Type = BOOL_CREATE
    feat = builder.CommitFeature()
    if name:
        feat.SetName(name)
    builder.Destroy()
    hide_objects(session, curves)

    bodies = list(feat.GetBodies())
    if len(bodies) > 1:
        main_b = bodies[0]
        for extra_b in bodies[1:]:
            main_b = boolean_body_op(
                work_part, main_b, extra_b, NXOpen.Features.Feature.BooleanType.Unite
            )
        return main_b
    return bodies[0]


# ==============================================================================
# SUBSYSTEM BUILDERS (05_ANCILLARIES + 06_STRUCTURAL_INTERFACES)
# ==============================================================================

def build_rh_oil_and_water_pumps(session, work_part, p):
    """
    Layer 60:
    - Treno Pompe Olio Carter Secco 5-Stadi (Y = -126, Z = 46 mm) collegato alle 4 bocche scavenge 01B
    - Pompa Acqua Centrifuga CNC anteriore destra (Y = -126, Z = 96 mm)
    """
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite

    yp, zp = -126.0, 46.0
    throw_x = [p["x_cyl1_lh"] + p["bank_offset"] / 2.0 + i * p["pitch"] for i in range(4)]  # 125..428

    # 1. Albero/corpo modulare Treno Pompe Olio 5-Stadi (X = 72..452 mm)
    oil_p = create_cyl(
        work_part, (72.0, yp, zp), (1.0, 0.0, 0.0),
        40.0, 380.0, BOOL_CREATE, None, "ANC_OIL_PUMP_MAIN_SPINE"
    )
    # Stadio 0 anteriore: Pompa Mandata Alta Pressione (X = 74..108, Ø52 mm)
    oil_p = create_cyl(
        work_part, (74.0, yp, zp), (1.0, 0.0, 0.0),
        52.0, 34.0, BOOL_UNITE, oil_p, "ANC_OIL_HP_STAGE"
    )
    # 4 Stadi Scavenge CNC in corrispondenza delle 4 camere manovella + collettori verso 01B (Y=-92, Z=34)
    blue_sleeves = []
    for i, xt in enumerate(throw_x):
        oil_p = create_cyl(
            work_part, (xt - 18.0, yp, zp), (1.0, 0.0, 0.0),
            48.0, 36.0, BOOL_UNITE, oil_p, f"ANC_OIL_SCAV_STAGE_{i + 1}"
        )
        # Condotto aspirazione inclinato tra bocca bedplate (xt, -92, 34) e corpo pompa (xt, -126, 46)
        suct_vec = v_sub((xt, yp, zp), (xt, -88.0, 34.0))
        suct_dir = v_norm(suct_vec)
        oil_p = create_cyl(
            work_part, (xt, -88.0, 34.0), suct_dir,
            22.0, v_len(suct_vec), BOOL_UNITE, oil_p, f"ANC_OIL_SCAV_BRIDGE_{i + 1}"
        )
        # Manicotto rapido Wiggins Blu sull'innesto bocca scavenge bedplate
        slv = create_cyl(
            work_part, (xt, -96.0, 34.0), (0.0, 1.0, 0.0),
            28.0, 10.0, BOOL_CREATE, None, f"ANC_SCAV_WIGGINS_{i + 1}"
        )
        blue_sleeves.append(slv)

    # 4 Riser verticali + Collettore superiore ritorno olio scavenge unificato (Z = 82 mm, X = 100..436 mm)
    for i, xt in enumerate(throw_x):
        oil_p = create_cyl(
            work_part, (xt, yp, zp), (0.0, 0.0, 1.0),
            18.0, 38.0, BOOL_UNITE, oil_p, f"ANC_OIL_SCAV_RISER_{i + 1}"
        )
    oil_p = create_cyl(
        work_part, (100.0, yp, 82.0), (1.0, 0.0, 0.0),
        22.0, 336.0, BOOL_UNITE, oil_p, "ANC_OIL_SCAV_RETURN_RAIL"
    )

    # 2. Pompa Acqua Centrifuga CNC Anteriore Destra + Rinvio Comando (X = 32..66, Y = -126, Z = 96)
    wat_p = create_cyl(
        work_part, (32.0, yp, 96.0), (1.0, 0.0, 0.0),
        74.0, 34.0, BOOL_CREATE, None, "ANC_WATER_PUMP_VOLUTE"
    )
    # Scatola comando ingranaggi verticale tra pompa olio (Z=46) e pompa acqua (Z=96) + attacco blocco
    wat_p = create_cyl(
        work_part, (49.0, yp, zp), (0.0, 0.0, 1.0),
        30.0, 50.0, BOOL_UNITE, wat_p, "ANC_AUX_GEAR_DRIVE_TOWER"
    )
    wat_p = create_cyl(
        work_part, (49.0, yp, 96.0), (0.0, 1.0, 0.0),
        28.0, 52.0, BOOL_UNITE, wat_p, "ANC_WATER_BLOCK_FEED_PIPE"
    )
    w_slv = create_cyl(
        work_part, (49.0, -96.0, 96.0), (0.0, 1.0, 0.0),
        36.0, 10.0, BOOL_CREATE, None, "ANC_WATER_WIGGINS_COUPLER"
    )
    blue_sleeves.append(w_slv)

    style_bodies(session, [oil_p, wat_p], layer=60, color=49, translucency=0)
    style_bodies(session, blue_sleeves, layer=60, color=211, translucency=0)


def build_conformal_drysump_tank_and_lines(session, work_part, p):
    """
    Layer 61:
    - Serbatoio Olio Carter Secco Verticale F1 ("Bell-Tank") sopra il retro batteria (X=-56, Y=0, Z=145..352)
    - Cupola Separatore Centrifugo Aria/Olio (De-Aerator) CNC Argento
    - 2 Tubazioni Olio AN-16 G1-tangenti (Mandata & Ritorno) + Raccordi AN-16 Blu
    """
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite

    xt, yt = -62.0, 0.0
    # 1. Corpo inferiore conformale in Carbonio del Serbatoio Olio (Z = 145..305 mm, Ø108 mm -> X=-116..-8)
    tank = create_cyl(
        work_part, (xt, yt, 145.0), (0.0, 0.0, 1.0),
        108.0, 160.0, BOOL_CREATE, None, "ANC_DRYSUMP_CARBON_TANK"
    )
    # 2 Staffe di fissaggio strutturali sporgenti fino alla paratia X = 0 (zero tangenza cilindrica)
    for b_idx, zb in enumerate((185.0, 265.0)):
        tank = create_cyl(
            work_part, (xt, yt, zb), (1.0, 0.0, 0.0),
            62.0, 62.0, BOOL_UNITE, tank, f"ANC_DRYSUMP_BULKHEAD_MOUNT_{b_idx + 1}"
        )
    style_bodies(session, [tank], layer=61, color=201, translucency=0)

    # 2. Cupola superiore Separatore Centrifugo Aria/Olio CNC Argento (Z = 303..352 mm)
    sep = create_cone_frustum(
        session, work_part, (xt, yt, 303.0), (0.0, 0.0, 1.0),
        112.0, 56.0, 34.0, BOOL_CREATE, None, "ANC_DRYSUMP_SWIRL_DEAERATOR"
    )
    sep = create_cyl(
        work_part, (xt, yt, 333.0), (0.0, 0.0, 1.0),
        44.0, 19.0, BOOL_UNITE, sep, "ANC_DRYSUMP_BREATHER_CAP"
    )
    style_bodies(session, [sep], layer=61, color=49, translucency=0)

    # 3. Due Tubazioni Olio AN-16 G1-Tangenti (Ritorno Scavenge -> Top Swirl | Pescaggio Fondo -> HP Stage)
    wp_ret = [
        (105.0, -126.0, 82.0),
        (24.0, -148.0, 94.0),
        (xt, -148.0, 224.0),
        (xt, -108.0, 312.0),
        (xt, -42.0, 312.0),
    ]
    wp_sup = [
        (xt, -42.0, 162.0),
        (xt, -134.0, 162.0),
        (20.0, -134.0, 54.0),
        (88.0, -126.0, 46.0),
    ]
    ret_line = create_routed_line(session, work_part, wp_ret, 26.0, 18.0, "ANC_OIL_AN16_RETURN_LINE")
    sup_line = create_routed_line(session, work_part, wp_sup, 26.0, 18.0, "ANC_OIL_AN16_SUPPLY_LINE")
    style_bodies(session, [ret_line, sup_line], layer=61, color=203, translucency=0)

    # Raccordi AN-16 Blu Motorsport alle estremità sul serbatoio
    an_nuts = [
        create_cyl(work_part, (xt, -62.0, 312.0), (0.0, 1.0, 0.0), 25.0, 14.0, BOOL_CREATE, None, "ANC_AN16_NUT_TOP"),
        create_cyl(work_part, (xt, -62.0, 162.0), (0.0, 1.0, 0.0), 25.0, 14.0, BOOL_CREATE, None, "ANC_AN16_NUT_BOT"),
    ]
    style_bodies(session, an_nuts, layer=61, color=211, translucency=0)


def build_titanium_structural_interfaces(session, work_part, p):
    """
    Layer 62 (06_STRUCTURAL_INTERFACES — Titanio Ti-6Al-4V color=36):
    - 6 Prigionieri Strutturali Monoscocca calibrati con dadi flangiati (X = 0)
    - 8 Perno-Boccole Strutturali Flangia Campana Cambio (X = 540 mm)
    """
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite

    zc = p["crank_z"]  # 90.0 mm
    ti_studs = []

    # 1. 6 Prigionieri Strutturali Anteriore Monoscocca (X = 0.0 mm)
    mono_coords = [
        ("MONO_UP_LH", +126.0, zc + 136.0),
        ("MONO_UP_RH", -126.0, zc + 136.0),
        ("MONO_MID_LH", +108.0, zc + 44.0),
        ("MONO_MID_RH", -108.0, zc + 44.0),
        ("MONO_LOW_LH", +82.0, 44.0),
        ("MONO_LOW_RH", -82.0, 44.0),
    ]
    for lbl, my, mz in mono_coords:
        st = create_cyl(
            work_part, (-28.0, my, mz), (1.0, 0.0, 0.0),
            15.8, 62.0, BOOL_CREATE, None, f"STR_TI_STUD_{lbl}"
        )
        # Dado flangiato 12-punti lato monoscocca + boccola spallamento X = -6..0
        st = create_cyl(
            work_part, (-14.0, my, mz), (1.0, 0.0, 0.0),
            26.0, 14.0, BOOL_UNITE, st, f"STR_TI_COLLAR_{lbl}"
        )
        ti_studs.append(st)

    # 2. 8 Perno-Boccole Strutturali Posteriori Campana Cambio (X = 540.0 mm)
    gbx_coords = [
        ("GBX_TOP_LH", +126.0, zc + 136.0, True),
        ("GBX_TOP_RH", -126.0, zc + 136.0, True),
        ("GBX_MID_LH", +136.0, zc + 64.0, True),
        ("GBX_MID_RH", -136.0, zc + 64.0, True),
        ("GBX_IN_LH", +82.0, zc + 18.0, False),  # a filo X=540 per non toccare ERS_GEAR!
        ("GBX_IN_RH", -82.0, zc + 18.0, True),
        ("GBX_LOW_LH", +82.0, 44.0, True),
        ("GBX_LOW_RH", -82.0, 44.0, True),
    ]
    for lbl, gy, gz, protrude_rear in gbx_coords:
        len_s = 50.0 if protrude_rear else 30.0
        st = create_cyl(
            work_part, (510.0, gy, gz), (1.0, 0.0, 0.0),
            13.8, len_s, BOOL_CREATE, None, f"STR_TI_BOLT_{lbl}"
        )
        if protrude_rear:
            st = create_cyl(
                work_part, (540.0, gy, gz), (1.0, 0.0, 0.0),
                22.0, 10.0, BOOL_UNITE, st, f"STR_TI_NUT_{lbl}"
            )
        ti_studs.append(st)

    style_bodies(session, ti_studs, layer=62, color=36, translucency=0)


# ==============================================================================
# MAIN JOURNAL ENTRY POINT
# ==============================================================================

def main():
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    if work_part is None:
        log(session, "[ERRORE] Crea una parte vuota in millimetri (05_Ancillaries_DrySump.prt).")
        return

    if work_part.PartUnits != NXOpen.BasePart.Units.Millimeters:
        log(session, "[ERRORE] La parte attiva non è in MILLIMETRI.")
        return

    mark_id = session.SetUndoMark(
        NXOpen.Session.MarkVisibility.Visible,
        "F1_2030_V8_Create_05_Ancillaries_DrySump"
    )

    log(session, "=== F1 2030 V8 Power Unit — Creazione 05_Ancillaries_DrySump (+ 06_Interfaces) ===")

    # 0. PULIZIA AUTOMATICA EVENTUALI FEATURE PRECEDENTI
    old_feats = [
        f for f in work_part.Features
        if not isinstance(f, NXOpen.Features.DatumCsys)
    ]
    if old_feats:
        log(session, f"0/4 - Rimozione automatica {len(old_feats)} feature precedenti...")
        del_mark = session.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "Clean_Old_05")
        session.UpdateManager.ClearErrorList()
        session.UpdateManager.AddObjectsToDeleteList(old_feats)
        session.UpdateManager.DoUpdate(del_mark)

    # 1. EXPRESSIONS PARAMETRICHE
    log(session, "1/4 - Creazione Expressions Ausiliari Carter Secco & Interfacce FIA...")
    set_or_create_expression(work_part, "ICE_Pitch", "101.0", "MilliMeter")
    set_or_create_expression(work_part, "ICE_Bank_Offset", "20.0", "MilliMeter")
    set_or_create_expression(work_part, "Crank_Z", "90.0", "MilliMeter")
    set_or_create_expression(work_part, "X_Cyl1_LH", "115.0", "MilliMeter")

    session.UpdateManager.DoUpdate(mark_id)

    def val(name):
        return work_part.Expressions.FindObject(name).Value

    params = {
        "pitch": val("ICE_Pitch"),
        "bank_offset": val("ICE_Bank_Offset"),
        "crank_z": val("Crank_Z"),
        "x_cyl1_lh": val("X_Cyl1_LH"),
    }

    # 2. TRENO POMPE OLIO 5-STADI + POMPA ACQUA CENTRIFUGA (Layer 60)
    log(session, "2/4 - Costruzione Treno Pompe Carter Secco 5-Stadi + Pompa Acqua RH (Layer 60)...")
    build_rh_oil_and_water_pumps(session, work_part, params)

    # 3. SERBATOIO OLIO VERTICALE F1 + SEPARATORE CENTRIFUGO + LINEE AN-16 (Layer 61)
    log(session, "3/4 - Costruzione Serbatoio Olio Carter Secco F1 + Tubazioni AN-16 (Layer 61)...")
    build_conformal_drysump_tank_and_lines(session, work_part, params)

    # 4. KIT 14 PRIGIONIERI STRUTTURALI IN TITANIO (06_STRUCTURAL_INTERFACES, Layer 62)
    log(session, "4/4 - Costruzione 14 Prigionieri Strutturali FIA in Titanio (Layer 62)...")
    build_titanium_structural_interfaces(session, work_part, params)

    for lyr in (60, 61, 62):
        work_part.Layers.SetState(lyr, NXOpen.Layer.State.Selectable)

    session.UpdateManager.DoUpdate(mark_id)
    work_part.ModelingViews.WorkView.Fit()

    log(session, "=== COMPLETATO: 05_Ancillaries_DrySump (+ 06_Interfaces) generato al 100%! ===")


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
                "Errore NXOpen 05", NXOpen.NXMessageBox.DialogType.Error, _err
            )
        except Exception:
            pass
