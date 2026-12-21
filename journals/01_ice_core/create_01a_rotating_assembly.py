# -*- coding: utf-8 -*-
"""
F1 2030 V8 Power Unit (2.1L Twin-Turbo Hot-V)
Module: 01A_Rotating_Assembly (ICE Core)
Target: Siemens NX 2412 (Python NXOpen, Millimeters)

Descrizione:
    Genera l'intero manovellismo parametrico ad altissimo regime (16.000 RPM)
    nel sistema di riferimento assoluto FIA (Z_albero = 90 mm, X = 0 monoscocca):
    - 1x Albero motore Flat-Plane 180° (schema UDDU: 0°-180°-180°-0°) monolitico:
         5 perni di banco Ø45 mm, 4 perni di biella Ø38 mm cavi, 8 contrappesi
         aerodinamici "Knife-Edge", codolo anteriore pompe, flangia posteriore
         alleggerita con 6 fori e galleria centrale Ø20 mm (Layer 20)
    - 8x Bielle in Titanio Ti-6Al-4V con fusto ad H (tasche laterali scavate,
         spallamenti bulloni testa di biella, interasse esatto 120,0 mm) (Layer 21)
    - 8x Pistoni F1 "Slipper / Box-in-Box" con camera TJI centrale, 2 cave
         segmenti ultrasottili, scarichi laterali mantello e portapin interni (Layer 22)
    - 8x Spinotti pistone cavi rivestiti DLC Ø18/Ø11 mm (Layer 23)

Prerequisito in NX 2412:
    Aprire una nuova parte vuota in MILLIMETRI salvata come '01A_Rotating_Assembly.prt'.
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
    """Applica layer, colore shaded e translucenza direttamente sui solidi NXOpen.Body."""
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
    """Nasconde curve di costruzione così la vista resta pulita con soli solidi."""
    valid = [o for o in objs if o is not None and isinstance(o, NXOpen.DisplayableObject)]
    if valid:
        session.DisplayManager.BlankObjects(valid)


def create_line_2pt(work_part, p1, p2):
    """Crea una NXOpen.Line gestendo eventuali tuple di ritorno."""
    res = work_part.Curves.CreateLine(p1, p2)
    return res[0] if isinstance(res, tuple) else res


def create_arc_3pt(work_part, p_start, p_mid, p_end):
    """
    Crea un NXOpen.Arc per 3 punti.
    Nota NXOpen Python: CreateArc(p1, p2, p3, False) restituisce la tupla (Arc, startFlipped)!
    """
    res = work_part.Curves.CreateArc(p_start, p_mid, p_end, False)
    return res[0] if isinstance(res, tuple) else res


def make_single_curve_rule(work_part, curve):
    """Crea una SelectionIntentRule per una singola curva omogenea in NX 2412."""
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
    """Crea una SelectionIntentRule robusta per corpi solidi in NX 2412."""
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


def create_cyl(work_part, origin_xyz, dir_xyz, dia, height,
               bool_type=NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create,
               target_body=None, name=None):
    """Crea un cilindro nativo con opzione booleana (Create, Unite, Subtract)."""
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


def extrude_closed_curves(session, work_part, curves, dir_xyz, start_dist, end_dist,
                          bool_type=NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create,
                          target_body=None, name=None):
    """Estrude un profilo chiuso di Line/Arc aggiungendo ogni curva singolarmente alla Section."""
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


def subtract_body(work_part, target_body, tool_body, name=None):
    """Sottrae esplicitamente tool_body da target_body con doppio meccanismo NXOpen."""
    try:
        builder = work_part.Features.CreateBooleanBuilderUsingCollector(NXOpen.Features.BooleanFeature.Null)
        builder.Type = NXOpen.Features.Feature.BooleanType.Subtract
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
        builder.Operation = NXOpen.Features.Feature.BooleanType.Subtract
        feat = builder.CommitFeature()
        if name:
            feat.SetName(name)
        builder.Destroy()
        return target_body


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


def v_cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def v_norm(a):
    L = math.sqrt(v_dot(a, a))
    return (a[0] / L, a[1] / L, a[2] / L)


def make_rect_curves_3d(work_part, center, u_vec, v_vec, half_u, half_v):
    """Crea 4 linee chiuse rettangolari nello spazio 3D."""
    p1 = v_add(center, v_add(v_scale(u_vec, +half_u), v_scale(v_vec, +half_v)))
    p2 = v_add(center, v_add(v_scale(u_vec, -half_u), v_scale(v_vec, +half_v)))
    p3 = v_add(center, v_add(v_scale(u_vec, -half_u), v_scale(v_vec, -half_v)))
    p4 = v_add(center, v_add(v_scale(u_vec, +half_u), v_scale(v_vec, -half_v)))
    pts = [NXOpen.Point3d(*p) for p in (p1, p2, p3, p4)]
    return [
        create_line_2pt(work_part, pts[0], pts[1]),
        create_line_2pt(work_part, pts[1], pts[2]),
        create_line_2pt(work_part, pts[2], pts[3]),
        create_line_2pt(work_part, pts[3], pts[0]),
    ]


# ==============================================================================
# COMPONENT BUILDERS
# ==============================================================================

def build_crankweb_curves(work_part, x_plane, crank_z, throw_radius, theta_rad, r_cheek, r_cw):
    """
    Genera il profilo 2D chiuso di una maschetta/contrappeso F1 nel piano YZ a quota x_plane:
    - Semicerchio superiore attorno al perno di biella (raggio r_cheek)
    - Fianchi rastremati
    - Ventaglio contrappeso opposto al perno (raggio r_cw, semi-apertura 52°)
    theta_rad = 0 punta lungo +Z; +pi/4 punta verso la bancata LH (+Y, +Z).
    """
    ep_y, ep_z = math.sin(theta_rad), math.cos(theta_rad)
    et_y, et_z = math.cos(theta_rad), -math.sin(theta_rad)

    def to_3d(t, p):
        return NXOpen.Point3d(
            float(x_plane),
            float(t * et_y + p * ep_y),
            float(crank_z + t * et_z + p * ep_z)
        )

    alpha = math.radians(52.0)
    t_cw = r_cw * math.sin(alpha)
    p_cw = -r_cw * math.cos(alpha)

    # Punti chiave del contorno chiuso
    p_cheek_pos = to_3d(+r_cheek, throw_radius)
    p_cheek_top = to_3d(0.0, throw_radius + r_cheek)
    p_cheek_neg = to_3d(-r_cheek, throw_radius)

    p_cw_neg = to_3d(-t_cw, p_cw)
    p_cw_bot = to_3d(0.0, -r_cw)
    p_cw_pos = to_3d(+t_cw, p_cw)

    c1 = create_arc_3pt(work_part, p_cheek_pos, p_cheek_top, p_cheek_neg)
    c2 = create_line_2pt(work_part, p_cheek_neg, p_cw_neg)
    c3 = create_arc_3pt(work_part, p_cw_neg, p_cw_bot, p_cw_pos)
    c4 = create_line_2pt(work_part, p_cw_pos, p_cheek_pos)
    return [c1, c2, c3, c4]


def build_flat_plane_crankshaft(session, work_part, params):
    """Costruisce l'albero motore monolitico Flat-Plane 180° (schema UDDU) con contrappesi Knife-Edge."""
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
    BOOL_SUB = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract

    zc = params["crank_z"]
    r_throw = params["stroke"] / 2.0
    main_dia = params["main_dia"]
    pin_dia = params["pin_dia"]
    r_cw = params["cw_radius"]
    web_t = params["web_thick"]
    pitch = params["pitch"]
    x_cyl1_lh = params["x_cyl1_lh"]
    bank_off = params["bank_offset"]
    base_theta = math.radians(params["crank_angle_deg"])

    # Centri longitudinali dei 4 perni di manovella (condivisi tra LH e RH)
    throw_x = [x_cyl1_lh + bank_off / 2.0 + i * pitch for i in range(4)]
    # Schema Flat-Plane F1 UDDU: 0°, 180°, 180°, 0° rispetto a base_theta
    throw_angles = [base_theta, base_theta + math.pi, base_theta + math.pi, base_theta]

    # Mezza luce perno tra le maschette = 20.1 mm (totale 40.2 mm per 2 bielle da 19.6 mm)
    half_pin_clear = bank_off + 0.1  # 20.1 mm

    # 1. Codolo anteriore comando pompe (base body)
    main_clear_len = pitch - 2.0 * half_pin_clear - 2.0 * web_t  # 27.8 mm
    main_centers = [
        throw_x[0] - pitch / 2.0,
        (throw_x[0] + throw_x[1]) / 2.0,
        (throw_x[1] + throw_x[2]) / 2.0,
        (throw_x[2] + throw_x[3]) / 2.0,
        throw_x[3] + pitch / 2.0,
    ]
    x_snout_start = main_centers[0] - main_clear_len / 2.0 - 34.0  # ~26.6 mm
    crank_body = create_cyl(
        work_part, (x_snout_start, 0.0, zc), (1.0, 0.0, 0.0),
        34.0, 38.0, BOOL_CREATE, None, "CRANK_FRONT_SNOUT"
    )

    # 2. Costruzione sequenziale continua fronte->retro (garantisce intersezione booleana al 100%)
    # Primo perno di banco (Main 1) unito al codolo anteriore
    crank_body = create_cyl(
        work_part, (main_centers[0] - main_clear_len / 2.0 - 2.5, 0.0, zc), (1.0, 0.0, 0.0),
        main_dia, main_clear_len + 5.0, BOOL_UNITE, crank_body, "CRANK_MAIN_JRN_1"
    )

    r_cheek = pin_dia / 2.0 + 5.5  # 24.5 mm
    for i in range(4):
        xt = throw_x[i]
        th = throw_angles[i]
        pin_y = r_throw * math.sin(th)
        pin_z = zc + r_throw * math.cos(th)

        x_web_L = xt - half_pin_clear - web_t
        x_web_R = xt + half_pin_clear

        # Maschetta Sinistra (entra nel perno di banco precedente)
        curves_L_in = build_crankweb_curves(work_part, x_web_L, zc, r_throw, th, r_cheek, r_cw - 3.5)
        crank_body = extrude_closed_curves(
            session, work_part, curves_L_in, (1.0, 0.0, 0.0), 0.0, 3.5,
            BOOL_UNITE, crank_body, f"CRANK_WEB_{i + 1}_L_CHEEK_IN"
        )
        curves_L_core = build_crankweb_curves(work_part, x_web_L + 2.0, zc, r_throw, th, r_cheek, r_cw)
        crank_body = extrude_closed_curves(
            session, work_part, curves_L_core, (1.0, 0.0, 0.0), 0.0, web_t - 4.0,
            BOOL_UNITE, crank_body, f"CRANK_WEB_{i + 1}_L_BLADE"
        )
        curves_L_out = build_crankweb_curves(work_part, x_web_L + web_t - 3.5, zc, r_throw, th, r_cheek, r_cw - 3.5)
        crank_body = extrude_closed_curves(
            session, work_part, curves_L_out, (1.0, 0.0, 0.0), 0.0, 3.5,
            BOOL_UNITE, crank_body, f"CRANK_WEB_{i + 1}_L_CHEEK_OUT"
        )

        # Perno di biella condiviso LH+RH (entra di 3 mm nelle due maschette)
        crank_body = create_cyl(
            work_part, (xt - half_pin_clear - 3.0, pin_y, pin_z), (1.0, 0.0, 0.0),
            pin_dia, 2.0 * half_pin_clear + 6.0, BOOL_UNITE, crank_body, f"CRANK_PIN_{i + 1}"
        )

        # Maschetta Destra (entra nel perno di biella appena creato)
        curves_R_in = build_crankweb_curves(work_part, x_web_R, zc, r_throw, th, r_cheek, r_cw - 3.5)
        crank_body = extrude_closed_curves(
            session, work_part, curves_R_in, (1.0, 0.0, 0.0), 0.0, 3.5,
            BOOL_UNITE, crank_body, f"CRANK_WEB_{i + 1}_R_CHEEK_IN"
        )
        curves_R_core = build_crankweb_curves(work_part, x_web_R + 2.0, zc, r_throw, th, r_cheek, r_cw)
        crank_body = extrude_closed_curves(
            session, work_part, curves_R_core, (1.0, 0.0, 0.0), 0.0, web_t - 4.0,
            BOOL_UNITE, crank_body, f"CRANK_WEB_{i + 1}_R_BLADE"
        )
        curves_R_out = build_crankweb_curves(work_part, x_web_R + web_t - 3.5, zc, r_throw, th, r_cheek, r_cw - 3.5)
        crank_body = extrude_closed_curves(
            session, work_part, curves_R_out, (1.0, 0.0, 0.0), 0.0, 3.5,
            BOOL_UNITE, crank_body, f"CRANK_WEB_{i + 1}_R_CHEEK_OUT"
        )

        # Perno di banco successivo (Main 2..5)
        xm_next = main_centers[i + 1]
        crank_body = create_cyl(
            work_part, (xm_next - main_clear_len / 2.0 - 2.5, 0.0, zc), (1.0, 0.0, 0.0),
            main_dia, main_clear_len + 5.0, BOOL_UNITE, crank_body, f"CRANK_MAIN_JRN_{i + 2}"
        )

    # 4. Spallamento ingranaggio MGU-K posteriore + Flangia volano ultraleggera
    x_rear_main_end = main_centers[4] + main_clear_len / 2.0  # ~492.4 mm
    crank_body = create_cyl(
        work_part, (x_rear_main_end - 2.0, 0.0, zc), (1.0, 0.0, 0.0),
        64.0, 20.0, BOOL_UNITE, crank_body, "CRANK_MGUK_GEAR_HUB"
    )
    x_flange = x_rear_main_end + 16.0  # ~508.4 mm
    crank_body = create_cyl(
        work_part, (x_flange, 0.0, zc), (1.0, 0.0, 0.0),
        86.0, 16.0, BOOL_UNITE, crank_body, "CRANK_REAR_FLANGE"
    )

    # 6 fori assiali di alleggerimento sulla flangia posteriore
    for k in range(6):
        ang = math.radians(k * 60.0)
        hy = 31.0 * math.cos(ang)
        hz = zc + 31.0 * math.sin(ang)
        crank_body = create_cyl(
            work_part, (x_flange - 2.0, hy, hz), (1.0, 0.0, 0.0),
            13.0, 22.0, BOOL_SUB, crank_body, f"CRANK_FLANGE_LIGHT_HOLE_{k + 1}"
        )

    # 5. Gallerie assiali di alleggerimento (albero cavo Ø20 mm + 4 perni cavi Ø18 mm)
    crank_body = create_cyl(
        work_part, (x_snout_start - 2.0, 0.0, zc), (1.0, 0.0, 0.0),
        20.0, (x_flange + 20.0) - x_snout_start, BOOL_SUB, crank_body, "CRANK_CENTER_LIGHT_BORE"
    )
    for i in range(4):
        xt = throw_x[i]
        th = throw_angles[i]
        pin_y = r_throw * math.sin(th)
        pin_z = zc + r_throw * math.cos(th)
        span = half_pin_clear + web_t + 2.0
        crank_body = create_cyl(
            work_part, (xt - span, pin_y, pin_z), (1.0, 0.0, 0.0),
            18.0, 2.0 * span, BOOL_SUB, crank_body, f"CRANK_PIN_LIGHT_BORE_{i + 1}"
        )

    style_bodies(session, [crank_body], layer=20, color=201, translucency=0)
    return crank_body, throw_angles


