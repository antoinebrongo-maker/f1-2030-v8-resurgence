# -*- coding: utf-8 -*-
"""
F1 2030 V8 Power Unit (2.1L Twin-Turbo Hot-V)
Module: 00_MASTER_SKELETON
Target: Siemens NX 2412 (Python NXOpen, Millimeters)

Descrizione:
    Genera lo scheletro parametrico master (Top-Down Design) della Power Unit:
    - Expressions parametriche complete (ICE, Hot-V Twin-Turbo, MGU-K Opzione A)
    - Sistema di piani e assi associativi (CSYS destro FIA: +X retrotreno, +Y LH, +Z alto)
    - 8 assi cilindri (4 LH + 4 RH con interasse 101 mm e sfalsamento 20 mm)
    - Piani deck a 168 mm per entrambe le bancate a 90°
    - Assi Twin-Turbo dentro la V (Hot-V) e asse MGU-K sul fianco sinistro basso
    - Volumi di ingombro di riferimento su Layer 90 (translucidi) per verifica packaging

Prerequisito in NX 2412:
    Aprire una nuova parte vuota in MILLIMETRI salvata come '00_MASTER_SKELETON.prt'.
"""

import math
import traceback
import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities
import NXOpen.Layer


# ==============================================================================
# UTILITY FUNCTIONS (NX 2412 Robust Helpers)
# ==============================================================================

def log(session, message):
    """Scrive un messaggio nella Listing Window di NX."""
    lw = session.ListingWindow
    if not lw.IsOpen:
        lw.Open()
    lw.WriteFullline(str(message))


def get_unit(work_part, unit_name):
    """Restituisce l'oggetto NXOpen.Unit richiesto ('MilliMeter', 'Degrees', o Null)."""
    if not unit_name:
        return NXOpen.Unit.Null
    return work_part.UnitCollection.FindObject(unit_name)


def set_or_create_expression(work_part, name, rhs, unit_name="MilliMeter"):
    """Crea o aggiorna una Expression parametrica con unità esplicite."""
    unit = get_unit(work_part, unit_name)
    try:
        expr = work_part.Expressions.FindObject(name)
        work_part.Expressions.EditWithUnits(expr, unit, str(rhs))
        return expr
    except NXOpen.NXException:
        return work_part.Expressions.CreateWithUnits(f"{name}={rhs}", unit)


def set_feature_layer_and_display(session, feat, layer, color=None, translucency=None):
    """Assegna layer (e opzionalmente colore/translucenza ai corpi) di una feature."""
    objs = [o for o in feat.GetEntities() if isinstance(o, NXOpen.DisplayableObject)]
    if not objs:
        return
    disp_mod = session.DisplayManager.NewDisplayModification()
    disp_mod.ApplyToAllFaces = (color is not None or translucency is not None)
    disp_mod.ApplyToOwningParts = False
    disp_mod.NewLayer = layer
    if color is not None:
        disp_mod.NewColor = color
    if translucency is not None:
        disp_mod.NewTranslucency = translucency
    disp_mod.Apply(objs)
    disp_mod.Dispose()


def create_fixed_datum_plane(session, work_part, name, origin_xyz, normal_xyz, layer):
    """Crea un Datum Plane fisso tramite origine e normale."""
    builder = work_part.Features.CreateDatumPlaneBuilder(NXOpen.Features.Feature.Null)
    plane = builder.GetPlane()
    plane.SetMethod(NXOpen.PlaneTypes.MethodType.Fixed)
    plane.Origin = NXOpen.Point3d(*origin_xyz)
    plane.Normal = NXOpen.Vector3d(*normal_xyz)
    plane.SetUpdateOption(NXOpen.SmartObject.UpdateOption.WithinModeling)
    plane.Evaluate()

    feat = builder.CommitFeature()
    feat.SetName(name)
    builder.Destroy()

    set_feature_layer_and_display(session, feat, layer)
    return feat.DatumPlane


