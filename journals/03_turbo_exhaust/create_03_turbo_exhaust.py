# -*- coding: utf-8 -*-
"""
F1 2030 V8 Power Unit (2.1L Twin-Turbo Hot-V)
Module: 03_TURBO_EXHAUST_ASM (03_Turbo_Exhaust_HotV.prt)
Target: Siemens NX 2412 (Python NXOpen, Millimeters)

Descrizione:
    Genera l'intero gruppo Sovralimentazione Twin-Turbo Hot-V e Scarico Acustico
    100% a vista (senza scudi coprenti) in coordinate assolute FIA:
    - Layer 30 (Inconel 718 DMLS, color=36) — 2x Collettori 4-in-1 Cavi:
        * 8 Flange lavorate accoppiate alle 8 bocche interne di 01C_Cylinder_Heads
        * 8 Primari tubolari 3D G1-tangenti (OD 32 mm / ID 28 mm, parete 2 mm)
        * 2 Merge Collector 4-in-1 stampati 3D sotto l'ingresso delle turbine
    - Layer 31 (Multi-materiale CNC/Inconel) — 2x Micro-Turbocompressori Low-Inertia:
        * 2 Chiocciole compressore CNC argento (color=49) con bocca venturi,
          mozzo/ogiva girante a vista e mandata aria tangenziale Ø44 mm
        * 2 Corpi centrali CHRA raffreddati ad acqua + Attuatori Wastegate Elettrici (color=201)
        * 2 Chiocciole turbina in Inconel (color=36) con collari V-Band
    - Layer 32 (Titanio/Inconel Brunito, color=203) — Scarico 2-in-1 Opzione A:
        * 2 Downpipe Ø50/Ø46 mm convergenti in collettore centrale a Y (Y = 0)
        * 1 Megafono Centrale Acustico F1 conico (Ø56 -> Ø88 mm) sopra la campana cambio
        * 2 Screamer Pipes Wastegate (Ø26/Ø22 mm) affiancati al megafono centrale

Prerequisito in NX 2412:
    Aprire una nuova parte vuota in MILLIMETRI salvata come '03_Turbo_Exhaust_HotV.prt'
    nella cartella 'Documenti\\V8_CAD'.
"""

import math
import traceback
import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities
import NXOpen.Layer


# ==============================================================================
# UTILITY & GEOMETRY HELPERS (NX 2412)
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
    """Unisce o sottrae esplicitamente tool_body su target_body (validato su NX 2412)."""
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


def create_sphere_3d(session, work_part, center_xyz, dia,
                     bool_type=NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create,
                     target_body=None, name=None):
    try:
        sb = work_part.Features.CreateSphereBuilder(NXOpen.Features.Sphere.Null)
    except Exception:
        sb = work_part.Features.CreateSphereBuilder(None)
    sb.Type = NXOpen.Features.SphereBuilder.Types.CenterAndDiameter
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
    """Crea un tronco di cono nativo (es. Megafono F1 o Bellmouth compressore)."""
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


def extrude_polygon_3d(session, work_part, pts_xyz, dir_xyz, start_dist, end_dist,
                       bool_type=NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create,
                       target_body=None, name=None):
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
# 3D G1-TANGENT PIPE ROUTER (Line + Exact 3D Fillet Arc + TubeBuilder)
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
    """
    Trasforma una polilinea 3D [W_0, W_1, ..., W_m] in una catena esatta G1-tangente
    di segmenti [('LINE', P_a, P_b), ('ARC', T1, Mid, T2), ...].
    """
    m = len(waypoints)
    if m < 2:
        raise ValueError("Servono almeno 2 waypoint per un tubo.")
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


