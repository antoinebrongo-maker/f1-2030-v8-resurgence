# -*- coding: utf-8 -*-
"""
F1 2030 V8 Power Unit (2.1L Twin-Turbo Hot-V)
Module: 02_INTAKE_PLENUM_ASM (02_Intake_Plenum_ChargeCooler.prt)
Target: Siemens NX 2412 (Python NXOpen, Millimeters)

Descrizione:
    Genera l'intero sistema di Aspirazione Sovralimentata e Raffreddamento Aria
    (Twin-Plenum Shrink-Wrapped Hot-V) lasciando 100% scoperta la valle Hot-V:
    - Layer 40 (Fibra di Carbonio Antracite, color=201) — 2x Plenum Laterali a Goccia:
        * Camere aerodinamiche laterali a siluro (|Y| = 248 mm, Z = 286 mm)
        * 16 Condotti individuali curvi cavi (2 per cilindro = 1 per valvola aspirazione!)
        * 8 Flange CNC Dog-Bone a filo sulle bocche esterne di 01C (passaggio sopra MGU-K!)
    - Layer 41 (Alluminio CNC Argento, color=49) — 2x Intercooler Aria-Acqua (W2A):
        * Scambiatori conformali nervati CNC montati direttamente sopra i plenum
    - Layer 42 (Titanio & Blu Motorsport, color=203/211) — Tubi Boost & Raccordi:
        * 2 Tubi Boost G1-tangenti cavi (Ø44/Ø38 mm) dalle mandate dei 2 compressori (03)
        * 4 Collari rapidi Wiggins blu anodizzato + 4 Raccordi acqua AN-12 blu
    - Layer 43 (Carbonio & Blu, spegnibile con Ctrl+L!) — Airbox Y-Snorkel Roll-Hoop:
        * Presa dinamica Ram-Air superiore F1 (X = 42, Z = 444 mm) sdoppiata a Y
          verso le 2 bocche compressori (spegni Layer 43 per vedere giranti/ogive nude!)

Prerequisito in NX 2412:
    Aprire una nuova parte vuota in MILLIMETRI salvata come
    '02_Intake_Plenum_ChargeCooler.prt' nella cartella 'Documenti\\V8_CAD'.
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


def create_sphere_3d(session, work_part, center_xyz, dia,
                     bool_type=NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create,
                     target_body=None, name=None):
    try:
        sb = work_part.Features.CreateSphereBuilder(NXOpen.Features.Sphere.Null)
    except Exception:
        sb = work_part.Features.CreateSphereBuilder(None)
    try:
        sb.Type = NXOpen.Features.SphereBuilder.Types.CenterPointAndDiameter
    except Exception:
        pass
    pt = work_part.Points.CreatePoint(
        NXOpen.Point3d(float(center_xyz[0]), float(center_xyz[1]), float(center_xyz[2]))
    )
    sb.CenterPoint = pt
    sb.Diameter.RightHandSide = f"{float(dia):.6f}"
    sb.BooleanOption.Type = bool_type
    if target_body is not None and bool_type != NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create:
        sb.BooleanOption.SetTargetBodies([target_body])
    feat = sb.CommitFeature()
    if name:
        feat.SetName(name)
    sb.Destroy()
    hide_objects(session, [pt])
    bodies = list(feat.GetBodies())
    return bodies[0] if bodies else target_body


# ==============================================================================
# 3D G1-TANGENT PIPE ROUTER (Validated on NX 2412)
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


def build_single_solid_tube(session, work_part, segs, outer_dia, name):
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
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


def create_routed_tube(session, work_part, waypoints, bend_r, outer_dia, inner_dia=0.0,
                       bool_type=NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create,
                       target_body=None, name=None):
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite

    segs = compute_g1_pipe_segments(waypoints, bend_r)
    tube_body = build_single_solid_tube(session, work_part, segs, outer_dia, name)

    if inner_dia and float(inner_dia) > 0.1:
        wp_core = list(waypoints)
        d_start = v_norm(v_sub(wp_core[1], wp_core[0]))
        d_end = v_norm(v_sub(wp_core[-1], wp_core[-2]))
        wp_core[0] = v_sub(wp_core[0], v_scale(d_start, 2.0))
        wp_core[-1] = v_add(wp_core[-1], v_scale(d_end, 2.0))
        core_segs = compute_g1_pipe_segments(wp_core, bend_r)
        core_body = build_single_solid_tube(
            session, work_part, core_segs, inner_dia, f"{name}_CORE" if name else "TUBE_CORE"
        )
        tube_body = boolean_body_op(
            work_part, tube_body, core_body, NXOpen.Features.Feature.BooleanType.Subtract,
            f"{name}_HOLLOW" if name else None
        )

    if target_body is not None and bool_type != BOOL_CREATE:
        nx_op = (
            NXOpen.Features.Feature.BooleanType.Unite
            if bool_type == BOOL_UNITE
            else NXOpen.Features.Feature.BooleanType.Subtract
        )
        return boolean_body_op(work_part, target_body, tube_body, nx_op, f"{name}_BOOL" if name else None)

    return tube_body


def bank_pt(x, r, t, crank_z, u_bank, t_bank):
    base = (x, 0.0, crank_z)
    return v_add(base, v_add(v_scale(u_bank, r), v_scale(t_bank, t)))


# ==============================================================================
# SUBSYSTEM BUILDERS (02_INTAKE_PLENUM_CHARGECOOLER)
# ==============================================================================

def build_bank_intake_and_intercooler(session, work_part, lbl, s_sign, x_off, u_b, t_b, p):
    """
    Costruisce per una bancata (LH: s_sign=+1, RH: s_sign=-1):
    - Layer 40 (color=201): Plenum Laterale a Goccia in Carbonio + 8 Condotti Curvi Cavi + 4 Flange CNC
    - Layer 41 (color=49):  Intercooler Aria-Acqua (W2A) Conformale CNC nervato
    - Layer 42 (color=203/211): Tubo Boost G1-tangente + 2 Collari Wiggins Blu + 2 Raccordi Acqua AN-12 Blu
    """
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
    BOOL_SUB = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract

    zc = p["crank_z"]
    deck_r = p["deck_h"]
    pitch = p["pitch"]
    x_cyls = [p["x_cyl1_lh"] + x_off + i * pitch for i in range(4)]

    y_pl = s_sign * p["plenum_y"]    # ±248.0 mm
    z_pl = p["plenum_z"]             # 286.0 mm
    z_ic = p["ic_z"]                 # 344.0 mm
    t_in_neg = v_scale(t_b, -1.0)

    x_pl_start = x_cyls[0] - 32.0
    x_pl_end = x_cyls[3] + 32.0
    x_necks = [x_cyls[0] + 0.5 * pitch, x_cyls[1] + 0.5 * pitch, x_cyls[2] + 0.5 * pitch]

    # --------------------------------------------------------------------------
    # 1. PLENUM LATERALE AERODINAMICO IN CARBONIO + 8 CONDOTTI CURVI (Layer 40)
    # --------------------------------------------------------------------------
    plenum = create_cyl(
        work_part, (x_pl_start, y_pl, z_pl), (1.0, 0.0, 0.0),
        62.0, x_pl_end - x_pl_start, BOOL_CREATE, None, f"INT_{lbl}_PLENUM_BARREL"
    )
    # Ogiva anteriore e cono di coda aerodinamico a goccia
    plenum = create_cone_frustum(
        session, work_part, (x_pl_start + 2.0, y_pl, z_pl), (-1.0, 0.0, 0.0),
        62.0, 16.0, 32.0, BOOL_UNITE, plenum, f"INT_{lbl}_PLENUM_NOSE_CONE"
    )
    plenum = create_sphere_3d(
        session, work_part, (x_pl_start - 30.0, y_pl, z_pl), 16.0,
        BOOL_UNITE, plenum, f"INT_{lbl}_PLENUM_NOSE_TIP"
    )
    plenum = create_cone_frustum(
        session, work_part, (x_pl_end - 2.0, y_pl, z_pl), (1.0, 0.0, 0.0),
        62.0, 16.0, 36.0, BOOL_UNITE, plenum, f"INT_{lbl}_PLENUM_TAIL_CONE"
    )
    plenum = create_sphere_3d(
        session, work_part, (x_pl_end + 34.0, y_pl, z_pl), 16.0,
        BOOL_UNITE, plenum, f"INT_{lbl}_PLENUM_TAIL_TIP"
    )

    # 3 Colli superiori di passaggio aria fredda dall'Intercooler W2A al Plenum (Z = 286..320)
    for k, xn in enumerate(x_necks):
        plenum = create_cyl(
            work_part, (xn, y_pl, z_pl), (0.0, 0.0, 1.0),
            48.0, 34.0, BOOL_UNITE, plenum, f"INT_{lbl}_PLENUM_IC_NECK_{k + 1}"
        )

    # 8 Condotti individuali curvi (2 per cilindro a xc ± 16.5 mm) + 4 Flange Dog-Bone su t = +70.0 mm
    r_port = deck_r + 25.0  # 193.0 mm (centro esatto port aspirazione su 01C!)
    runner_paths = []

    for i, xc in enumerate(x_cyls):
        for v_idx, dx_v in enumerate((-16.5, +16.5)):
            xr = xc + dx_v
            p0 = bank_pt(xr, r_port, +70.0, zc, u_b, t_b)
            wp = [
                p0,
                (xr, s_sign * 220.0, 210.0),
                (xr, y_pl, z_pl),
            ]
            runner_paths.append(wp)

            wp_ext = list(wp)
            d0 = v_norm(v_sub(wp_ext[1], wp_ext[0]))
            wp_ext[0] = v_sub(wp_ext[0], v_scale(d0, 4.0))
            plenum = create_routed_tube(
                session, work_part, wp_ext, 36.0, 28.0, 0.0,
                BOOL_UNITE, plenum, f"INT_{lbl}_RUNNER_OUT_{i + 1}_{v_idx + 1}"
            )

        # Flangia CNC Dog-Bone sdoppiata (100% CylinderBuilder lungo +t_b: t = +70.0..+77.0 mm)
        for hub_lbl, dx_h, dia_h in (
            ("L_PORT", -16.5, 34.0),
            ("MID_WEB", 0.0, 32.0),
            ("R_PORT", +16.5, 34.0),
            ("L_BRIDGE", -26.0, 22.0),
            ("R_BRIDGE", +26.0, 22.0),
            ("L_EAR", -34.0, 16.0),
            ("R_EAR", +34.0, 16.0),
        ):
            plenum = create_cyl(
                work_part, bank_pt(xc + dx_h, r_port, +70.0, zc, u_b, t_b), t_b,
                dia_h, 7.0, BOOL_UNITE, plenum, f"INT_{lbl}_FLG_{i + 1}_{hub_lbl}"
            )

        # Spianatura CNC posteriore a filo su t = +70.0 mm (verso -t_b)
        plenum = create_cyl(
            work_part, bank_pt(xc, r_port, +70.0, zc, u_b, t_b), t_in_neg,
            96.0, 16.0, BOOL_SUB, plenum, f"INT_{lbl}_FLG_FACE_MILL_{i + 1}"
        )

    # Svuotamento interno Plenum (strettamente dentro il cilindro Ø62 -> parete uniforme 4 mm!)
    plenum = create_cyl(
        work_part, (x_pl_start + 4.0, y_pl, z_pl), (1.0, 0.0, 0.0),
        54.0, (x_pl_end - x_pl_start) - 8.0, BOOL_SUB, plenum, f"INT_{lbl}_PLENUM_CAVITY"
    )
    for k, xn in enumerate(x_necks):
        plenum = create_cyl(
            work_part, (xn, y_pl, z_pl - 4.0), (0.0, 0.0, 1.0),
            40.0, 42.0, BOOL_SUB, plenum, f"INT_{lbl}_PLENUM_NECK_BORE_{k + 1}"
        )
    for idx, wp in enumerate(runner_paths):
        wp_in = list(wp)
        d0 = v_norm(v_sub(wp_in[1], wp_in[0]))
        wp_in[0] = v_sub(wp_in[0], v_scale(d0, 10.0))
        plenum = create_routed_tube(
            session, work_part, wp_in, 36.0, 23.5, 0.0,
            BOOL_SUB, plenum, f"INT_{lbl}_RUNNER_CORE_{idx + 1}"
        )
    for i, xc in enumerate(x_cyls):
        for e_idx, dx_e in enumerate((-34.0, +34.0)):
            plenum = create_cyl(
                work_part, bank_pt(xc + dx_e, r_port, +68.0, zc, u_b, t_b), t_b,
                6.5, 13.0, BOOL_SUB, plenum, f"INT_{lbl}_FLG_BOLT_{i + 1}_{e_idx + 1}"
            )

    style_bodies(session, [plenum], layer=40, color=201, translucency=0)

    # --------------------------------------------------------------------------
    # 2. INTERCOOLER ARIA-ACQUA CONFORMALE CNC (Layer 41, color=49)
    # --------------------------------------------------------------------------
    x_ic_start = x_cyls[0] + 8.0
    x_ic_end = x_cyls[3] - 8.0
    ic_len = x_ic_end - x_ic_start

    ic = create_cyl(
        work_part, (x_ic_start, y_pl, z_ic), (1.0, 0.0, 0.0),
        68.0, ic_len, BOOL_CREATE, None, f"INT_{lbl}_W2A_CORE_BARREL"
    )
    # Vaschette coniche CNC anteriore e posteriore
    ic = create_cone_frustum(
        session, work_part, (x_ic_start + 2.0, y_pl, z_ic), (-1.0, 0.0, 0.0),
        68.0, 34.0, 20.0, BOOL_UNITE, ic, f"INT_{lbl}_W2A_TANK_FRONT"
    )
    ic = create_cone_frustum(
        session, work_part, (x_ic_end - 2.0, y_pl, z_ic), (1.0, 0.0, 0.0),
        68.0, 34.0, 20.0, BOOL_UNITE, ic, f"INT_{lbl}_W2A_TANK_REAR"
    )
    # 7 Costole anulari esterne di irrigidimento/raffreddamento CNC
    for r_idx in range(7):
        xr_fin = x_ic_start + 16.0 + r_idx * ((ic_len - 36.0) / 6.0)
        ic = create_cyl(
            work_part, (xr_fin, y_pl, z_ic), (1.0, 0.0, 0.0),
            74.0, 4.5, BOOL_UNITE, ic, f"INT_{lbl}_W2A_FIN_RING_{r_idx + 1}"
        )
    # 3 Colli inferiori accoppiati al Plenum (Z = 320..344) + Bocca superiore ingresso Boost (X = 336)
    for k, xn in enumerate(x_necks):
        ic = create_cyl(
            work_part, (xn, y_pl, 320.0), (0.0, 0.0, 1.0),
            50.0, 24.0, BOOL_UNITE, ic, f"INT_{lbl}_W2A_OUT_NECK_{k + 1}"
        )
    x_comp = p["turbo_comp_x"]  # 336.0 mm
    ic = create_cyl(
        work_part, (x_comp, y_pl, z_ic), (0.0, 0.0, 1.0),
        48.0, 34.0, BOOL_UNITE, ic, f"INT_{lbl}_W2A_BOOST_INLET_BOSS"
    )
    # Svuotamento camera scambiatore + passaggi aria
    ic = create_cyl(
        work_part, (x_ic_start + 4.0, y_pl, z_ic), (1.0, 0.0, 0.0),
        56.0, ic_len - 8.0, BOOL_SUB, ic, f"INT_{lbl}_W2A_CAVITY"
    )
    for k, xn in enumerate(x_necks):
        ic = create_cyl(
            work_part, (xn, y_pl, 316.0), (0.0, 0.0, 1.0),
            40.0, 30.0, BOOL_SUB, ic, f"INT_{lbl}_W2A_OUT_BORE_{k + 1}"
        )
    ic = create_cyl(
        work_part, (x_comp, y_pl, z_ic - 4.0), (0.0, 0.0, 1.0),
        38.0, 42.0, BOOL_SUB, ic, f"INT_{lbl}_W2A_BOOST_INLET_BORE"
    )

    style_bodies(session, [ic], layer=41, color=49, translucency=0)

    # --------------------------------------------------------------------------
    # 3. TUBO BOOST G1-TANGENTE + COLLARI WIGGINS BLU + RACCORDI ACQUA (Layer 42)
    # --------------------------------------------------------------------------
    # Coordinate esatte uscita mandata compressore da 03_Turbo_Exhaust_HotV:
    out_dir = v_norm((0.0, s_sign * 0.82, 0.57))
    comp_tip = v_add((x_comp, s_sign * (72.0 + 22.0), 368.0 + 18.0), v_scale(out_dir, 62.0))
    p_boost_0 = v_sub(comp_tip, v_scale(out_dir, 4.0))
    p_boost_1 = v_add(comp_tip, v_scale(out_dir, 44.0))

    wp_boost = [
        p_boost_0,
        p_boost_1,
        (x_comp, y_pl, 432.0),
        (x_comp, y_pl, 372.0),
    ]
    boost_pipe = create_routed_tube(
        session, work_part, wp_boost, 34.0, 44.0, 38.0,
        BOOL_CREATE, None, f"INT_{lbl}_BOOST_CHARGE_PIPE"
    )
    style_bodies(session, [boost_pipe], layer=42, color=203, translucency=0)

    # 2 Fascette rapide Wiggins Blu Motorsport + 2 Raccordi Acqua AN-12 Blu
    blue_fittings = []
    wig_1 = create_cyl(
        work_part, v_sub(comp_tip, v_scale(out_dir, 6.0)), out_dir,
        52.0, 12.0, BOOL_CREATE, None, f"INT_{lbl}_WIGGINS_COMP_CLAMP"
    )
    wig_1 = create_cyl(
        work_part, v_sub(comp_tip, v_scale(out_dir, 8.0)), out_dir,
        44.2, 16.0, BOOL_SUB, wig_1
    )
    wig_2 = create_cyl(
        work_part, (x_comp, y_pl, 370.0), (0.0, 0.0, 1.0),
        52.0, 11.0, BOOL_CREATE, None, f"INT_{lbl}_WIGGINS_IC_CLAMP"
    )
    wig_2 = create_cyl(
        work_part, (x_comp, y_pl, 368.0), (0.0, 0.0, 1.0),
        44.2, 15.0, BOOL_SUB, wig_2
    )
    an_front = create_cyl(
        work_part, (x_ic_start - 18.0, y_pl, z_ic), (-1.0, 0.0, 0.0),
        22.0, 16.0, BOOL_CREATE, None, f"INT_{lbl}_W2A_WATER_IN_AN12"
    )
    an_front = create_cyl(
        work_part, (x_ic_start - 16.0, y_pl, z_ic), (-1.0, 0.0, 0.0),
        13.0, 22.0, BOOL_SUB, an_front
    )
    an_rear = create_cyl(
        work_part, (x_ic_end + 18.0, y_pl, z_ic), (1.0, 0.0, 0.0),
        22.0, 16.0, BOOL_CREATE, None, f"INT_{lbl}_W2A_WATER_OUT_AN12"
    )
    an_rear = create_cyl(
        work_part, (x_ic_end + 16.0, y_pl, z_ic), (1.0, 0.0, 0.0),
        13.0, 22.0, BOOL_SUB, an_rear
    )
    blue_fittings.extend([wig_1, wig_2, an_front, an_rear])
    style_bodies(session, blue_fittings, layer=42, color=211, translucency=0)


def build_rollhoop_carbon_ysnorkel(session, work_part, p):
    """
    Costruisce su Layer 43 dedicato (spegnibile con Ctrl+L!) l'Airbox Snorkel superiore F1
    a Y in fibra di carbonio che alimenta le 2 trombette dei compressori da X = 42, Z = 444 mm.
    """
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
    BOOL_SUB = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract

    x_comp = p["turbo_comp_x"]   # 336.0 -> bocca bellmouth a X = 290.0 mm
    ty = p["turbo_y"]            # 72.0 mm
    tz = p["turbo_z"]            # 368.0 mm
    z_airbox = 444.0

    # Presa dinamica anteriore Roll-Hoop + tronco principale + nodo sferico a Y
    snk = create_cone_frustum(
        session, work_part, (42.0, 0.0, z_airbox), (1.0, 0.0, 0.0),
        98.0, 80.0, 28.0, BOOL_CREATE, None, "INT_ROLLHOOP_RAM_BELLMOUTH"
    )
    snk = create_cyl(
        work_part, (68.0, 0.0, z_airbox), (1.0, 0.0, 0.0),
        80.0, 62.0, BOOL_UNITE, snk, "INT_ROLLHOOP_MAIN_DUCT"
    )
    snk = create_sphere_3d(
        session, work_part, (130.0, 0.0, z_airbox), 80.0,
        BOOL_UNITE, snk, "INT_ROLLHOOP_Y_SPLITTER"
    )

    arm_paths = []
    couplers = []
    x_bell = x_comp - 46.0  # 290.0 mm
    for lbl, s_sign in (("LH", +1.0), ("RH", -1.0)):
        wp = [
            (125.0, 0.0, z_airbox),
            (195.0, s_sign * 58.0, 404.0),
            (250.0, s_sign * ty, tz),
            (x_bell + 2.0, s_sign * ty, tz),
        ]
        arm_paths.append((lbl, wp))
        snk = create_routed_tube(
            session, work_part, wp, 55.0, 64.0, 0.0,
            BOOL_UNITE, snk, f"INT_SNORKEL_BRANCH_{lbl}"
        )
        # Manicotto rapido Wiggins Blu sull'innesto compressore
        cpl = create_cyl(
            work_part, (x_bell - 6.0, s_sign * ty, tz), (1.0, 0.0, 0.0),
            76.0, 12.0, BOOL_CREATE, None, f"INT_SNORKEL_WIGGINS_{lbl}"
        )
        cpl = create_cyl(
            work_part, (x_bell - 8.0, s_sign * ty, tz), (1.0, 0.0, 0.0),
            64.2, 16.0, BOOL_SUB, cpl
        )
        couplers.append(cpl)

    # Svuotamento interno reale dell'intero Y-Snorkel
    snk = create_cyl(
        work_part, (38.0, 0.0, z_airbox), (1.0, 0.0, 0.0),
        72.0, 100.0, BOOL_SUB, snk, "INT_ROLLHOOP_MAIN_CAVITY"
    )
    for lbl, wp in arm_paths:
        wp_in = list(wp)
        wp_in[-1] = (x_bell + 6.0, wp[-1][1], wp[-1][2])
        snk = create_routed_tube(
            session, work_part, wp_in, 55.0, 58.0, 0.0,
            BOOL_SUB, snk, f"INT_SNORKEL_BRANCH_CORE_{lbl}"
        )

    style_bodies(session, [snk], layer=43, color=201, translucency=0)
    style_bodies(session, couplers, layer=43, color=211, translucency=0)


# ==============================================================================
# MAIN JOURNAL ENTRY POINT
# ==============================================================================

def main():
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    if work_part is None:
        log(session, "[ERRORE] Crea una parte vuota in millimetri (02_Intake_Plenum_ChargeCooler.prt).")
        return

    if work_part.PartUnits != NXOpen.BasePart.Units.Millimeters:
        log(session, "[ERRORE] La parte attiva non è in MILLIMETRI.")
        return

    mark_id = session.SetUndoMark(
        NXOpen.Session.MarkVisibility.Visible,
        "F1_2030_V8_Create_02_Intake_Plenum_ChargeCooler"
    )

    log(session, "=== F1 2030 V8 Power Unit — Creazione 02_Intake_Plenum_ChargeCooler ===")

    # 0. PULIZIA AUTOMATICA EVENTUALI FEATURE PRECEDENTI
    old_feats = [
        f for f in work_part.Features
        if not isinstance(f, NXOpen.Features.DatumCsys)
    ]
    if old_feats:
        log(session, f"0/4 - Rimozione automatica {len(old_feats)} feature precedenti...")
        del_mark = session.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "Clean_Old_02")
        session.UpdateManager.ClearErrorList()
        session.UpdateManager.AddObjectsToDeleteList(old_feats)
        session.UpdateManager.DoUpdate(del_mark)

    # 1. EXPRESSIONS PARAMETRICHE
    log(session, "1/4 - Creazione Expressions Aspirazione Twin-Plenum & Intercooler W2A...")
    set_or_create_expression(work_part, "ICE_Pitch", "101.0", "MilliMeter")
    set_or_create_expression(work_part, "ICE_V_Angle", "90.0", "Degrees")
    set_or_create_expression(work_part, "ICE_Half_V", "ICE_V_Angle / 2", "Degrees")
    set_or_create_expression(work_part, "ICE_Deck_Height", "168.0", "MilliMeter")
    set_or_create_expression(work_part, "ICE_Bank_Offset", "20.0", "MilliMeter")
    set_or_create_expression(work_part, "Crank_Z", "90.0", "MilliMeter")
    set_or_create_expression(work_part, "X_Cyl1_LH", "115.0", "MilliMeter")

    set_or_create_expression(work_part, "Turbo_Y_Offset", "72.0", "MilliMeter")
    set_or_create_expression(work_part, "Turbo_Z", "368.0", "MilliMeter")
    set_or_create_expression(work_part, "Turbo_Comp_X", "336.0", "MilliMeter")

    set_or_create_expression(work_part, "Plenum_Y_Offset", "248.0", "MilliMeter")
    set_or_create_expression(work_part, "Plenum_Z", "286.0", "MilliMeter")
    set_or_create_expression(work_part, "ChargeCooler_Z", "344.0", "MilliMeter")

    session.UpdateManager.DoUpdate(mark_id)

    def val(name):
        return work_part.Expressions.FindObject(name).Value

    params = {
        "pitch": val("ICE_Pitch"),
        "half_v": val("ICE_Half_V"),
        "deck_h": val("ICE_Deck_Height"),
        "bank_offset": val("ICE_Bank_Offset"),
        "crank_z": val("Crank_Z"),
        "x_cyl1_lh": val("X_Cyl1_LH"),
        "turbo_y": val("Turbo_Y_Offset"),
        "turbo_z": val("Turbo_Z"),
        "turbo_comp_x": val("Turbo_Comp_X"),
        "plenum_y": val("Plenum_Y_Offset"),
        "plenum_z": val("Plenum_Z"),
        "ic_z": val("ChargeCooler_Z"),
    }

    half_v_rad = math.radians(params["half_v"])
    s45, c45 = math.sin(half_v_rad), math.cos(half_v_rad)
    u_lh, t_lh = (0.0, +s45, +c45), (0.0, +c45, -s45)
    u_rh, t_rh = (0.0, -s45, +c45), (0.0, -c45, -s45)

    # 2. BANCATA SINISTRA (Plenum Carbonio + 8 Runners + Intercooler CNC + Boost Pipe)
    log(session, "2/4 - Costruzione Plenum Carbonio + Intercooler W2A + Boost Pipe LH (Layer 40-42)...")
    build_bank_intake_and_intercooler(session, work_part, "LH", +1.0, 0.0, u_lh, t_lh, params)

    # 3. BANCATA DESTRA (Plenum Carbonio + 8 Runners + Intercooler CNC + Boost Pipe)
    log(session, "3/4 - Costruzione Plenum Carbonio + Intercooler W2A + Boost Pipe RH (Layer 40-42)...")
    build_bank_intake_and_intercooler(session, work_part, "RH", -1.0, params["bank_offset"], u_rh, t_rh, params)

    # 4. AIRBOX Y-SNORKEL ROLL-HOOP IN CARBONIO (Layer 43, spegnibile a piacere!)
    log(session, "4/4 - Costruzione Airbox Y-Snorkel Roll-Hoop in Carbonio (Layer 43)...")
    build_rollhoop_carbon_ysnorkel(session, work_part, params)

    for lyr in (40, 41, 42, 43):
        work_part.Layers.SetState(lyr, NXOpen.Layer.State.Selectable)

    session.UpdateManager.DoUpdate(mark_id)
    work_part.ModelingViews.WorkView.Fit()

    log(session, "=== COMPLETATO: 02_Intake_Plenum_ChargeCooler generato con successo! ===")
    log(session, "Layer 40: Plenum Carbonio | Layer 41: Intercooler CNC | Layer 42: Boost/Wiggins | Layer 43: Y-Snorkel")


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
                "Errore NXOpen 02", NXOpen.NXMessageBox.DialogType.Error, _err
            )
        except Exception:
            pass
