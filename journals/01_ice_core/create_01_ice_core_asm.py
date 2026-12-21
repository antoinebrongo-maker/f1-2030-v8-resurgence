# -*- coding: utf-8 -*-
"""
F1 2030 V8 Power Unit (2.1L Twin-Turbo Hot-V)
Module: 01_ICE_CORE_ASM (Sub-Assembly Builder)
Target: Siemens NX 2412 (Python NXOpen, Millimeters)

Descrizione:
    Assembla automaticamente su Origine Assoluta FIA (Car-Line Coordinates 0,0,0)
    l'intero cuore termico V8 2.1L cercando i componenti già aperti in sessione NX
    o salvati nella stessa cartella:
    - 01A_Rotating_Assembly.prt   (Layer 20-23: Albero, Bielle, Pistoni, Spinotti)
    - 01B_Crankcase_Block_TopOpt.prt (Layer 24-25: Blocco X-Truss + Bedplate)
    - 01C_Cylinder_Heads_TopEnd.prt  (Layer 26-28: Teste Hot-V, Coperchi Carbonio, TJI)

Prerequisito in NX 2412:
    1. Aver generato (e salvato nella stessa cartella, o lasciato aperti in NX)
       01A_Rotating_Assembly.prt, 01B_Crankcase_Block_TopOpt.prt, 01C_Cylinder_Heads_TopEnd.prt.
    2. Creare una nuova parte/assieme vuota in MILLIMETRI salvata nella stessa cartella
       come '01_ICE_CORE_ASM.prt' ed eseguire questo script.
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


def find_part_in_session_or_disk(session, work_part, base_name):
    """
    Cerca un componente prima tra le parti già aperte in memoria NX,
    poi nelle cartelle delle parti aperte o in cartelle utente comuni.
    Restituisce (part_obj_or_None, file_path_or_None).
    """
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
            if stem == target_low or stem.startswith(target_low):
                return p, p_path
        else:
            leaf = p.Leaf.lower() if hasattr(p, "Leaf") else ""
            if leaf == target_low:
                return p, None

    # Fallback su cartella progetto V8_CAD e cartelle standard utente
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
    """Aggiunge il componente su Origine Assoluta (0,0,0) con Reference Set 'Entire Part'."""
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

    # Forza Reference Set su Entire Part così tutti i corpi su Layer 20-28 sono visibili
    try:
        comp_asm.ReplaceReferenceSet(comp, "Entire Part")
    except Exception:
        pass

    return comp


def main():
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    if work_part is None:
        log(session, "[ERRORE] Crea e attiva una parte vuota in mm (01_ICE_CORE_ASM.prt) prima di lanciare lo script.")
        return

    mark_id = session.SetUndoMark(
        NXOpen.Session.MarkVisibility.Visible,
        "F1_2030_V8_Assemble_01_ICE_CORE_ASM"
    )

    log(session, "=== F1 2030 V8 Power Unit — Assemblaggio 01_ICE_CORE_ASM ===")

    modules = [
        ("01A_Rotating_Assembly", "COMP_01A_ROTATING_ASSEMBLY"),
        ("01B_Crankcase_Block_TopOpt", "COMP_01B_CRANKCASE_BLOCK"),
        ("01C_Cylinder_Heads_TopEnd", "COMP_01C_CYLINDER_HEADS"),
    ]

    added = 0
    missing = []
    for base_name, comp_name in modules:
        p_obj, p_path = find_part_in_session_or_disk(session, work_part, base_name)
        if p_obj is not None and p_obj == work_part:
            added += 1
            log(session, f"   [INFO] {base_name} è la parte attiva (consigliato usare un file 01_ICE_CORE_ASM.prt vuoto).")
            continue
        if p_obj is None and p_path is None:
            missing.append(f"{base_name}.prt")
            log(session, f"[AVVISO] {base_name}.prt non trovato (né aperto in NX né nella stessa cartella).")
            continue

        add_component_at_origin(work_part, p_obj, p_path, comp_name)
        added += 1
        log(session, f"   [OK] Montato {base_name} su Origine Assoluta FIA (0, 0, 0).")

    # Attiva tutti i Layer del motore termico (20..28) nell'assieme
    for lyr in range(20, 29):
        work_part.Layers.SetState(lyr, NXOpen.Layer.State.Selectable)

    session.UpdateManager.DoUpdate(mark_id)
    work_part.ModelingViews.WorkView.Fit()

    if missing:
        msg = (
            f"Assemblati {added}/3 moduli.\n"
            f"Parti non trovate: {', '.join(missing)}.\n"
            "Suggerimento: tieni aperte in NX (o salva nella stessa cartella di 01_ICE_CORE_ASM.prt) tutte e 3 le parti!"
        )
        log(session, msg)
        NXOpen.UI.GetUI().NXMessageBox.Show("Avviso Assieme 01_ICE_CORE_ASM", NXOpen.NXMessageBox.DialogType.Warning, msg)
    else:
        log(session, "=== COMPLETATO: 01_ICE_CORE_ASM assemblato al 100% (Layer 20-28 attivi)! ===")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        _s = NXOpen.Session.GetSession()
        _err = traceback.format_exc()
        log(_s, "[ERRORE NXOpen] Eccezione durante l'assemblaggio:")
        log(_s, _err)
        try:
            NXOpen.UI.GetUI().NXMessageBox.Show(
                "Errore NXOpen Assieme 01", NXOpen.NXMessageBox.DialogType.Error, _err
            )
        except Exception:
            pass