def sample_arc_3pt(p1, pm, p2, n_sub=6):
    """Campiona esattamente n_sub punti intermedi lungo l'arco 3D passante per (p1, pm, p2)."""
    # Piano dell'arco e circocentro 3D
    u = v_sub(pm, p1)
    v = v_sub(p2, p1)
    w = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    w_sq = v_dot(w, w)
    if w_sq < 1e-9:
        return [p1, p2]
    u_sq = v_dot(u, u)
    v_sq = v_dot(v, v)
    # Formula vettoriale esatta circocentro 3D: C = P1 + ((u^2 * v - v^2 * u) x w) / (2 * |w|^2)
    a = v_sub(v_scale(v, u_sq), v_scale(u, v_sq))
    axw = (
        a[1] * w[2] - a[2] * w[1],
        a[2] * w[0] - a[0] * w[2],
        a[0] * w[1] - a[1] * w[0],
    )
    center = v_add(p1, v_scale(axw, 1.0 / (2.0 * w_sq)))
    r_vec1 = v_sub(p1, center)
    R = v_len(r_vec1)
    e1 = v_scale(r_vec1, 1.0 / R)
    n_hat = v_scale(w, 1.0 / math.sqrt(w_sq))
    e2 = (
        n_hat[1] * e1[2] - n_hat[2] * e1[1],
        n_hat[2] * e1[0] - n_hat[0] * e1[2],
        n_hat[0] * e1[1] - n_hat[1] * e1[0],
    )
    # Verifica orientamento verso pm
    rm = v_sub(pm, center)
    ang_m = math.atan2(v_dot(rm, e2), v_dot(rm, e1))
    if ang_m < 0.0:
        e2 = v_scale(e2, -1.0)
    r2 = v_sub(p2, center)
    ang_2 = math.atan2(v_dot(r2, e2), v_dot(r2, e1))
    if ang_2 < 0.0:
        ang_2 += 2.0 * math.pi

    pts = []
    for i in range(n_sub + 1):
        th = ang_2 * (float(i) / float(n_sub))
        pt = v_add(center, v_add(v_scale(e1, R * math.cos(th)), v_scale(e2, R * math.sin(th))))
        pts.append(pt)
    return pts


def build_segmented_pipe_fallback(session, work_part, segs, outer_dia, name_prefix):
    """Fallback geometrico infallibile: catena fluida di cilindri + giunti sferici tangenti."""
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite

    chain_pts = []
    for kind, *pts in segs:
        if kind == "LINE":
            pa, pb = pts
            if not chain_pts:
                chain_pts.append(pa)
            chain_pts.append(pb)
        else:
            p1, pm, p2 = pts
            arc_pts = sample_arc_3pt(p1, pm, p2, n_sub=6)
            start_k = 1 if chain_pts else 0
            chain_pts.extend(arc_pts[start_k:])

    pipe_body = None
    for idx in range(len(chain_pts) - 1):
        pa = chain_pts[idx]
        pb = chain_pts[idx + 1]
        dv = v_sub(pb, pa)
        L = v_len(dv)
        if L < 0.2:
            continue
        u_dir = v_scale(dv, 1.0 / L)
        if pipe_body is None:
            pipe_body = create_cyl(
                work_part, pa, u_dir, outer_dia, L, BOOL_CREATE, None, f"{name_prefix}_SEG_1"
            )
        else:
            pipe_body = create_sphere_3d(
                session, work_part, pa, outer_dia, BOOL_UNITE, pipe_body, f"{name_prefix}_JNT_{idx}"
            )
            pipe_body = create_cyl(
                work_part, pa, u_dir, outer_dia, L, BOOL_UNITE, pipe_body, f"{name_prefix}_SEG_{idx + 1}"
            )
    return pipe_body


def build_single_solid_tube(session, work_part, segs, outer_dia, name):
    """Crea un corpo tubo solido indipendente con TubeBuilder (Tolleranza esplicita 0.01 mm) + fallback."""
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

    builder = None
    try:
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
        builder = None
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
    except Exception:
        if builder is not None:
            try:
                builder.Destroy()
            except Exception:
                pass
        hide_objects(session, curves)
        return build_segmented_pipe_fallback(session, work_part, segs, outer_dia, name or "PIPE")