def build_hbeam_conrod(session, work_part, label, p_big, p_small, params):
    """Costruisce una biella in Titanio Ti-6Al-4V con fusto ad H orientata esattamente tra p_big e p_small."""
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
    BOOL_SUB = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract

    rod_w = params["rod_width"]          # 19.6 mm
    big_od = params["rod_big_od"]        # 53.0 mm
    small_od = params["rod_small_od"]    # 27.0 mm
    pin_dia = params["pin_dia"]          # 38.0 mm
    wrist_dia = params["wrist_dia"]      # 18.0 mm
    rod_len = params["conrod_len"]       # 120.0 mm

    ex = (1.0, 0.0, 0.0)
    er = v_norm(v_sub(p_small, p_big))
    ew = v_norm(v_cross(ex, er))

    # 1. Occhio testa di biella (Big-End)
    rod_body = create_cyl(
        work_part, v_add(p_big, v_scale(ex, -rod_w / 2.0)), ex,
        big_od, rod_w, BOOL_CREATE, None, f"ROD_{label}_BIGEND"
    )

    # Spallamenti bulloni cappello testa di biella
    bolt_rect = make_rect_curves_3d(
        work_part, v_add(p_big, v_scale(ex, -7.5)), er, ew, 10.5, big_od / 2.0 + 3.2
    )
    rod_body = extrude_closed_curves(
        session, work_part, bolt_rect, ex, 0.0, 15.0,
        BOOL_UNITE, rod_body, f"ROD_{label}_BOLT_BOSSES"
    )

    # 2. Fusto rastremato unito PRIMA alla testa di biella, poi occhio piede di biella in cima
    beam_w = 15.6
    r1, r2 = 18.0, rod_len - 6.0
    hw1, hw2 = 13.2, 8.6

    def rod_pt(x_off, r_pos, w_pos):
        p = v_add(p_big, v_add(v_scale(ex, x_off), v_add(v_scale(er, r_pos), v_scale(ew, w_pos))))
        return NXOpen.Point3d(*p)

    b_pts = [
        rod_pt(-beam_w / 2.0, r1, +hw1),
        rod_pt(-beam_w / 2.0, r2, +hw2),
        rod_pt(-beam_w / 2.0, r2, -hw2),
        rod_pt(-beam_w / 2.0, r1, -hw1),
    ]
    beam_curves = [
        create_line_2pt(work_part, b_pts[0], b_pts[1]),
        create_line_2pt(work_part, b_pts[1], b_pts[2]),
        create_line_2pt(work_part, b_pts[2], b_pts[3]),
        create_line_2pt(work_part, b_pts[3], b_pts[0]),
    ]
    rod_body = extrude_closed_curves(
        session, work_part, beam_curves, ex, 0.0, beam_w,
        BOOL_UNITE, rod_body, f"ROD_{label}_SHANK"
    )

    # 3. Occhio piede di biella (Small-End) unito al fusto appena estruso
    rod_body = create_cyl(
        work_part, v_add(p_small, v_scale(ex, -rod_w / 2.0)), ex,
        small_od, rod_w, BOOL_UNITE, rod_body, f"ROD_{label}_SMALLEND"
    )

    # 4. Tasche laterali H-Beam su entrambi i fianchi (+X e -X), anima centrale = 4.6 mm
    pr1 = big_od / 2.0 + 4.5
    pr2 = rod_len - small_od / 2.0 - 4.5
    phw1, phw2 = 9.0, 4.8
    pocket_depth = (beam_w - 4.6) / 2.0  # 5.5 mm per lato

    for side_s, x_start, x_end in (
        ("NEGX", -beam_w / 2.0 - 1.0, pocket_depth + 1.0),
        ("POSX", +beam_w / 2.0 - pocket_depth, pocket_depth + 1.0),
    ):
        p_pts = [
            rod_pt(x_start, pr1, +phw1),
            rod_pt(x_start, pr2, +phw2),
            rod_pt(x_start, pr2, -phw2),
            rod_pt(x_start, pr1, -phw1),
        ]
        p_curves = [
            create_line_2pt(work_part, p_pts[0], p_pts[1]),
            create_line_2pt(work_part, p_pts[1], p_pts[2]),
            create_line_2pt(work_part, p_pts[2], p_pts[3]),
            create_line_2pt(work_part, p_pts[3], p_pts[0]),
        ]
        rod_body = extrude_closed_curves(
            session, work_part, p_curves, ex, 0.0, x_end,
            BOOL_SUB, rod_body, f"ROD_{label}_HPOCKET_{side_s}"
        )

    # 5. Alesature di precisione testa e piede di biella
    rod_body = create_cyl(
        work_part, v_add(p_big, v_scale(ex, -rod_w / 2.0 - 2.0)), ex,
        pin_dia + 0.08, rod_w + 4.0, BOOL_SUB, rod_body, f"ROD_{label}_BIG_BORE"
    )
    rod_body = create_cyl(
        work_part, v_add(p_small, v_scale(ex, -rod_w / 2.0 - 2.0)), ex,
        wrist_dia + 0.04, rod_w + 4.0, BOOL_SUB, rod_body, f"ROD_{label}_SMALL_BORE"
    )

    style_bodies(session, [rod_body], layer=21, color=49, translucency=0)
    return rod_body


