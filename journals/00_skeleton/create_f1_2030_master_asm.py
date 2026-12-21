# -*- coding: utf-8 -*-
"""
F1 2030 V8 Power Unit (2.1L Twin-Turbo Hot-V)
Module: F1_2030_V8_PU_ASM (Master Power Unit Assembly Builder)
Target: Siemens NX 2412 (Python NXOpen, Millimeters)

Descrizione:
    Assembla (o aggiorna senza duplicati!) la Power Unit completa su Origine Assoluta FIA
    cercando automaticamente in 'Documenti\\V8_CAD' e nei tab aperti di NX tutti i
    sottosistemi già generati:
    - 01A_Rotating_Assembly.prt      (Layer 20-23)
    - 01B_Crankcase_Block_TopOpt.prt (Layer 24-25)
    - 01C_Cylinder_Heads_TopEnd.prt  (Layer 26-28)
    - 02_Intake_Plenum_ChargeCooler.prt (Layer 40-42, quando disponibile)
    - 03_Turbo_Exhaust_HotV.prt      (Layer 30-32)
    - 04_Hybrid_ERS_MGUK.prt         (Layer 50-52, quando disponibile)
    - 05_Ancillaries_DrySump.prt     (Layer 60-62, quando disponibile)

Prerequisito in NX 2412:
    Creare o aprire 'F1_2030_V8_PU_ASM.prt' in 'Documenti\\V8_CAD' ed eseguire lo script.
    Puoi rilanciarlo ogni volta che aggiungi un nuovo modulo: salta quelli già montati
    e aggiunge solo i nuovi!
"""

import os
import traceback
import NXOpen
import NXOpen.Assemblies
import NXOpen.Layer


def log(session, message):
    lw = session.ListingWindow
    if not lw.IsOpen:
        lw.Open()
    lw.WriteFullline(str(message))


def get_existing_component_stems(work_part):
    """Restituisce l'insieme dei nomi parte già montati nell'assieme per evitare duplicati."""
    existing = set()
    root = work_part.ComponentAssembly.RootComponent
    if root is None:
        return existing
    for child in root.GetChildren():
        try:
            proto = child.Prototype
            if hasattr(proto, "FullPath") and proto.FullPath:
                stem = os.path.splitext(os.path.basename(proto.FullPath))[0].lower()
                existing.add(stem)
            elif hasattr(proto, "Leaf") and proto.Leaf:
                existing.add(proto.Leaf.lower())
        except Exception:
            pass
    return existing


def find_part_in_session_or_disk(session, work_part, base_name):
    target_low = base_name.lower()
    search_dirs = []

    if work_part.FullPath:
        d = os.path.dirname(work_part.FullPath)
        if d and d not in search_dirs:
            search_dirs.append(d)

    for p in session.Parts:
        try:
            p_path = p.FullPath
        except Exception:
            p_path = ""
        if p_path:
            d = os.path.dirname(p_path)
            if d and d not in search_dirs:
                search_dirs.append(d)
            stem = os.path.splitext(os.path.basename(p_path))[0].lower()
            if stem == target_low:
                return p, p_path
        else:
            leaf = p.Leaf.lower() if hasattr(p, "Leaf") else ""
            if leaf == target_low:
                return p, None

    home = os.path.expanduser("~")
    for sub in (
        os.path.join("Documents", "V8_CAD"),
        os.path.join("OneDrive", "Documents", "V8_CAD"),
        os.path.join("OneDrive", "Documenti", "V8_CAD"),
        "Documents",
        "Desktop",
        "Downloads",
    ):
        cand_dir = os.path.join(home, sub)
        if os.path.isdir(cand_dir) and cand_dir not in search_dirs:
            search_dirs.append(cand_dir)

    for d in search_dirs:
        cand = os.path.join(d, f"{base_name}.prt")
        if os.path.isfile(cand):
            return None, cand

    return None, None