def create_routed_tube(session, work_part, waypoints, bend_r, outer_dia, inner_dia=0.0,
                       bool_type=NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create,
                       target_body=None, name=None):
    """Costruisce un tubo 3D G1-tangente (pieno o cavo) e applica la booleana richiesta su target_body."""
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite

    segs = compute_g1_pipe_segments(waypoints, bend_r)
    tube_body = build_single_solid_tube(session, work_part, segs, outer_dia, name)

    if inner_dia and float(inner_dia) > 0.1:
        # Estende leggermente di 1.5 mm gli estremi dell'anima interna per forare le testate del tubo
        wp_core = list(waypoints)
        d_start = v_norm(v_sub(wp_core[1], wp_core[0]))
        d_end = v_norm(v_sub(wp_core[-1], wp_core[-2]))
        wp_core[0] = v_sub(wp_core[0], v_scale(d_start, 1.5))
        wp_core[-1] = v_add(wp_core[-1], v_scale(d_end, 1.5))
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
# SUBSYSTEM BUILDERS (03_TURBO_EXHAUST_HOTV)
# ==============================================================================

def build_inconel_4in1_header_bank(session, work_part, lbl, s_sign, x_off, u_b, t_b, p):
    """
    Costruisce il collettore monolitico DMLS 4-in-1 in Inconel 718 (cavo da cima a fondo!)
    per una bancata (LH: s_sign=+1, RH: s_sign=-1).
    """
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
    BOOL_SUB = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract

    zc = p["crank_z"]
    deck_r = p["deck_h"]
    pitch = p["pitch"]
    x_cyl1 = p["x_cyl1_lh"] + x_off
    t_in_neg = v_scale(t_b, -1.0)

    ty = s_sign * p["turbo_y"]    # ±72.0 mm (asse turbina)
    ymc = s_sign * 54.0           # ±54.0 mm (merge collector spostato verso centro V -> libera al 100% la 4a flangia!)
    x_mc = p["turbo_turb_x"]      # 428.0 mm
    z_mc_bot = 284.0
    z_mc_top = 322.0              # innesto V-band superiore verso chiocciola turbina

    # 1. Corpo base: Merge Collector 4-in-1 DMLS + Collare V-Band ingresso turbina
    hdr = create_cyl(
        work_part, (x_mc, ymc, z_mc_bot), (0.0, 0.0, 1.0),
        70.0, 26.0, BOOL_CREATE, None, f"EXH_{lbl}_MERGE_POT"
    )
    hdr = create_cone_frustum(
        session, work_part, (x_mc, ymc, z_mc_bot + 24.0), (0.0, 0.0, 1.0),
        70.0, 48.0, 14.0, BOOL_UNITE, hdr, f"EXH_{lbl}_MERGE_CONE"
    )
    hdr = create_cyl(
        work_part, (x_mc, ymc, z_mc_top - 4.0), (0.0, 0.0, 1.0),
        56.0, 6.0, BOOL_UNITE, hdr, f"EXH_{lbl}_TURB_VBAND_FLG"
    )

    # 2. 4 Flange lavorate CNC sulle bocche di 01C (t = -68.5 -> -76.5 mm) + 4 Primari G1-tangenti
    runner_waypoints = []
    x_cyls = [x_cyl1 + i * pitch for i in range(4)]

    # Cyl 1 (anteriore): corsia interna (|Y|=19, Z=296..298) -> quadrante ant-int del merge
    p0_1 = bank_pt(x_cyls[0], deck_r + 23.0, -68.5, zc, u_b, t_b)
    runner_waypoints.append([
        p0_1,
        (x_cyls[0] + 10.0, s_sign * 68.0, 289.0),
        (x_cyls[0] + 54.0, s_sign * 19.0, 296.0),
        (x_mc - 44.0, s_sign * 19.0, 298.0),
        (x_mc - 12.0, ymc - s_sign * 10.0, 298.0),
    ])

    # Cyl 2: corsia intermedia (|Y|=44, Z=286..292) -> quadrante centrale-ant del merge
    p0_2 = bank_pt(x_cyls[1], deck_r + 23.0, -68.5, zc, u_b, t_b)
    runner_waypoints.append([
        p0_2,
        (x_cyls[1] + 10.0, s_sign * 68.0, 289.0),
        (x_cyls[1] + 48.0, s_sign * 44.0, 286.0),
        (x_mc - 36.0, s_sign * 44.0, 292.0),
        (x_mc - 10.0, ymc - s_sign * 4.0, 298.0),
    ])

    # Cyl 3: corsia esterna rialzata -> quadrante esterno del merge
    p0_3 = bank_pt(x_cyls[2], deck_r + 23.0, -68.5, zc, u_b, t_b)
    runner_waypoints.append([
        p0_3,
        (x_cyls[2] + 14.0, s_sign * 60.0, 296.0),
        (x_mc - 16.0, s_sign * 66.0, 298.0),
        (x_mc, ymc + s_sign * 10.0, 298.0),
    ])

    # Cyl 4 (posteriore): condotto rettilineo diretto nel centro del merge rialzato (41 mm di corsa libera!)
    p0_4 = bank_pt(x_cyls[3], deck_r + 23.0, -68.5, zc, u_b, t_b)
    p1_4 = (x_mc + (-6.0 if s_sign > 0 else +6.0), ymc, 298.0)
    runner_waypoints.append([
        p0_4,
        p1_4,
    ])

    # Costruzione solidi esterni: estendiamo l'inizio di 4 mm lungo la tangente iniziale d0
    # così il tubo attraversa completamente il piano flangia t=-68.5 e viene poi spianato a filo!
    for i in range(4):
        xc = x_cyls[i]
        wp_ext = list(runner_waypoints[i])
        d0 = v_norm(v_sub(wp_ext[1], wp_ext[0]))
        wp_ext[0] = v_sub(wp_ext[0], v_scale(d0, 4.0))

        hdr = create_routed_tube(
            session, work_part, wp_ext, 24.0, 32.0, 0.0,
            BOOL_UNITE, hdr, f"EXH_{lbl}_PRIMARY_OUTER_{i + 1}"
        )

        # Flangia F1 sagomata "Dog-Bone" a 2 lobi CNC (100% CylinderBuilder lungo t_in_neg: t=-68.5..-76.5)
        r_p = deck_r + 23.0
        hdr = create_cyl(
            work_part, bank_pt(xc, r_p, -68.5, zc, u_b, t_b), t_in_neg,
            44.0, 8.0, BOOL_UNITE, hdr, f"EXH_{lbl}_FLG_HUB_{i + 1}"
        )
        for e_lbl, dx_b, dx_e in (("L", -12.0, -22.0), ("R", +12.0, +22.0)):
            hdr = create_cyl(
                work_part, bank_pt(xc + dx_b, r_p, -68.5, zc, u_b, t_b), t_in_neg,
                28.0, 8.0, BOOL_UNITE, hdr, f"EXH_{lbl}_FLG_WEB_{i + 1}_{e_lbl}"
            )
            hdr = create_cyl(
                work_part, bank_pt(xc + dx_e, r_p, -68.5, zc, u_b, t_b), t_in_neg,
                20.0, 8.0, BOOL_UNITE, hdr, f"EXH_{lbl}_FLG_EAR_{i + 1}_{e_lbl}"
            )

        # Spianatura CNC della faccia di accoppiamento a t = -68.5 mm (verso +t_b, rimuove la coda obliqua)
        hdr = create_cyl(
            work_part, bank_pt(xc, r_p, -68.5, zc, u_b, t_b), t_b,
            76.0, 16.0, BOOL_SUB, hdr, f"EXH_{lbl}_FLANGE_FACE_MILL_{i + 1}"
        )

    # 3. Svuotamento interno reale (camera merge Ø42 centrata su ymc + 4 anime Ø28 mm coassiali + fori M6)
    hdr = create_cyl(
        work_part, (x_mc, ymc, z_mc_bot + 6.0), (0.0, 0.0, 1.0),
        42.0, (z_mc_top + 4.0) - (z_mc_bot + 6.0), BOOL_SUB, hdr, f"EXH_{lbl}_MERGE_CAVITY"
    )
    for i in range(4):
        xc = x_cyls[i]
        # Arretra wp_inner[0] lungo la STESSA direzione tangente d0 (100% coassiale, parete uniforme 2.0 mm!)
        wp_inner = list(runner_waypoints[i])
        d0 = v_norm(v_sub(wp_inner[1], wp_inner[0]))
        wp_inner[0] = v_sub(wp_inner[0], v_scale(d0, 10.0))
        d_end = v_norm(v_sub(wp_inner[-1], wp_inner[-2]))
        wp_inner[-1] = v_add(wp_inner[-1], v_scale(d_end, 4.0))

        hdr = create_routed_tube(
            session, work_part, wp_inner, 24.0, 28.0, 0.0,
            BOOL_SUB, hdr, f"EXH_{lbl}_PRIMARY_CORE_{i + 1}"
        )
        # 2 Fori M6 per flangia allineati con 01C (xc ± 22.0 mm)
        for s_idx, dx_s in enumerate((-22.0, +22.0)):
            stud_o = bank_pt(xc + dx_s, deck_r + 23.0, -66.0, zc, u_b, t_b)
            hdr = create_cyl(
                work_part, stud_o, t_in_neg, 6.6, 14.0,
                BOOL_SUB, hdr, f"EXH_{lbl}_FLG_BOLT_{i + 1}_{s_idx + 1}"
            )

    style_bodies(session, [hdr], layer=30, color=36, translucency=0)
    return hdr