def build_f1_slipper_piston_and_pin(session, work_part, label, p_wrist, u_cyl, params):
    """
    Costruisce un pistone F1 Slipper Box-in-Box con:
    - Cielo pistone con camera TJI centrale
    - 2 cave segmenti ultrasottili
    - Sottocielo alleggerito + scarichi laterali mantello (slipper)
    - Portapin interni distanziati attorno al piede di biella + spinotto cavo DLC
    """
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
    BOOL_SUB = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract

    p_dia = params["bore"] - 0.15       # 79.85 mm
    comp_h = params["piston_comp_h"]    # 20.6 mm
    skirt_drop = 14.4                   # mm sotto asse spinotto
    tot_h = comp_h + skirt_drop         # 35.0 mm
    wrist_dia = params["wrist_dia"]     # 18.0 mm

    ex = (1.0, 0.0, 0.0)
    ut = v_norm(v_cross(ex, u_cyl))     # direzione spinta/controspinta nel piano YZ

    p_bot = v_add(p_wrist, v_scale(u_cyl, -skirt_drop))
    p_top = v_add(p_wrist, v_scale(u_cyl, +comp_h))

    # 1. Cilindro esterno pistone
    piston_body = create_cyl(
        work_part, p_bot, u_cyl, p_dia, tot_h, BOOL_CREATE, None, f"PISTON_{label}_BASE"
    )

    # 2. Camera di combustione centrale TJI (incavo Ø38 mm × 3,0 mm sul cielo)
    piston_body = create_cyl(
        work_part, v_add(p_top, v_scale(u_cyl, -3.0)), u_cyl,
        38.0, 4.5, BOOL_SUB, piston_body, f"PISTON_{label}_TJI_BOWL"
    )

    # 3. 2 Cave segmenti F1 (fascia elastica compressione + raschiaolio)
    for g_idx, (from_top, groove_h, inner_d) in enumerate((
        (4.0, 1.0, p_dia - 5.8),
        (7.2, 1.2, p_dia - 6.2),
    )):
        g_orig = v_add(p_top, v_scale(u_cyl, -from_top - groove_h))
        ring_tool = create_cyl(
            work_part, g_orig, u_cyl, p_dia + 3.0, groove_h, BOOL_CREATE, None,
            f"PISTON_{label}_RING_TOOL_{g_idx + 1}"
        )
        ring_tool = create_cyl(
            work_part, v_add(g_orig, v_scale(u_cyl, -0.5)), u_cyl,
            inner_d, groove_h + 1.0, BOOL_SUB, ring_tool
        )
        piston_body = subtract_body(
            work_part, piston_body, ring_tool, f"PISTON_{label}_RING_GROOVE_{g_idx + 1}"
        )

    # 4. Svuotamento sottocielo (lascia spessore cielo 5.4 mm -> luce 1.7 mm sopra piede biella)
    cavity_h = tot_h - 5.4
    piston_body = create_cyl(
        work_part, v_add(p_bot, v_scale(u_cyl, -1.0)), u_cyl,
        p_dia - 13.0, cavity_h + 1.0, BOOL_SUB, piston_body, f"PISTON_{label}_UNDERCROWN"
    )

    # 5. Scarichi laterali mantello "Box-in-Box Slipper" sui due fianchi X (+/-X oltre ±23.5 mm)
    relief_h = tot_h - 10.2  # si ferma sotto la fascia raschiaolio
    for side_lbl, x_sign in (("POSX", +1.0), ("NEGX", -1.0)):
        cut_center = v_add(
            v_add(p_bot, v_scale(u_cyl, -1.0)),
            v_scale(ex, x_sign * 34.5)
        )
        cut_rect = make_rect_curves_3d(work_part, cut_center, ex, ut, 11.0, p_dia / 2.0 + 2.0)
        piston_body = extrude_closed_curves(
            session, work_part, cut_rect, u_cyl, 0.0, relief_h + 1.0,
            BOOL_SUB, piston_body, f"PISTON_{label}_SLIPPER_CUT_{side_lbl}"
        )

    # 6. Portapin interni (Pin Bosses): prima le colonne verticali dal sottocielo, poi i mozzi Ø27 mm
    for side_lbl, x_start in (("NEG", -24.5), ("POS", +10.2)):
        # Colonna verticale che penetra di 1.6 mm nel cielo pistone (comp_h - 5.4 = 15.2 -> arriva a +16.8)
        web_c = v_add(p_wrist, v_add(v_scale(ex, x_start + 7.15), v_scale(u_cyl, -2.0)))
        web_rect = make_rect_curves_3d(work_part, web_c, ex, ut, 7.15, 11.5)
        piston_body = extrude_closed_curves(
            session, work_part, web_rect, u_cyl, 0.0, (comp_h - 5.4) + 3.6,
            BOOL_UNITE, piston_body, f"PISTON_{label}_BOSSWEB_{side_lbl}"
        )
        piston_body = create_cyl(
            work_part, v_add(p_wrist, v_scale(ex, x_start)), ex,
            27.0, 14.3, BOOL_UNITE, piston_body, f"PISTON_{label}_PINBOSS_{side_lbl}"
        )

    # 7. Alesatura passante sede spinotto Ø18.02 mm
    piston_body = create_cyl(
        work_part, v_add(p_wrist, v_scale(ex, -42.0)), ex,
        wrist_dia + 0.02, 84.0, BOOL_SUB, piston_body, f"PISTON_{label}_PIN_BORE"
    )

    # 8. Spinotto cavo rivestito DLC (Ø18 OD / Ø11 ID × 49 mm)
    pin_len = 49.0
    pin_body = create_cyl(
        work_part, v_add(p_wrist, v_scale(ex, -pin_len / 2.0)), ex,
        wrist_dia, pin_len, BOOL_CREATE, None, f"WRISTPIN_{label}"
    )
    pin_body = create_cyl(
        work_part, v_add(p_wrist, v_scale(ex, -pin_len / 2.0 - 1.0)), ex,
        11.0, pin_len + 2.0, BOOL_SUB, pin_body, f"WRISTPIN_{label}_BORE"
    )

    style_bodies(session, [piston_body], layer=22, color=186, translucency=0)
    style_bodies(session, [pin_body], layer=23, color=211, translucency=0)
    return piston_body, pin_body