def add_component_at_origin(work_part, part_obj, part_path, comp_name):
    origin = NXOpen.Point3d(0.0, 0.0, 0.0)
    mtx = NXOpen.Matrix3x3()
    mtx.Xx, mtx.Xy, mtx.Xz = 1.0, 0.0, 0.0
    mtx.Yx, mtx.Yy, mtx.Yz = 0.0, 1.0, 0.0
    mtx.Zx, mtx.Zy, mtx.Zz = 0.0, 0.0, 1.0

    comp_asm = work_part.ComponentAssembly
    source = part_obj if part_obj is not None else part_path

    comp = None
    for ref_set in ("Entire Part", "MODEL", ""):
        try:
            res = comp_asm.AddComponent(source, ref_set, comp_name, origin, mtx, -1)
            comp = res[0] if isinstance(res, tuple) else res
            break
        except Exception:
            continue

    if comp is None:
        raise RuntimeError(f"Impossibile aggiungere il componente {comp_name} ({source}).")

    try:
        comp_asm.ReplaceReferenceSet(comp, "Entire Part")
    except Exception:
        pass
    return comp


def main():
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    if work_part is None:
        log(session, "[ERRORE] Crea o apri F1_2030_V8_PU_ASM.prt in millimetri prima di lanciare lo script.")
        return

    mark_id = session.SetUndoMark(
        NXOpen.Session.MarkVisibility.Visible,
        "F1_2030_V8_Update_Master_PU_Assembly"
    )

    log(session, "=== F1 2030 V8 Power Unit — Assemblaggio Generale F1_2030_V8_PU_ASM ===")

    catalog = [
        ("01A_Rotating_Assembly", "COMP_01A_ROTATING_ASSEMBLY"),
        ("01B_Crankcase_Block_TopOpt", "COMP_01B_CRANKCASE_BLOCK"),
        ("01C_Cylinder_Heads_TopEnd", "COMP_01C_CYLINDER_HEADS"),
        ("02_Intake_Plenum_ChargeCooler", "COMP_02_INTAKE_PLENUM"),
        ("03_Turbo_Exhaust_HotV", "COMP_03_TURBO_EXHAUST"),
        ("04_Hybrid_ERS_MGUK", "COMP_04_HYBRID_ERS"),
        ("05_Ancillaries_DrySump", "COMP_05_ANCILLARIES"),
    ]

    existing = get_existing_component_stems(work_part)
    mounted_now = 0

    for base_name, comp_name in catalog:
        if base_name.lower() in existing:
            log(session, f"   [GIÀ PRESENTE] {base_name} (aggiornato in tempo reale).")
            continue

        p_obj, p_path = find_part_in_session_or_disk(session, work_part, base_name)
        if p_obj is not None and p_obj == work_part:
            continue
        if p_obj is None and p_path is None:
            continue

        add_component_at_origin(work_part, p_obj, p_path, comp_name)
        mounted_now += 1
        log(session, f"   [MONTATO] {base_name} -> Origine Assoluta FIA (0, 0, 0).")

    # Attiva tutti i Layer sottosistemi (20..70)
    for lyr in range(20, 71):
        work_part.Layers.SetState(lyr, NXOpen.Layer.State.Selectable)

    session.UpdateManager.DoUpdate(mark_id)
    work_part.ModelingViews.WorkView.Fit()

    log(session, f"=== COMPLETATO: aggiunti {mounted_now} nuovi sottosistemi a F1_2030_V8_PU_ASM! ===")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        _s = NXOpen.Session.GetSession()
        _err = traceback.format_exc()
        log(_s, "[ERRORE NXOpen] Eccezione durante l'assemblaggio generale:")
        log(_s, _err)
        try:
            NXOpen.UI.GetUI().NXMessageBox.Show(
                "Errore NXOpen Master ASM", NXOpen.NXMessageBox.DialogType.Error, _err
            )
        except Exception:
            pass