def build_micro_turbo_unit(session, work_part, lbl, s_sign, p):
    """
    Costruisce un Micro-Turbocompressore F1 2030 Low-Inertia completo in 3 corpi:
    1) Chiocciola Compressore CNC argento (color=49) con venturi, girante/ogiva e mandata
    2) Corpo centrale CHRA water-cooled + Attuatore Wastegate Elettrico (color=201)
    3) Chiocciola Turbina Inconel (color=36) con ingresso inferiore e uscita V-Band
    """
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
    BOOL_SUB = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract

    ty = s_sign * p["turbo_y"]       # ±72.0 mm
    tz = p["turbo_z"]                # 355.0 mm
    x_comp = p["turbo_comp_x"]       # 310.0 mm (centro chiocciola compressore)
    x_turb = p["turbo_turb_x"]       # 396.0 mm (centro chiocciola turbina)

    # --- 1. CHIOCCIOLA COMPRESSORE CNC (color=49) ---
    comp = create_cyl(
        work_part, (x_comp - 20.0, ty, tz), (1.0, 0.0, 0.0),
        112.0, 40.0, BOOL_CREATE, None, f"TURBO_{lbl}_COMP_VOLUTE"
    )
    # Bocca anteriore aspirazione aria a trombetta (Bellmouth)
    comp = create_cone_frustum(
        session, work_part, (x_comp - 46.0, ty, tz), (1.0, 0.0, 0.0),
        74.0, 56.0, 28.0, BOOL_UNITE, comp, f"TURBO_{lbl}_COMP_BELLMOUTH"
    )
    # Ugello tangenziale mandata aria compressa verso esterno-alto (pronto per 02_INTAKE!)
    out_dir = v_norm((0.0, s_sign * 0.82, 0.57))
    out_start = (x_comp, ty + s_sign * 22.0, tz + 18.0)
    comp = create_cyl(
        work_part, out_start, out_dir, 44.0, 62.0,
        BOOL_UNITE, comp, f"TURBO_{lbl}_COMP_OUTLET_NOZZLE"
    )
    # Gola aspirazione scavata + Mozzo girante billet e ogiva centrale a vista (ancorata di 8 mm nel fondo)!
    comp = create_cyl(
        work_part, (x_comp - 48.0, ty, tz), (1.0, 0.0, 0.0),
        48.0, 42.0, BOOL_SUB, comp, f"TURBO_{lbl}_COMP_INLET_THROAT"
    )
    comp = create_cone_frustum(
        session, work_part, (x_comp - 34.0, ty, tz), (1.0, 0.0, 0.0),
        10.0, 28.0, 36.0, BOOL_UNITE, comp, f"TURBO_{lbl}_IMPELLER_NOSECONE"
    )
    # Foro interno bocca di mandata aria Ø36 mm
    comp = create_cyl(
        work_part, v_add(out_start, v_scale(out_dir, 18.0)), out_dir,
        36.0, 48.0, BOOL_SUB, comp, f"TURBO_{lbl}_COMP_OUTLET_BORE"
    )
    style_bodies(session, [comp], layer=31, color=49, translucency=0)

    # --- 2. CHRA WATER-COOLED + ATTUATORE WASTEGATE ELETTRICO (color=201) ---
    chra = create_cyl(
        work_part, (x_comp + 18.0, ty, tz), (1.0, 0.0, 0.0),
        64.0, (x_turb - 18.0) - (x_comp + 18.0), BOOL_CREATE, None, f"TURBO_{lbl}_CHRA_CORE"
    )
    # Colonna inclinata supporto attuatore wastegate brushless superiore (100% simmetrica LH/RH)
    wg_dir = v_norm((0.0, -s_sign * 0.38, 0.925))
    chra = create_cyl(
        work_part, (x_comp + 38.0, ty - s_sign * 8.0, tz + 16.0), wg_dir,
        22.0, 42.0, BOOL_UNITE, chra, f"TURBO_{lbl}_WG_MOUNT"
    )
    chra = create_cyl(
        work_part, (x_comp + 20.0, ty - s_sign * 22.0, tz + 52.0), (1.0, 0.0, 0.0),
        34.0, 44.0, BOOL_UNITE, chra, f"TURBO_{lbl}_EWG_MOTOR"
    )
    style_bodies(session, [chra], layer=31, color=201, translucency=0)

    # --- 3. CHIOCCIOLA TURBINA INCONEL (color=36) ---
    turb = create_cyl(
        work_part, (x_turb - 20.0, ty, tz), (1.0, 0.0, 0.0),
        108.0, 42.0, BOOL_CREATE, None, f"TURBO_{lbl}_TURB_VOLUTE"
    )
    # Collo inclinato inferiore ingresso gas dal merge collector (da ymc=±54, Z=322 verso ty=±72, Z=368)
    ymc = s_sign * 54.0
    neck_vec = v_sub((x_turb, ty, tz), (x_turb, ymc, 322.0))
    neck_dir = v_norm(neck_vec)
    turb = create_cyl(
        work_part, (x_turb, ymc, 322.0), neck_dir,
        48.0, 38.0, BOOL_UNITE, turb, f"TURBO_{lbl}_TURB_INLET_NECK"
    )
    turb = create_cyl(
        work_part, v_add((x_turb, ymc, 322.0), v_scale(neck_dir, 0.5)), neck_dir,
        56.0, 5.0, BOOL_UNITE, turb, f"TURBO_{lbl}_TURB_INLET_VBAND"
    )
    # Flangia V-Band posteriore uscita scarico
    turb = create_cyl(
        work_part, (x_turb + 18.0, ty, tz), (1.0, 0.0, 0.0),
        60.0, 14.0, BOOL_UNITE, turb, f"TURBO_{lbl}_TURB_OUT_VBAND"
    )
    turb = create_cyl(
        work_part, (x_turb - 4.0, ty, tz), (1.0, 0.0, 0.0),
        46.0, 40.0, BOOL_SUB, turb, f"TURBO_{lbl}_TURB_EXH_BORE"
    )
    style_bodies(session, [turb], layer=31, color=36, translucency=0)

    return comp, chra, turb


