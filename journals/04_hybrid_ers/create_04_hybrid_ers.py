# -*- coding: utf-8 -*-
"""
F1 2030 V8 Power Unit (2.1L Twin-Turbo Hot-V)
Module: 04_HYBRID_ERS_ASM (04_Hybrid_ERS_MGUK.prt)
Target: Siemens NX 2412 (Python NXOpen, Millimeters)

Descrizione:
    Genera l'intero sottosistema ibrido F1 2030 (200 kW / 800 V / ~2,5 MJ)
    perfettamente incastonato nella culla sul fianco sinistro di 01B e nella
    cellula di sopravvivenza davanti alla paratia X = 0:
    - Layer 50 (Carbonio & CNC Argento) — MGU-K 200 kW a Flusso Assiale + Trasmissione:
        * Statore/carter "Pancake" Ø180 × 102 mm incastrato nei 2 anelli di 01B (455, +275, 145)
        * 6 alette di raffreddamento radiali centrali CNC a vista tra gli anelli
        * Tunnel albero posteriore + Cascata Ingranaggi CNC a 3 stadi sulla faccia cambio (X = 540..562)
    - Layer 51 (Antracite, Rosso HV & Blu Deutsch) — Inverter SiC + Busbar HV:
        * Inverter 200 kW al Carburo di Silicio imbullonato sul fronte MGU-K (X = 332..404)
        * 2 Busbar rigide schermate Alta Tensione lungo il fianco LH basso fino a X = -36 mm
        * Connettori rapidi HV motorsport (tipo Deutsch/Souriau) blu anodizzato
    - Layer 52 (Batteria 800V Aperta — Celle a Vista!) — Energy Store ~2,5 MJ:
        * Vasca strutturale in carbonio (X = -460..-36, Y = ±175, Z = 22..126 mm)
        * 6 Moduli di Celle Pouch Ultra-High-Power 800V (griglia 2×3, 216S) blu metallizzato
        * 5 Piastre di raffreddamento dielettrico CNC in alluminio + Busbar serie interne HV
        * Unità BMS / IMD / Contattori HV posteriore con passanti Deutsch
    - Layer 53 (Toggle ON/OFF con Ctrl+L!) — Coperchio Superiore Carbonio Energy Store:
        * Spegni Layer 53 per aprire la batteria e mostrare tutti e 6 i moduli Pouch 800V!

Prerequisito in NX 2412:
    Aprire una nuova parte vuota in MILLIMETRI salvata come '04_Hybrid_ERS_MGUK.prt'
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


def create_block(work_part, origin_xyz, sizes_xyz,
                 bool_type=NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create,
                 target_body=None, name=None):
    """Crea un parallelepipedo nativo allineato agli assi FIA (origin_xyz, dx, dy, dz)."""
    builder = work_part.Features.CreateBlockFeatureBuilder(NXOpen.Features.Feature.Null)
    try:
        builder.Type = NXOpen.Features.BlockFeatureBuilder.Types.OriginAndEdgeLengths
    except Exception:
        pass
    builder.SetOriginAndLengths(
        NXOpen.Point3d(float(origin_xyz[0]), float(origin_xyz[1]), float(origin_xyz[2])),
        f"{float(sizes_xyz[0]):.6f}",
        f"{float(sizes_xyz[1]):.6f}",
        f"{float(sizes_xyz[2]):.6f}",
    )
    builder.BooleanOption.Type = bool_type
    if target_body is not None and bool_type != NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create:
        builder.BooleanOption.SetTargetBodies([target_body])

    feat = builder.CommitFeature()
    if name:
        feat.SetName(name)
    builder.Destroy()

    bodies = list(feat.GetBodies())
    return bodies[0] if bodies else target_body


# ==============================================================================
# 3D G1-TANGENT PIPE ROUTER (for Shielded Rigid HV Busbars)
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


def create_routed_busbar(session, work_part, waypoints, bend_r, outer_dia, name):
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
# SUBSYSTEM BUILDERS (04_HYBRID_ERS_MGUK)
# ==============================================================================

def build_mguk_and_gear_train(session, work_part, p):
    """
    Layer 50:
    - MGU-K 200 kW a Flusso Assiale ("Pancake") Ø180 × 102 mm nella culla 01B
    - 6 alette radiali centrali CNC a vista tra gli anelli della culla
    - Cascata Ingranaggi CNC a 3 stadi sulla faccia cambio X = 540.5..562.5 mm
    """
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
    BOOL_SUB = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract

    mx, my, mz = p["mguk_x"], p["mguk_y"], p["mguk_z"]  # (455, 275, 145)
    m_dia = p["mguk_dia"]                                # 180.0 mm
    zc = p["crank_z"]                                    # 90.0 mm

    # 1. Carter statore MGU-K in Carbonio/Antracite (X = 404..506 mm -> infilato nei 2 anelli 01B!)
    mguk = create_cyl(
        work_part, (mx - 51.0, my, mz), (1.0, 0.0, 0.0),
        m_dia, 102.0, BOOL_CREATE, None, "ERS_MGUK_STATOR_HOUSING"
    )
    # 6 Alette anulari CNC di raffreddamento esposte nella finestra centrale tra i 2 anelli (X = 424..486)
    for k in range(6):
        xf = 425.0 + k * 11.0
        mguk = create_cyl(
            work_part, (xf, my, mz), (1.0, 0.0, 0.0),
            m_dia + 9.0, 4.5, BOOL_UNITE, mguk, f"ERS_MGUK_COOLING_FIN_{k + 1}"
        )
    # Fondello posteriore + tunnel albero di trasmissione fino alla cascata ingranaggi (X = 504..544)
    mguk = create_cyl(
        work_part, (mx + 49.0, my, mz), (1.0, 0.0, 0.0),
        62.0, 40.0, BOOL_UNITE, mguk, "ERS_MGUK_REAR_SHAFT_TUNNEL"
    )
    style_bodies(session, [mguk], layer=50, color=201, translucency=0)

    # 2. Cascata Ingranaggi Posteriore CNC Argento (X = 540.5..562.5 mm, sulla faccia cambio!)
    x_gt = 540.5
    gt_t = 22.0
    # 3 tamburi ingranaggi (MGU-K -> Idler -> Albero Motore) + 2 ponti sovrapposti
    gear = create_cyl(
        work_part, (x_gt, my, mz), (1.0, 0.0, 0.0),
        112.0, gt_t, BOOL_CREATE, None, "ERS_GEAR_MGUK_DRUM"
    )
    for g_lbl, gy, gz, gdia in (
        ("BRIDGE_1", 208.5, 131.5, 86.0),
        ("IDLER_DRUM", 142.0, 118.0, 104.0),
        ("BRIDGE_2", 71.0, 104.0, 86.0),
        ("CRANK_PTO_DRUM", 0.0, zc, 102.0),
    ):
        gear = create_cyl(
            work_part, (x_gt, gy, gz), (1.0, 0.0, 0.0),
            gdia, gt_t, BOOL_UNITE, gear, f"ERS_GEAR_{g_lbl}"
        )

    # 3 Coperchi cuscinetti posteriori in rilievo + passaggio centrale albero cambio Ø56 mm
    for c_lbl, gy, gz, cdia in (
        ("MGUK_CAP", my, mz, 54.0),
        ("IDLER_CAP", 142.0, 118.0, 46.0),
        ("CRANK_PTO_COLLAR", 0.0, zc, 74.0),
    ):
        gear = create_cyl(
            work_part, (x_gt + gt_t - 2.0, gy, gz), (1.0, 0.0, 0.0),
            cdia, 7.0, BOOL_UNITE, gear, f"ERS_GEAR_{c_lbl}"
        )
    gear = create_cyl(
        work_part, (x_gt - 2.0, 0.0, zc), (1.0, 0.0, 0.0),
        52.0, gt_t + 12.0, BOOL_SUB, gear, "ERS_GEAR_CRANK_OUTPUT_BORE"
    )
    style_bodies(session, [gear], layer=50, color=49, translucency=0)
    return mguk, gear


def build_sic_inverter_and_hv_busbars(session, work_part, p):
    """
    Layer 51:
    - Inverter SiC 200 kW integrato sul fronte MGU-K (X = 332..404, Y = 278, Z = 132, Ø132 mm)
    - 2 Busbar Rigide Schermate HV (+ / -) dal fronte Inverter fino alla batteria (X = -36 mm)
    - Connettori rapidi HV Motorsport (Deutsch/Souriau) blu anodizzato
    """
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite

    # 1. Modulo Inverter al Carburo di Silicio (SiC) 800V imbullonato sul fronte MGU-K
    inv_y, inv_z = 278.0, 132.0
    inv = create_cyl(
        work_part, (332.0, inv_y, inv_z), (1.0, 0.0, 0.0),
        132.0, 73.0, BOOL_CREATE, None, "ERS_SIC_INVERTER_BODY"
    )
    # 4 Alette di dissipazione CNC sulla calotta inverter
    for k in range(4):
        inv = create_cyl(
            work_part, (342.0 + k * 14.0, inv_y, inv_z), (1.0, 0.0, 0.0),
            138.0, 4.0, BOOL_UNITE, inv, f"ERS_SIC_FIN_{k + 1}"
        )
    # Scatola terminale HV anteriore lato interno
    inv = create_block(
        work_part, (324.0, 224.0, 88.0), (26.0, 42.0, 62.0),
        BOOL_UNITE, inv, "ERS_SIC_HV_TERMINAL_BOX"
    )
    style_bodies(session, [inv], layer=51, color=201, translucency=0)

    # 2. Due Busbar Rigide Schermate Alta Tensione (Rosso/Arancio HV color=186) + Connettori Deutsch Blu (color=211)
    busbars = []
    connectors = []
    for lbl, zb in (("POS", 104.0), ("NEG", 128.0)):
        wp_hv = [
            (326.0, 240.0, zb),
            (278.0, 198.0, zb),
            (48.0, 195.0, zb),
            (-42.0, 105.0, zb),
        ]
        bb = create_routed_busbar(
            session, work_part, wp_hv, 28.0, 15.0, f"ERS_HV_BUSBAR_{lbl}"
        )
        busbars.append(bb)

        # Connettore rapido Deutsch lato Inverter (X = 312..326)
        c_inv = create_cyl(
            work_part, (314.0, 238.0, zb), (1.0, 0.0, 0.0),
            23.0, 14.0, BOOL_CREATE, None, f"ERS_HV_DEUTSCH_INV_{lbl}"
        )
        # Passante stagno Deutsch sulla paratia monoscocca / ingresso Energy Store (X = -46..-28)
        c_es = create_cyl(
            work_part, (-44.0, 105.0, zb), (1.0, 0.0, 0.0),
            24.0, 18.0, BOOL_CREATE, None, f"ERS_HV_DEUTSCH_ES_{lbl}"
        )
        connectors.extend([c_inv, c_es])

    style_bodies(session, busbars, layer=51, color=186, translucency=0)
    style_bodies(session, connectors, layer=51, color=211, translucency=0)
    return inv, busbars, connectors


def build_energy_store_pouch_800v(session, work_part, p):
    """
    Layer 52 (Energy Store Aperto — 6 Moduli Celle Pouch 800V + Piastre Dielettriche CNC + BMS/IMD):
    - Posizionato in cellula di sopravvivenza davanti a X = 0: X = -460..-36, Y = ±175, Z = 22..138 mm
    Layer 53 (Coperchio Superiore Strutturale Carbonio — spegnibile con Ctrl+L!):
    """
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
    BOOL_SUB = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract

    x_min, x_max = -460.0, -36.0   # lunghezza 424 mm
    y_half = 175.0                 # larghezza 350 mm
    z_bot, z_tub_top = 22.0, 126.0 # altezza vasca 104 mm (+ 12 mm coperchio -> Z_top = 138 mm)

    # 1. Vasca Strutturale Inferiore in Fibra di Carbonio (aperta in alto!)
    tub = create_block(
        work_part, (x_min, -y_half, z_bot), (x_max - x_min, 2.0 * y_half, z_tub_top - z_bot),
        BOOL_CREATE, None, "ERS_ES_CARBON_TUB_OUTER"
    )
    # Flangia perimetrale superiore imbullonata
    tub = create_block(
        work_part, (x_min - 6.0, -y_half - 6.0, z_tub_top - 10.0),
        ((x_max - x_min) + 12.0, 2.0 * y_half + 12.0, 10.0),
        BOOL_UNITE, tub, "ERS_ES_CARBON_TUB_FLANGE"
    )
    # Svuotamento interno vasca (pareti e fondo 6 mm -> vano celle X=-454..-92, Y=-169..+169, Z=28..130)
    tub = create_block(
        work_part, (x_min + 6.0, -y_half + 6.0, z_bot + 6.0),
        ((x_max - x_min) - 12.0, 2.0 * y_half - 12.0, (z_tub_top - z_bot) + 4.0),
        BOOL_SUB, tub, "ERS_ES_CARBON_TUB_CAVITY"
    )
    style_bodies(session, [tub], layer=52, color=201, translucency=0)

    # 2. 6 Moduli di Celle Pouch Ultra-High-Power 800V (griglia 2 file Y × 3 colonne X = 216S!)
    pouch_modules = []
    cooling_plates = []
    # 3 colonne X: [-446..-344], [-334..-232], [-222..-120] (102 mm ciascuna + 10 mm piastre dielettriche!)
    x_cols = (-446.0, -334.0, -222.0)
    y_rows = (-158.0, +10.0)  # 2 file da 148 mm ciascuna (spina centrale di raffreddamento 20 mm!)

    for ci, xm in enumerate(x_cols):
        for ri, ym in enumerate(y_rows):
            mod = create_block(
                work_part, (xm, ym, z_bot + 8.0), (102.0, 148.0, 84.0),
                BOOL_CREATE, None, f"ERS_ES_POUCH_MOD_{ci + 1}_{ri + 1}"
            )
            pouch_modules.append(mod)

    # 5 Piastre di Raffreddamento Dielettrico CNC Argento (1 spina centrale + 4 divisori trasversali)
    spine_plate = create_block(
        work_part, (-450.0, -6.0, z_bot + 7.0), (336.0, 12.0, 86.0),
        BOOL_CREATE, None, "ERS_ES_DIELECTRIC_SPINE_PLATE"
    )
    cooling_plates.append(spine_plate)
    for p_idx, xp in enumerate((-452.0, -342.0, -230.0, -118.0)):
        div_plate = create_block(
            work_part, (xp, -164.0, z_bot + 7.0), (6.0, 328.0, 86.0),
            BOOL_CREATE, None, f"ERS_ES_DIELECTRIC_DIV_PLATE_{p_idx + 1}"
        )
        cooling_plates.append(div_plate)

    # Unità BMS + IMD (Insulation Monitoring Device) + Contattori HV nella baia posteriore (-108..-44)
    bms_box = create_block(
        work_part, (-108.0, -152.0, z_bot + 10.0), (62.0, 304.0, 76.0),
        BOOL_CREATE, None, "ERS_ES_BMS_IMD_UNIT"
    )
    cooling_plates.append(bms_box)

    # 3. Busbar interne di collegamento serie 800V sopra i 6 moduli Pouch (Rosso/Rame HV color=186)
    hv_links = []
    z_bar = z_bot + 93.0  # appoggiate in testa ai moduli (Z = 115..121 mm, sotto il coperchio a 126 mm!)
    # 2 barre longitudinali + ponticelli trasversali serie
    for s_idx, yb in enumerate((-90.0, +76.0)):
        bar = create_block(
            work_part, (-420.0, yb, z_bar), (330.0, 14.0, 6.0),
            BOOL_CREATE, None, f"ERS_ES_INTERNAL_HV_BAR_{s_idx + 1}"
        )
        hv_links.append(bar)
    front_bridge = create_block(
        work_part, (-420.0, -90.0, z_bar + 1.0), (16.0, 180.0, 5.0),
        BOOL_CREATE, None, "ERS_ES_INTERNAL_SERIES_BRIDGE"
    )
    hv_links.append(front_bridge)

    style_bodies(session, pouch_modules, layer=52, color=211, translucency=0)
    style_bodies(session, cooling_plates, layer=52, color=49, translucency=0)
    style_bodies(session, hv_links, layer=52, color=186, translucency=0)

    # 4. Coperchio Superiore Strutturale Carbonio su Layer 53 dedicato (spegnibile con Ctrl+L!)
    lid = create_block(
        work_part, (x_min - 6.0, -y_half - 6.0, z_tub_top),
        ((x_max - x_min) + 12.0, 2.0 * y_half + 12.0, 8.0),
        BOOL_CREATE, None, "ERS_ES_CARBON_LID_PLATE"
    )
    # 3 Nervature longitudinali di irrigidimento strutturale sul coperchio
    for r_idx, yr in enumerate((-115.0, -10.0, +95.0)):
        lid = create_block(
            work_part, (x_min + 10.0, yr, z_tub_top + 6.0),
            ((x_max - x_min) - 20.0, 20.0, 6.0),
            BOOL_UNITE, lid, f"ERS_ES_CARBON_LID_RIB_{r_idx + 1}"
        )
    style_bodies(session, [lid], layer=53, color=201, translucency=0)


# ==============================================================================
# MAIN JOURNAL ENTRY POINT
# ==============================================================================

def main():
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    if work_part is None:
        log(session, "[ERRORE] Crea una parte vuota in millimetri (04_Hybrid_ERS_MGUK.prt).")
        return

    if work_part.PartUnits != NXOpen.BasePart.Units.Millimeters:
        log(session, "[ERRORE] La parte attiva non è in MILLIMETRI.")
        return

    mark_id = session.SetUndoMark(
        NXOpen.Session.MarkVisibility.Visible,
        "F1_2030_V8_Create_04_Hybrid_ERS_MGUK"
    )

    log(session, "=== F1 2030 V8 Power Unit — Creazione 04_Hybrid_ERS_MGUK ===")

    # 0. PULIZIA AUTOMATICA EVENTUALI FEATURE PRECEDENTI
    old_feats = [
        f for f in work_part.Features
        if not isinstance(f, NXOpen.Features.DatumCsys)
    ]
    if old_feats:
        log(session, f"0/4 - Rimozione automatica {len(old_feats)} feature precedenti...")
        del_mark = session.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "Clean_Old_04")
        session.UpdateManager.ClearErrorList()
        session.UpdateManager.AddObjectsToDeleteList(old_feats)
        session.UpdateManager.DoUpdate(del_mark)

    # 1. EXPRESSIONS PARAMETRICHE
    log(session, "1/4 - Creazione Expressions sistema ibrido 200 kW / 800 V...")
    set_or_create_expression(work_part, "Crank_Z", "90.0", "MilliMeter")
    set_or_create_expression(work_part, "MGUK_X", "455.0", "MilliMeter")
    set_or_create_expression(work_part, "MGUK_Y", "275.0", "MilliMeter")
    set_or_create_expression(work_part, "MGUK_Z", "145.0", "MilliMeter")
    set_or_create_expression(work_part, "MGUK_Dia", "180.0", "MilliMeter")
    set_or_create_expression(work_part, "ERS_Voltage_V", "800.0", "")
    set_or_create_expression(work_part, "ERS_Power_kW", "200.0", "")

    session.UpdateManager.DoUpdate(mark_id)

    def val(name):
        return work_part.Expressions.FindObject(name).Value

    params = {
        "crank_z": val("Crank_Z"),
        "mguk_x": val("MGUK_X"),
        "mguk_y": val("MGUK_Y"),
        "mguk_z": val("MGUK_Z"),
        "mguk_dia": val("MGUK_Dia"),
    }

    # 2. MGU-K 200 kW FLUSSO ASSIALE + CASCATA INGRANAGGI POSTERIORE (Layer 50)
    log(session, "2/4 - Costruzione MGU-K 200 kW Flusso Assiale + Cascata Ingranaggi CNC (Layer 50)...")
    build_mguk_and_gear_train(session, work_part, params)

    # 3. INVERTER SiC INTEGRATO + 2 BUSBAR RIGIDE HV + CONNETTORI DEUTSCH (Layer 51)
    log(session, "3/4 - Costruzione Inverter SiC + 2 Busbar HV Schermate + Deutsch (Layer 51)...")
    build_sic_inverter_and_hv_busbars(session, work_part, params)

    # 4. ENERGY STORE 800V (6 MODULI POUCH 216S + PIASTRE DIELETTRICHE + COPERCHIO) (Layer 52-53)
    log(session, "4/4 - Costruzione Energy Store 800V 6 Moduli Pouch (Layer 52) + Coperchio Carbonio (Layer 53)...")
    build_energy_store_pouch_800v(session, work_part, params)

    for lyr in (50, 51, 52, 53):
        work_part.Layers.SetState(lyr, NXOpen.Layer.State.Selectable)

    session.UpdateManager.DoUpdate(mark_id)
    work_part.ModelingViews.WorkView.Fit()

    log(session, "=== COMPLETATO: 04_Hybrid_ERS_MGUK generato con successo! ===")
    log(session, "Tip: spegni Layer 53 con Ctrl+L per aprire il coperchio carbonio e vedere i 6 moduli Pouch 800V!")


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
                "Errore NXOpen 04", NXOpen.NXMessageBox.DialogType.Error, _err
            )
        except Exception:
            pass
