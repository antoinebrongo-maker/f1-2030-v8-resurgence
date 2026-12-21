# -*- coding: utf-8 -*-
"""
F1 2030 V8 Power Unit (2.1L Twin-Turbo Hot-V)
Module: 01C_Cylinder_Heads_TopEnd (ICE Core)
Target: Siemens NX 2412 (Python NXOpen, Millimeters)

Descrizione:
    Genera la parte superiore completa del motore termico V8 90° (Reverse-Flow Hot-V)
    perfettamente accoppiata ai piani Closed-Deck (168,0 mm) di 01B_Crankcase_Block_TopOpt:
    - Layer 26 (Argento CNC, color=49) — 2x Teste Cilindri DOHC Pneumatiche (LH & RH):
        * Corpo ultra-ribassato (54 mm) con carter anteriore cascata ingranaggi
        * 8 Flange e condotti di SCARICO INTERNI nella V (Hot-V) Ø33 mm puntati verso i 2 turbo
        * 8 Flange e condotti di ASPIRAZIONE ESTERNI sdoppiati/ovali sui fianchi
        * 8 Camere di combustione Pent-Roof + 20 fori passanti prigionieri testa
        * Vasche superiori alberi a camme + gola centrale TJI
    - Layer 27 (Carbonio Antracite, color=201) — 2x Coperchi Punterie Strutturali in Carbonio:
        * Doppia calotta aerodinamica camme aspirazione/scarico con gola centrale aperta
    - Layer 28 (Blu Motorsport, color=211) — Sistema TJI 500 bar & Valvole Pneumatiche:
        * 8 Torrette centrali Pre-Camera TJI + Iniettori diretti e-fuel
        * 2 Rail alta pressione (500 bar) collegati alle torrette + 2 Regolatori Azoto N2

Prerequisito in NX 2412:
    Aprire una nuova parte vuota in MILLIMETRI salvata come '01C_Cylinder_Heads_TopEnd.prt'.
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
# COORDINATE HELPERS
# ==============================================================================

def v_add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def v_scale(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def bank_pt(x, r, t, crank_z, u_bank, t_bank):
    """
    Coordinate locali bancata -> (X, Y, Z) FIA:
      r = distanza lungo l'asse cilindro dall'albero motore (Deck = 168.0 mm)
      t = scostamento trasversale (+t verso fianco ESTERNO aspirazione, -t verso INTERNO Hot-V)
    """
    base = (x, 0.0, crank_z)
    return v_add(base, v_add(v_scale(u_bank, r), v_scale(t_bank, t)))


# ==============================================================================
# BUILDER PER SINGOLA BANCATA (TESTA + COPERCHIO CARBONIO + SISTEMA TJI/N2)
# ==============================================================================

def build_bank_top_end(session, work_part, lbl, x_off, u_b, t_b, p):
    BOOL_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    BOOL_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
    BOOL_SUB = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract

    zc = p["crank_z"]
    deck_r = p["deck_h"]          # 168.0 mm
    head_h = p["head_h"]          # 54.0 mm -> top testa r = 222.0 mm
    cover_h = p["cover_h"]        # 24.0 mm -> top coperchio r = 246.0 mm
    pitch = p["pitch"]            # 101.0 mm
    bore = p["bore"]              # 80.0 mm
    x_cyl1 = p["x_cyl1_lh"] + x_off

    x_start = 50.0 + x_off        # combacia al decimo con 01B (LH: 50..492, RH: 70..512)
    x_end = 492.0 + x_off
    r_top = deck_r + head_h       # 222.0 mm
    t_in_neg = v_scale(t_b, -1.0) # vettore che punta DENTRO la V a 90° (scarico Hot-V)

    # --------------------------------------------------------------------------
    # A. TESTA CILINDRI DOHC PNEUMATICA REVERSE-FLOW HOT-V (Layer 26, color=49)
    # --------------------------------------------------------------------------
    head_profile = [
        bank_pt(x_start, deck_r, -56.0, zc, u_b, t_b),
        bank_pt(x_start, deck_r + 24.0, -58.0, zc, u_b, t_b),
        bank_pt(x_start, r_top, -53.5, zc, u_b, t_b),
        bank_pt(x_start, r_top, +54.5, zc, u_b, t_b),
        bank_pt(x_start, deck_r + 26.0, +60.0, zc, u_b, t_b),
        bank_pt(x_start, deck_r, +56.0, zc, u_b, t_b),
    ]
    head = extrude_polygon_3d(
        session, work_part, head_profile, (1.0, 0.0, 0.0), 0.0, x_end - x_start,
        BOOL_CREATE, None, f"HEAD_{lbl}_MAIN_CASTING"
    )

    # Carter anteriore cascata ingranaggi distribuzione (X = 26.5 .. x_start + 6.0)
    chest_profile = [
        bank_pt(26.5, deck_r + 1.0, -46.0, zc, u_b, t_b),
        bank_pt(26.5, r_top - 0.5, -46.0, zc, u_b, t_b),
        bank_pt(26.5, r_top - 0.5, +48.0, zc, u_b, t_b),
        bank_pt(26.5, deck_r + 1.0, +48.0, zc, u_b, t_b),
    ]
    head = extrude_polygon_3d(
        session, work_part, chest_profile, (1.0, 0.0, 0.0), 0.0, (x_start + 6.0) - 26.5,
        BOOL_UNITE, head, f"HEAD_{lbl}_TIMING_CHEST"
    )

    # 4 Flange Scarico INTERNE (Hot-V) + 4 Flange Aspirazione ESTERNE
    for i in range(4):
        xc = x_cyl1 + i * pitch

        # Boss scarico interno Hot-V (parte da t=-44 dentro la testa fino a t=-67 mm)
        exh_orig = bank_pt(xc, deck_r + 23.0, -44.0, zc, u_b, t_b)
        head = create_cyl(
            work_part, exh_orig, t_in_neg, 44.0, 23.0,
            BOOL_UNITE, head, f"HEAD_{lbl}_EXH_BOSS_{i + 1}"
        )
        # Flangia lavorata prigionieri scarico (parte da t=-48 ben dentro la testa fino a t=-68.5 mm!)
        exh_pad = [
            bank_pt(xc - 28.0, deck_r + 14.0, -48.0, zc, u_b, t_b),
            bank_pt(xc - 28.0, deck_r + 32.0, -48.0, zc, u_b, t_b),
            bank_pt(xc + 28.0, deck_r + 32.0, -48.0, zc, u_b, t_b),
            bank_pt(xc + 28.0, deck_r + 14.0, -48.0, zc, u_b, t_b),
        ]
        head = extrude_polygon_3d(
            session, work_part, exh_pad, t_in_neg, 0.0, 20.5,
            BOOL_UNITE, head, f"HEAD_{lbl}_EXH_FLANGE_{i + 1}"
        )

        # Flangia aspirazione esterna ovale/sdoppiata (da t=+48 dentro la testa fino a t=+70 mm)
        int_pad = [
            bank_pt(xc - 35.0, deck_r + 12.0, +48.0, zc, u_b, t_b),
            bank_pt(xc - 35.0, deck_r + 38.0, +48.0, zc, u_b, t_b),
            bank_pt(xc + 35.0, deck_r + 38.0, +48.0, zc, u_b, t_b),
            bank_pt(xc + 35.0, deck_r + 12.0, +48.0, zc, u_b, t_b),
        ]
        head = extrude_polygon_3d(
            session, work_part, int_pad, t_b, 0.0, 22.0,
            BOOL_UNITE, head, f"HEAD_{lbl}_INT_FLANGE_{i + 1}"
        )

    # Svuotamenti superiori: 2 vasche alberi a camme (sopra i condotti) + gola centrale TJI
    for tray_lbl, ta, tb, r_floor in (
        ("EXH_CAM", -43.0, -17.0, r_top - 11.0),
        ("INT_CAM", +17.0, +44.0, r_top - 11.0),
        ("TJI_VALLEY", -12.5, +12.5, r_top - 20.0),
    ):
        tray_pts = [
            bank_pt(x_start + 12.0, r_floor, ta, zc, u_b, t_b),
            bank_pt(x_start + 12.0, r_top + 2.0, ta, zc, u_b, t_b),
            bank_pt(x_start + 12.0, r_top + 2.0, tb, zc, u_b, t_b),
            bank_pt(x_start + 12.0, r_floor, tb, zc, u_b, t_b),
        ]
        head = extrude_polygon_3d(
            session, work_part, tray_pts, (1.0, 0.0, 0.0), 0.0, (x_end - x_start) - 24.0,
            BOOL_SUB, head, f"HEAD_{lbl}_{tray_lbl}_TROUGH"
        )

    # Lavorazioni camere combustione, condotti scarico/aspirazione, sedi TJI e 10 prigionieri testa
    for i in range(4):
        xc = x_cyl1 + i * pitch

        # Camera di combustione Pent-Roof sul piano deck (Ø78.5 × 4.5 mm)
        comb_orig = bank_pt(xc, deck_r - 1.0, 0.0, zc, u_b, t_b)
        head = create_cyl(
            work_part, comb_orig, u_b, bore - 1.5, 5.5,
            BOOL_SUB, head, f"HEAD_{lbl}_CHAMBER_{i + 1}"
        )

        # Pozzetto centrale passante Pre-Camera TJI (Ø14 mm)
        tji_bore_orig = bank_pt(xc, deck_r - 2.0, 0.0, zc, u_b, t_b)
        head = create_cyl(
            work_part, tji_bore_orig, u_b, 14.0, head_h + 6.0,
            BOOL_SUB, head, f"HEAD_{lbl}_TJI_WELL_{i + 1}"
        )

        # Condotto di scarico interno Hot-V Ø31 mm + 2 fori prigionieri M6
        exh_cut = bank_pt(xc, deck_r + 23.0, -18.0, zc, u_b, t_b)
        head = create_cyl(
            work_part, exh_cut, t_in_neg, 31.0, 54.0,
            BOOL_SUB, head, f"HEAD_{lbl}_EXH_PORT_{i + 1}"
        )
        for s_idx, dx_s in enumerate((-22.0, +22.0)):
            stud_o = bank_pt(xc + dx_s, deck_r + 23.0, -71.0, zc, u_b, t_b)
            head = create_cyl(
                work_part, stud_o, t_b, 6.5, 16.0,
                BOOL_SUB, head, f"HEAD_{lbl}_EXH_STUD_{i + 1}_{s_idx + 1}"
            )

        # Doppio condotto di aspirazione esterno (2 × Ø24.0 mm per le 2 valvole aspirazione)
        for p_idx, dx_p in enumerate((-16.5, +16.5)):
            int_cut = bank_pt(xc + dx_p, deck_r + 25.0, +18.0, zc, u_b, t_b)
            head = create_cyl(
                work_part, int_cut, t_b, 24.0, 56.0,
                BOOL_SUB, head, f"HEAD_{lbl}_INT_PORT_{i + 1}_{p_idx + 1}"
            )

    # 10 Fori passanti prigionieri testa perfettamente allineati a 01B (ts = ±45.0 mm)
    for k in range(5):
        xs = x_cyl1 - pitch / 2.0 + k * pitch
        for side_s, ts in (("OUT", +45.0), ("IN", -45.0)):
            orig_s = bank_pt(xs, deck_r - 2.0, ts, zc, u_b, t_b)
            head = create_cyl(
                work_part, orig_s, u_b, 10.2, head_h + 6.0,
                BOOL_SUB, head, f"HEAD_{lbl}_STUD_HOLE_{k + 1}_{side_s}"
            )

    style_bodies(session, [head], layer=26, color=49, translucency=0)

    # --------------------------------------------------------------------------
    # B. COPERCHIO PUNTERIE STRUTTURALE IN CARBONIO (Layer 27, color=201)
    # --------------------------------------------------------------------------
    cov_base_pts = [
        bank_pt(26.5, r_top, -51.0, zc, u_b, t_b),
        bank_pt(26.5, r_top + 6.5, -51.0, zc, u_b, t_b),
        bank_pt(26.5, r_top + 6.5, +53.0, zc, u_b, t_b),
        bank_pt(26.5, r_top, +53.0, zc, u_b, t_b),
    ]
    cover = extrude_polygon_3d(
        session, work_part, cov_base_pts, (1.0, 0.0, 0.0), 0.0, x_end - 26.5,
        BOOL_CREATE, None, f"CAMCOVER_CARBON_{lbl}_BASE"
    )

    # Doppia calotta aerodinamica sopra gli alberi a camme (leggero step di 0.5 mm agli estremi)
    for dome_lbl, ta1, ta2, tb2, tb1 in (
        ("EXH_DOME", -49.0, -42.0, -21.0, -15.0),
        ("INT_DOME", +15.0, +21.0, +44.0, +51.0),
    ):
        dome_pts = [
            bank_pt(27.0, r_top + 3.0, ta1, zc, u_b, t_b),
            bank_pt(27.0, r_top + cover_h, ta2, zc, u_b, t_b),
            bank_pt(27.0, r_top + cover_h, tb2, zc, u_b, t_b),
            bank_pt(27.0, r_top + 3.0, tb1, zc, u_b, t_b),
        ]
        cover = extrude_polygon_3d(
            session, work_part, dome_pts, (1.0, 0.0, 0.0), 0.0, (x_end - 0.5) - 27.0,
            BOOL_UNITE, cover, f"CAMCOVER_CARBON_{lbl}_{dome_lbl}"
        )

    # Apertura centrale a tutta lunghezza (margine netto di 2 mm dalle basi delle cupole camme)
    open_valley_pts = [
        bank_pt(x_start + 12.0, r_top - 2.0, -13.0, zc, u_b, t_b),
        bank_pt(x_start + 12.0, r_top + cover_h + 4.0, -13.0, zc, u_b, t_b),
        bank_pt(x_start + 12.0, r_top + cover_h + 4.0, +13.0, zc, u_b, t_b),
        bank_pt(x_start + 12.0, r_top - 2.0, +13.0, zc, u_b, t_b),
    ]
    cover = extrude_polygon_3d(
        session, work_part, open_valley_pts, (1.0, 0.0, 0.0), 0.0, (x_end - x_start) - 24.0,
        BOOL_SUB, cover, f"CAMCOVER_CARBON_{lbl}_TJI_WINDOW"
    )

    style_bodies(session, [cover], layer=27, color=201, translucency=0)

    # --------------------------------------------------------------------------
    # C. TORRETTE TJI + RAIL E-FUEL 500 BAR + REGOLATORE AZOTO N2 (Layer 28, color=211)
    # --------------------------------------------------------------------------
    rail_orig = bank_pt(x_start + 16.0, r_top + 26.0, +9.0, zc, u_b, t_b)
    tji_sys = create_cyl(
        work_part, rail_orig, (1.0, 0.0, 0.0), 12.0, (x_end - x_start) - 32.0,
        BOOL_CREATE, None, f"TJI_EFUEL_RAIL_500BAR_{lbl}"
    )

    for i in range(4):
        xc = x_cyl1 + i * pitch
        stub_orig = bank_pt(xc, r_top + 26.0, -2.0, zc, u_b, t_b)
        tji_sys = create_cyl(
            work_part, stub_orig, t_b, 8.0, 11.0,
            BOOL_UNITE, tji_sys, f"TJI_FUEL_STUB_{lbl}_{i + 1}"
        )
        cap_orig = bank_pt(xc, r_top + 10.0, 0.0, zc, u_b, t_b)
        tji_sys = create_cyl(
            work_part, cap_orig, u_b, 21.0, 21.0,
            BOOL_UNITE, tji_sys, f"TJI_COIL_CAP_{lbl}_{i + 1}"
        )
        stem_orig = bank_pt(xc, r_top - 20.0, 0.0, zc, u_b, t_b)
        tji_sys = create_cyl(
            work_part, stem_orig, u_b, 15.0, 35.0,
            BOOL_UNITE, tji_sys, f"TJI_TOWER_STEM_{lbl}_{i + 1}"
        )

    # Regolatore pressione Azoto (N2) distribuzione pneumatica sulla cuffia anteriore
    n2_orig = bank_pt(40.0 + 0.5 * x_off, r_top + 6.5, 0.0, zc, u_b, t_b)
    n2_reg = create_cyl(
        work_part, n2_orig, u_b, 24.0, 26.0,
        BOOL_CREATE, None, f"PNEUMATIC_N2_REGULATOR_{lbl}"
    )

    style_bodies(session, [tji_sys, n2_reg], layer=28, color=211, translucency=0)
    return head, cover, tji_sys, n2_reg


# ==============================================================================
# MAIN JOURNAL ENTRY POINT
# ==============================================================================

def main():
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    if work_part is None:
        log(session, "[ERRORE] Nessuna parte attiva. Crea una parte vuota in millimetri (01C_Cylinder_Heads_TopEnd.prt).")
        return

    if work_part.PartUnits != NXOpen.BasePart.Units.Millimeters:
        log(session, "[ERRORE] La parte attiva non è in MILLIMETRI. Crea una parte in mm prima di eseguire lo script.")
        return

    mark_id = session.SetUndoMark(
        NXOpen.Session.MarkVisibility.Visible,
        "F1_2030_V8_Create_01C_Cylinder_Heads_TopEnd"
    )

    log(session, "=== F1 2030 V8 Power Unit — Creazione 01C_Cylinder_Heads_TopEnd ===")

    # 1. EXPRESSIONS PARAMETRICHE
    log(session, "1/3 - Creazione Expressions teste cilindri Reverse-Flow Hot-V...")
    set_or_create_expression(work_part, "ICE_Bore", "80.0", "MilliMeter")
    set_or_create_expression(work_part, "ICE_Pitch", "101.0", "MilliMeter")
    set_or_create_expression(work_part, "ICE_V_Angle", "90.0", "Degrees")
    set_or_create_expression(work_part, "ICE_Half_V", "ICE_V_Angle / 2", "Degrees")
    set_or_create_expression(work_part, "ICE_Deck_Height", "168.0", "MilliMeter")
    set_or_create_expression(work_part, "ICE_Bank_Offset", "20.0", "MilliMeter")
    set_or_create_expression(work_part, "Crank_Z", "90.0", "MilliMeter")
    set_or_create_expression(work_part, "X_Cyl1_LH", "115.0", "MilliMeter")

    set_or_create_expression(work_part, "Head_Casting_Height", "54.0", "MilliMeter")
    set_or_create_expression(work_part, "CamCover_Height", "24.0", "MilliMeter")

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
        "head_h": val("Head_Casting_Height"),
        "cover_h": val("CamCover_Height"),
    }

    half_v_rad = math.radians(params["half_v"])
    s45, c45 = math.sin(half_v_rad), math.cos(half_v_rad)
    u_lh, t_lh = (0.0, +s45, +c45), (0.0, +c45, -s45)
    u_rh, t_rh = (0.0, -s45, +c45), (0.0, -c45, -s45)

    # 2. BANCATA SINISTRA (LH, +Y)
    log(session, "2/3 - Costruzione Testa DOHC Hot-V + Coperchio Carbonio + TJI Bancata LH...")
    build_bank_top_end(session, work_part, "LH", 0.0, u_lh, t_lh, params)

    # 3. BANCATA DESTRA (RH, -Y, sfalsata +20 mm)
    log(session, "3/3 - Costruzione Testa DOHC Hot-V + Coperchio Carbonio + TJI Bancata RH...")
    build_bank_top_end(session, work_part, "RH", params["bank_offset"], u_rh, t_rh, params)

    for lyr in (26, 27, 28):
        work_part.Layers.SetState(lyr, NXOpen.Layer.State.Selectable)

    session.UpdateManager.DoUpdate(mark_id)
    work_part.ModelingViews.WorkView.Fit()

    log(session, "=== COMPLETATO: 01C_Cylinder_Heads_TopEnd generato con successo (8 corpi solidi)! ===")
    log(session, "Layer 26: Teste DOHC Hot-V | Layer 27: Coperchi Carbonio | Layer 28: TJI 500bar & Azoto N2")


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
                "Errore NXOpen 01C", NXOpen.NXMessageBox.DialogType.Error, _err
            )
        except Exception:
            pass