def build_2in1_acoustic_tailpipe_and_screamers(session, work_part, p):
    """
    Costruisce lo scarico posteriore Opzione A (Layer 32, color=203):
    - 2 Downpipe Ø50/Ø46 mm dalle turbine -> Collettore centrale 2-in-1 a Y (Y=0)
    - Megafono Centrale Acustico F1 conico (Ø56 -> Ø88 mm, X = 530..680 mm)
    - 2 Screamer Pipes Wastegate indipendenti Ø26/Ø22 mm affiancati al megafono
    """
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
    BOOL_SUB = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract

    ty = p["turbo_y"]                 # 72.0 mm
    tz = p["turbo_z"]                 # 355.0 mm
    x_out = p["turbo_turb_x"] + 32.0  # 458.0 mm (uscita V-band turbine)
    z_tail = 338.0                    # >85 mm sopra la flangia cambio di 01B!

    # 1. Nodo centrale 2-in-1 + Megafono Conico Acustico F1 (X = 545..695 mm)
    tail = create_cyl(
        work_part, (545.0, 0.0, z_tail), (1.0, 0.0, 0.0),
        58.0, 26.0, BOOL_CREATE, None, "EXH_Y_MERGE_SLEEVE"
    )
    tail = create_cyl(
        work_part, (566.0, 0.0, z_tail), (1.0, 0.0, 0.0),
        66.0, 7.0, BOOL_UNITE, tail, "EXH_MEGAPHONE_VBAND"
    )
    tail = create_cone_frustum(
        session, work_part, (570.0, 0.0, z_tail), (1.0, 0.0, 0.0),
        58.0, 88.0, 125.0, BOOL_UNITE, tail, "EXH_ACOUSTIC_MEGAPHONE_CONE"
    )
    tail = create_cyl(
        work_part, (690.0, 0.0, z_tail), (1.0, 0.0, 0.0),
        92.0, 6.0, BOOL_UNITE, tail, "EXH_MEGAPHONE_LIP"
    )

    # 2. Due Downpipe G1-tangenti (LH & RH) che convergono nel collettore 2-in-1
    dp_paths = []
    for lbl, s_sign in (("LH", +1.0), ("RH", -1.0)):
        wp = [
            (x_out, s_sign * ty, tz),
            (x_out + 34.0, s_sign * ty, tz - 4.0),
            (532.0, s_sign * 18.0, z_tail),
            (560.0, 0.0, z_tail),
        ]
        dp_paths.append((lbl, s_sign, wp))
        tail = create_routed_tube(
            session, work_part, wp, 36.0, 50.0, 0.0,
            BOOL_UNITE, tail, f"EXH_DOWNPIPE_{lbl}_OUTER"
        )
        tail = create_cyl(
            work_part, (x_out + 1.0, s_sign * ty, tz), (1.0, 0.0, 0.0),
            60.0, 5.5, BOOL_UNITE, tail, f"EXH_DOWNPIPE_{lbl}_VBAND"
        )

    # 3. Svuotamento interno reale del Megafono (cono cavo parete 2 mm) e dei 2 Downpipe
    tail = create_cyl(
        work_part, (553.0, 0.0, z_tail), (1.0, 0.0, 0.0),
        48.0, 22.0, BOOL_SUB, tail, "EXH_Y_MERGE_CAVITY"
    )
    tail = create_cone_frustum(
        session, work_part, (570.0, 0.0, z_tail), (1.0, 0.0, 0.0),
        48.0, 84.0, 130.0, BOOL_SUB, tail, "EXH_MEGAPHONE_CAVITY"
    )
    for lbl, s_sign, wp in dp_paths:
        wp_in = list(wp)
        d0_dp = v_norm(v_sub(wp_in[1], wp_in[0]))
        d_end_dp = v_norm(v_sub(wp_in[-1], wp_in[-2]))
        wp_in[0] = v_sub(wp_in[0], v_scale(d0_dp, 6.0))
        wp_in[-1] = v_add(wp_in[-1], v_scale(d_end_dp, 6.0))
        tail = create_routed_tube(
            session, work_part, wp_in, 36.0, 46.0, 0.0,
            BOOL_SUB, tail, f"EXH_DOWNPIPE_{lbl}_CORE"
        )

    # 4. Due Screamer Pipes Wastegate indipendenti (Ø26 OD / Ø22 ID) ai lati del megafono
    screamers = []
    x_mc = p["turbo_turb_x"]
    for lbl, s_sign in (("LH", +1.0), ("RH", -1.0)):
        swp = [
            (x_mc + 16.0, s_sign * 54.0, 304.0),
            (x_mc + 56.0, s_sign * 50.0, 322.0),
            (565.0, s_sign * 54.0, z_tail),
            (688.0, s_sign * 54.0, z_tail),
        ]
        sc = create_routed_tube(
            session, work_part, swp, 30.0, 26.0, 22.0,
            BOOL_CREATE, None, f"EXH_WASTEGATE_SCREAMER_{lbl}"
        )
        screamers.append(sc)

    style_bodies(session, [tail] + screamers, layer=32, color=203, translucency=0)
    return [tail] + screamers