# ==============================================================================
# MAIN JOURNAL ENTRY POINT
# ==============================================================================

def main():
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    if work_part is None:
        log(session, "[ERRORE] Nessuna parte attiva. Crea una parte vuota in millimetri (01A_Rotating_Assembly.prt).")
        return

    if work_part.PartUnits != NXOpen.BasePart.Units.Millimeters:
        log(session, "[ERRORE] La parte attiva non è in MILLIMETRI. Crea una parte in mm prima di eseguire lo script.")
        return

    mark_id = session.SetUndoMark(
        NXOpen.Session.MarkVisibility.Visible,
        "F1_2030_V8_Create_01A_Rotating_Assembly"
    )

    log(session, "=== F1 2030 V8 Power Unit — Creazione 01A_Rotating_Assembly ===")

    # 1. EXPRESSIONS PARAMETRICHE
    log(session, "1/4 - Creazione Expressions cinematiche e dimensionali...")
    set_or_create_expression(work_part, "ICE_Bore", "80.0", "MilliMeter")
    set_or_create_expression(work_part, "ICE_Stroke", "53.0", "MilliMeter")
    set_or_create_expression(work_part, "ICE_Pitch", "101.0", "MilliMeter")
    set_or_create_expression(work_part, "ICE_V_Angle", "90.0", "Degrees")
    set_or_create_expression(work_part, "ICE_Half_V", "ICE_V_Angle / 2", "Degrees")
    set_or_create_expression(work_part, "ICE_Deck_Height", "168.0", "MilliMeter")
    set_or_create_expression(work_part, "ICE_Conrod_Len", "120.0", "MilliMeter")
    set_or_create_expression(work_part, "ICE_Bank_Offset", "20.0", "MilliMeter")
    set_or_create_expression(work_part, "Crank_Z", "90.0", "MilliMeter")
    set_or_create_expression(work_part, "X_Cyl1_LH", "115.0", "MilliMeter")

    set_or_create_expression(work_part, "Crank_Angle_Deg", "45.0", "Degrees")
    set_or_create_expression(work_part, "Crank_Main_Dia", "45.0", "MilliMeter")
    set_or_create_expression(work_part, "Crank_Pin_Dia", "38.0", "MilliMeter")
    set_or_create_expression(work_part, "Crank_CW_Radius", "56.0", "MilliMeter")
    set_or_create_expression(work_part, "Crank_Web_Thick", "16.5", "MilliMeter")

    set_or_create_expression(work_part, "Rod_Width", "19.6", "MilliMeter")
    set_or_create_expression(work_part, "Rod_BigEnd_OD", "53.0", "MilliMeter")
    set_or_create_expression(work_part, "Rod_SmallEnd_OD", "27.0", "MilliMeter")
    set_or_create_expression(work_part, "Piston_Comp_H", "20.6", "MilliMeter")
    set_or_create_expression(work_part, "Piston_Pin_Dia", "18.0", "MilliMeter")
    set_or_create_expression(work_part, "Crank_Max_Sweep_R", "57.0", "MilliMeter")

    session.UpdateManager.DoUpdate(mark_id)

    def val(name):
        return work_part.Expressions.FindObject(name).Value

    params = {
        "bore": val("ICE_Bore"),
        "stroke": val("ICE_Stroke"),
        "pitch": val("ICE_Pitch"),
        "half_v": val("ICE_Half_V"),
        "deck_h": val("ICE_Deck_Height"),
        "conrod_len": val("ICE_Conrod_Len"),
        "bank_offset": val("ICE_Bank_Offset"),
        "crank_z": val("Crank_Z"),
        "x_cyl1_lh": val("X_Cyl1_LH"),
        "crank_angle_deg": val("Crank_Angle_Deg"),
        "main_dia": val("Crank_Main_Dia"),
        "pin_dia": val("Crank_Pin_Dia"),
        "cw_radius": val("Crank_CW_Radius"),
        "web_thick": val("Crank_Web_Thick"),
        "rod_width": val("Rod_Width"),
        "rod_big_od": val("Rod_BigEnd_OD"),
        "rod_small_od": val("Rod_SmallEnd_OD"),
        "piston_comp_h": val("Piston_Comp_H"),
        "wrist_dia": val("Piston_Pin_Dia"),
    }

    # 2. ALBERO MOTORE FLAT-PLANE 180° (Layer 20)
    log(session, "2/4 - Costruzione Albero Motore Flat-Plane 180° Knife-Edge (Layer 20)...")
    _, throw_angles = build_flat_plane_crankshaft(session, work_part, params)

    # 3 & 4. 8 BIELLE H-BEAM (Layer 21) + 8 PISTONI TJI & SPINOTTI (Layer 22-23)
    log(session, "3/4 - Costruzione 8 Bielle Ti-6Al-4V H-Beam (Layer 21)...")
    log(session, "4/4 - Costruzione 8 Pistoni Slipper TJI + Spinotti DLC (Layer 22-23)...")

    half_v_rad = math.radians(params["half_v"])
    u_lh = (0.0, +math.sin(half_v_rad), math.cos(half_v_rad))
    u_rh = (0.0, -math.sin(half_v_rad), math.cos(half_v_rad))
    r_throw = params["stroke"] / 2.0
    L_rod = params["conrod_len"]
    zc = params["crank_z"]

    for i in range(4):
        cyl_num = i + 1
        th = throw_angles[i]
        ry = r_throw * math.sin(th)
        rz = r_throw * math.cos(th)
        r_vec = (0.0, ry, rz)

        for bank_lbl, x_cyl, u_cyl in (
            (f"LH_{cyl_num}", params["x_cyl1_lh"] + i * params["pitch"], u_lh),
            (f"RH_{cyl_num}", params["x_cyl1_lh"] + params["bank_offset"] + i * params["pitch"], u_rh),
        ):
            # Cinematica esatta manovella-biella
            p_par = v_dot(r_vec, u_cyl)
            p_perp_sq = max(0.0, r_throw * r_throw - p_par * p_par)
            s_wrist = p_par + math.sqrt(L_rod * L_rod - p_perp_sq)

            p_big = (x_cyl, ry, zc + rz)
            p_wrist = (x_cyl, s_wrist * u_cyl[1], zc + s_wrist * u_cyl[2])

            build_hbeam_conrod(session, work_part, bank_lbl, p_big, p_wrist, params)
            build_f1_slipper_piston_and_pin(session, work_part, bank_lbl, p_wrist, u_cyl, params)

    # Attiva visibilità su tutti i layer del manovellismo
    for lyr in (20, 21, 22, 23):
        work_part.Layers.SetState(lyr, NXOpen.Layer.State.Selectable)

    session.UpdateManager.DoUpdate(mark_id)
    work_part.ModelingViews.WorkView.Fit()

    log(session, "=== COMPLETATO: 01A_Rotating_Assembly generato con successo (25 corpi solidi)! ===")
    log(session, "Layer 20: Albero Flat-Plane | Layer 21: Bielle Ti-6Al-4V | Layer 22: Pistoni TJI | Layer 23: Spinotti DLC")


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
                "Errore NXOpen 01A", NXOpen.NXMessageBox.DialogType.Error, _err
            )
        except Exception:
            pass