def create_offset_datum_plane(session, work_part, name, ref_plane, dist_formula, layer, flip=False):
    """Crea un Datum Plane parallelo a ref_plane guidato da una Expression."""
    builder = work_part.Features.CreateDatumPlaneBuilder(NXOpen.Features.Feature.Null)
    plane = builder.GetPlane()
    plane.SetMethod(NXOpen.PlaneTypes.MethodType.Distance)
    plane.SetGeometry([ref_plane])
    plane.SetFlip(False)
    plane.SetReverseSide(flip)
    plane.Expression.RightHandSide = str(dist_formula)
    plane.SetUpdateOption(NXOpen.SmartObject.UpdateOption.WithinModeling)
    plane.Evaluate()

    feat = builder.CommitFeature()
    feat.SetName(name)
    builder.Destroy()

    set_feature_layer_and_display(session, feat, layer)
    return feat.DatumPlane


def create_angled_datum_plane(session, work_part, name, ref_plane, through_axis, angle_formula, layer):
    """Crea un Datum Plane ruotato rispetto a ref_plane attorno a through_axis."""
    builder = work_part.Features.CreateDatumPlaneBuilder(NXOpen.Features.Feature.Null)
    plane = builder.GetPlane()
    plane.SetMethod(NXOpen.PlaneTypes.MethodType.Angle)
    plane.SetGeometry([ref_plane, through_axis])
    plane.SetFlip(False)
    plane.SetReverseSide(False)
    plane.Expression.RightHandSide = str(angle_formula)
    plane.SetUpdateOption(NXOpen.SmartObject.UpdateOption.WithinModeling)
    plane.Evaluate()

    feat = builder.CommitFeature()
    feat.SetName(name)
    builder.Destroy()

    set_feature_layer_and_display(session, feat, layer)
    return feat.DatumPlane


def create_intersection_datum_axis(session, work_part, name, plane1, plane2, layer):
    """Crea un Datum Axis associativo dall'intersezione di due Datum Plane."""
    builder = work_part.Features.CreateDatumAxisBuilder(NXOpen.Features.Feature.Null)
    builder.Type = NXOpen.Features.DatumAxisBuilder.Types.Intersection
    builder.Object1.Value = plane1
    builder.Object2.Value = plane2

    feat = builder.CommitFeature()
    feat.SetName(name)
    builder.Destroy()

    set_feature_layer_and_display(session, feat, layer)
    return feat.DatumAxis


def create_reference_cylinder(session, work_part, name, origin_xyz, dir_xyz, dia_formula, height_formula,
                              layer=90, color=186, translucency=65):
    """Crea un cilindro solido di riferimento (non unito) su Layer dedicato."""
    builder = work_part.Features.CreateCylinderBuilder(NXOpen.Features.Feature.Null)
    builder.Type = NXOpen.Features.CylinderBuilder.Types.AxisDiameterAndHeight
    builder.BooleanOption.Type = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create

    builder.Origin = NXOpen.Point3d(*origin_xyz)
    builder.Direction = NXOpen.Vector3d(*dir_xyz)
    builder.Diameter.RightHandSide = str(dia_formula)
    builder.Height.RightHandSide = str(height_formula)

    feat = builder.CommitFeature()
    feat.SetName(name)
    builder.Destroy()

    set_feature_layer_and_display(session, feat, layer, color=color, translucency=translucency)
    return feat


# ==============================================================================
# MAIN SKELETON BUILDER
# ==============================================================================