# ==============================================================================
# MAIN JOURNAL ENTRY POINT
# ==============================================================================

def main():
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    if work_part is None:
        log(session, "[ERRORE] Crea una parte vuota in millimetri (03_Turbo_Exhaust_HotV.prt) prima di eseguire lo script.")
        return

    if work_part.PartUnits != NXOpen.BasePart.Units.Millimeters:
        log(session, "[ERRORE] La parte attiva non è in MILLIMETRI.")
        return

    mark_id = session.SetUndoMark(
        NXOpen.Session.MarkVisibility.Visible,
        "F1_2030_V8_Create_03_Turbo_Exhaust_HotV"
    )

    log(session, "=== F1 2030 V8 Power Unit — Creazione 03_Turbo_Exhaust_HotV ===")

    # 0. PULIZIA AUTOMATICA EVENTUALI FEATURE PRECEDENTI (preserva solo il Datum CSYS base)
    old_feats = [
        f for f in work_part.Features
        if not isinstance(f, NXOpen.Features.DatumCsys)
    ]
    if old_feats:
        log(session, f"0/4 - Rimozione automatica {len(old_feats)} feature precedenti...")
        del_mark = session.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "Clean_Old_03")
        session.UpdateManager.ClearErrorList()
        session.UpdateManager.AddObjectsToDeleteList(old_feats)
        session.UpdateManager.DoUpdate(del_mark)

    # 1. EXPRESSIONS PARAMETRICHE
    log(session, "1/4 - Creazione Expressions Twin-Turbo Hot-V e Scarico Acustico...")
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
    set_or_create_expression(work_part, "Turbo_Turb_X", "428.0", "MilliMeter")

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
        "turbo_turb_x": val("Turbo_Turb_X"),
    }

    half_v_rad = math.radians(params["half_v"])
    s45, c45 = math.sin(half_v_rad), math.cos(half_v_rad)
    u_lh, t_lh = (0.0, +s45, +c45), (0.0, +c45, -s45)
    u_rh, t_rh = (0.0, -s45, +c45), (0.0, -c45, -s45)

    # 2. COLLETTORI 4-IN-1 INCONEL 718 DMLS (Layer 30)
    log(session, "2/4 - Costruzione Collettori 4-in-1 Inconel 718 Cavi (LH & RH, Layer 30)...")
    build_inconel_4in1_header_bank(session, work_part, "LH", +1.0, 0.0, u_lh, t_lh, params)
    build_inconel_4in1_header_bank(session, work_part, "RH", -1.0, params["bank_offset"], u_rh, t_rh, params)

    # 3. 2x MICRO-TURBOCOMPRESSORI LOW-INERTIA (Layer 31)
    log(session, "3/4 - Costruzione 2x Micro-Turbocompressori Hot-V + Wastegate Elettriche (Layer 31)...")
    build_micro_turbo_unit(session, work_part, "LH", +1.0, params)
    build_micro_turbo_unit(session, work_part, "RH", -1.0, params)

    # 4. SCARICO POSTERIORE 2-IN-1 + MEGAFONO CENTRALE + SCREAMER PIPES (Layer 32)
    log(session, "4/4 - Costruzione Downpipe 2-in-1 + Megafono Centrale Acustico + Screamer Pipes (Layer 32)...")
    build_2in1_acoustic_tailpipe_and_screamers(session, work_part, params)

    for lyr in (30, 31, 32):
        work_part.Layers.SetState(lyr, NXOpen.Layer.State.Selectable)

    session.UpdateManager.DoUpdate(mark_id)
    work_part.ModelingViews.WorkView.Fit()

    log(session, "=== COMPLETATO: 03_Turbo_Exhaust_HotV generato con successo (11 corpi solidi)! ===")
    log(session, "Layer 30: Collettori 4-in-1 Inconel | Layer 31: Twin-Turbo Hot-V | Layer 32: Megafono 2-in-1 & Screamers")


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
                "Errore NXOpen 03", NXOpen.NXMessageBox.DialogType.Error, _err
            )
        except Exception:
            pass