def main():
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    if work_part is None:
        log(session, "[ERRORE] Nessuna parte attiva. Crea una nuova parte vuota in millimetri (00_MASTER_SKELETON.prt).")
        return

    if work_part.PartUnits != NXOpen.BasePart.Units.Millimeters:
        log(session, "[ERRORE] La parte attiva non è in MILLIMETRI. Crea una parte in mm prima di eseguire lo script.")
        return

    mark_id = session.SetUndoMark(
        NXOpen.Session.MarkVisibility.Visible,
        "F1_2030_V8_Create_00_MASTER_SKELETON"
    )

    log(session, "=== F1 2030 V8 Power Unit — Creazione 00_MASTER_SKELETON ===")

    # --------------------------------------------------------------------------
    # 1. EXPRESSIONS PARAMETRICHE
    # --------------------------------------------------------------------------
    log(session, "1/6 - Creazione Expressions parametriche...")

    # ICE Core (FIA 2030 V8 2.1L)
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
    set_or_create_expression(work_part, "Block_Length", "540.0", "MilliMeter")

    # Twin-Turbo Hot-V (DEC-001)
    set_or_create_expression(work_part, "Turbo_X", "340.0", "MilliMeter")
    set_or_create_expression(work_part, "Turbo_Y_Offset", "72.0", "MilliMeter")
    set_or_create_expression(work_part, "Turbo_Z", "355.0", "MilliMeter")
    set_or_create_expression(work_part, "Turbo_Env_Dia", "126.0", "MilliMeter")
    set_or_create_expression(work_part, "Turbo_Env_Len", "135.0", "MilliMeter")

    # MGU-K Flusso Assiale — Opzione A: Fianco Sinistro Basso (DEC-002)
    set_or_create_expression(work_part, "MGUK_X", "455.0", "MilliMeter")
    set_or_create_expression(work_part, "MGUK_Y", "275.0", "MilliMeter")
    set_or_create_expression(work_part, "MGUK_Z", "145.0", "MilliMeter")
    set_or_create_expression(work_part, "MGUK_Dia", "180.0", "MilliMeter")
    set_or_create_expression(work_part, "MGUK_Len", "85.0", "MilliMeter")

    # Forza valutazione expressions
    session.UpdateManager.DoUpdate(mark_id)

    # --------------------------------------------------------------------------
    # 2. PIANI BASE & ASSE ALBERO MOTORE (Layer 10)
    # --------------------------------------------------------------------------
    log(session, "2/6 - Creazione piani base FIA e asse albero motore (Layer 10)...")

    pln_monocoque_x0 = create_fixed_datum_plane(
        session, work_part, "PLN_MONOCOQUE_X0", (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), layer=10
    )
    pln_center_y0 = create_fixed_datum_plane(
        session, work_part, "PLN_CENTER_Y0", (0.0, 0.0, 0.0), (0.0, 1.0, 0.0), layer=10
    )
    pln_ref_z0 = create_fixed_datum_plane(
        session, work_part, "PLN_REF_Z0", (0.0, 0.0, 0.0), (0.0, 0.0, 1.0), layer=10
    )

    pln_gearbox_rear = create_offset_datum_plane(
        session, work_part, "PLN_GEARBOX_REAR", pln_monocoque_x0, "Block_Length", layer=10
    )
    pln_crank_z = create_offset_datum_plane(
        session, work_part, "PLN_CRANK_Z", pln_ref_z0, "Crank_Z", layer=10
    )

    axis_crank = create_intersection_datum_axis(
        session, work_part, "AXIS_CRANK", pln_center_y0, pln_crank_z, layer=10
    )

    # --------------------------------------------------------------------------
    # 3. PIANI BANCATE (V 90°) E PIANI DECK (Layer 11)
    # --------------------------------------------------------------------------
    log(session, "3/6 - Creazione piani bancate LH/RH e piani deck a 168 mm (Layer 11)...")

    crank_dir = axis_crank.Direction
    sign_lh = "-" if crank_dir.X >= 0.0 else ""
    sign_rh = "" if crank_dir.X >= 0.0 else "-"

    pln_bank_lh = create_angled_datum_plane(
        session, work_part, "PLN_BANK_LH", pln_center_y0, axis_crank, f"{sign_lh}ICE_Half_V", layer=11
    )
    pln_bank_rh = create_angled_datum_plane(
        session, work_part, "PLN_BANK_RH", pln_center_y0, axis_crank, f"{sign_rh}ICE_Half_V", layer=11
    )

    pln_deck_base_lh = create_angled_datum_plane(
        session, work_part, "PLN_DECK_BASE_LH", pln_crank_z, axis_crank, f"{sign_lh}ICE_Half_V", layer=11
    )
    pln_deck_base_rh = create_angled_datum_plane(
        session, work_part, "PLN_DECK_BASE_RH", pln_crank_z, axis_crank, f"{sign_rh}ICE_Half_V", layer=11
    )

    # Garantisce che l'offset del deck vada verso l'alto (+Z)
    flip_lh = pln_deck_base_lh.Normal.Z < 0.0
    flip_rh = pln_deck_base_rh.Normal.Z < 0.0

    pln_deck_lh = create_offset_datum_plane(
        session, work_part, "PLN_DECK_LH", pln_deck_base_lh, "ICE_Deck_Height", layer=11, flip=flip_lh
    )
    pln_deck_rh = create_offset_datum_plane(
        session, work_part, "PLN_DECK_RH", pln_deck_base_rh, "ICE_Deck_Height", layer=11, flip=flip_rh
    )

    # --------------------------------------------------------------------------
    # 4. PIANI TRASVERSALI & 8 ASSI CILINDRI (Layer 11)
    # --------------------------------------------------------------------------
    log(session, "4/6 - Creazione 8 assi cilindri (4 LH + 4 RH, pitch 101 mm, offset 20 mm)...")

    for i in range(4):
        cyl_num = i + 1

        # Bancata Sinistra (LH, +Y)
        formula_x_lh = "X_Cyl1_LH" if i == 0 else f"X_Cyl1_LH + {i}*ICE_Pitch"
        pln_x_lh = create_offset_datum_plane(
            session, work_part, f"PLN_X_CYL_LH_{cyl_num}", pln_monocoque_x0, formula_x_lh, layer=11
        )
        create_intersection_datum_axis(
            session, work_part, f"AXIS_CYL_LH_{cyl_num}", pln_x_lh, pln_bank_lh, layer=11
        )

        # Bancata Destra (RH, -Y, sfalsata di +ICE_Bank_Offset)
        formula_x_rh = (
            "X_Cyl1_LH + ICE_Bank_Offset"
            if i == 0
            else f"X_Cyl1_LH + ICE_Bank_Offset + {i}*ICE_Pitch"
        )
        pln_x_rh = create_offset_datum_plane(
            session, work_part, f"PLN_X_CYL_RH_{cyl_num}", pln_monocoque_x0, formula_x_rh, layer=11
        )
        create_intersection_datum_axis(
            session, work_part, f"AXIS_CYL_RH_{cyl_num}", pln_x_rh, pln_bank_rh, layer=11
        )

    # --------------------------------------------------------------------------
    # 5. ASSI HOT-V TWIN-TURBO (Layer 12) & MGU-K OPZIONE A (Layer 13)
    # --------------------------------------------------------------------------
    log(session, "5/6 - Creazione assi Twin-Turbo Hot-V (Layer 12) e MGU-K LH (Layer 13)...")

    # Twin-Turbo Hot-V
    pln_turbo_z = create_offset_datum_plane(
        session, work_part, "PLN_TURBO_Z", pln_ref_z0, "Turbo_Z", layer=12
    )
    pln_turbo_y_lh = create_offset_datum_plane(
        session, work_part, "PLN_TURBO_Y_LH", pln_center_y0, "Turbo_Y_Offset", layer=12, flip=False
    )
    pln_turbo_y_rh = create_offset_datum_plane(
        session, work_part, "PLN_TURBO_Y_RH", pln_center_y0, "Turbo_Y_Offset", layer=12, flip=True
    )
    create_intersection_datum_axis(
        session, work_part, "AXIS_TURBO_LH", pln_turbo_z, pln_turbo_y_lh, layer=12
    )
    create_intersection_datum_axis(
        session, work_part, "AXIS_TURBO_RH", pln_turbo_z, pln_turbo_y_rh, layer=12
    )

    # MGU-K (Opzione A — fianco sinistro basso, asse parallelo a X)
    pln_mguk_z = create_offset_datum_plane(
        session, work_part, "PLN_MGUK_Z", pln_ref_z0, "MGUK_Z", layer=13
    )
    pln_mguk_y = create_offset_datum_plane(
        session, work_part, "PLN_MGUK_Y", pln_center_y0, "MGUK_Y", layer=13
    )
    create_intersection_datum_axis(
        session, work_part, "AXIS_MGUK", pln_mguk_z, pln_mguk_y, layer=13
    )

    # --------------------------------------------------------------------------
    # 6. VOLUMI DI INGOMBRO DI RIFERIMENTO (Layer 90 — Translucidi)
    # --------------------------------------------------------------------------
    log(session, "6/6 - Creazione volumi di ingombro di riferimento su Layer 90...")

    def val(expr_name):
        return work_part.Expressions.FindObject(expr_name).Value

    crank_z = val("Crank_Z")
    deck_h = val("ICE_Deck_Height")
    stroke = val("ICE_Stroke")
    pitch = val("ICE_Pitch")
    x_cyl1 = val("X_Cyl1_LH")
    bank_off = val("ICE_Bank_Offset")
    half_v_rad = math.radians(val("ICE_Half_V"))

    r_bdc = deck_h - stroke - 2.0
    sin_v = math.sin(half_v_rad)
    cos_v = math.cos(half_v_rad)

    # 8 volumi cilindrata (blu acciaio, color=130)
    for i in range(4):
        cyl_num = i + 1
        x_lh = x_cyl1 + i * pitch
        orig_lh = (x_lh, r_bdc * sin_v, crank_z + r_bdc * cos_v)
        create_reference_cylinder(
            session, work_part, f"ENV_CYL_LH_{cyl_num}", orig_lh, (0.0, sin_v, cos_v),
            "ICE_Bore", "ICE_Stroke", layer=90, color=130, translucency=65
        )
        x_rh = x_cyl1 + bank_off + i * pitch
        orig_rh = (x_rh, -r_bdc * sin_v, crank_z + r_bdc * cos_v)
        create_reference_cylinder(
            session, work_part, f"ENV_CYL_RH_{cyl_num}", orig_rh, (0.0, -sin_v, cos_v),
            "ICE_Bore", "ICE_Stroke", layer=90, color=130, translucency=65
        )

    # 2 volumi Micro-Turbo Hot-V (arancione, color=42)
    turbo_x0 = val("Turbo_X") - val("Turbo_Env_Len") / 2.0
    turbo_y = val("Turbo_Y_Offset")
    turbo_z = val("Turbo_Z")
    create_reference_cylinder(
        session, work_part, "ENV_TURBO_LH", (turbo_x0, turbo_y, turbo_z), (1.0, 0.0, 0.0),
        "Turbo_Env_Dia", "Turbo_Env_Len", layer=90, color=42, translucency=55
    )
    create_reference_cylinder(
        session, work_part, "ENV_TURBO_RH", (turbo_x0, -turbo_y, turbo_z), (1.0, 0.0, 0.0),
        "Turbo_Env_Dia", "Turbo_Env_Len", layer=90, color=42, translucency=55
    )

    # 1 volume MGU-K flusso assiale LH (verde/ciano, color=108)
    mguk_x0 = val("MGUK_X") - val("MGUK_Len") / 2.0
    mguk_y = val("MGUK_Y")
    mguk_z = val("MGUK_Z")
    create_reference_cylinder(
        session, work_part, "ENV_MGUK_LH", (mguk_x0, mguk_y, mguk_z), (1.0, 0.0, 0.0),
        "MGUK_Dia", "MGUK_Len", layer=90, color=108, translucency=55
    )

    # Rende visibili e selezionabili tutti i layer usati
    for lyr in (10, 11, 12, 13, 90):
        work_part.Layers.SetState(lyr, NXOpen.Layer.State.Selectable)

    # Aggiornamento finale e fit vista
    session.UpdateManager.DoUpdate(mark_id)
    work_part.ModelingViews.WorkView.Fit()

    log(session, "=== COMPLETATO: 00_MASTER_SKELETON generato con successo! ===")
    log(session, "Suggerimento: premi Ctrl+E per verificare le Expressions e Ctrl+L per gestire i Layer (10-13, 90).")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        _s = NXOpen.Session.GetSession()
        log(_s, "[ERRORE NXOpen] Eccezione durante l'esecuzione:")
        log(_s, traceback.format_exc())
