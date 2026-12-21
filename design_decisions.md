# Log delle Decisioni Progettuali — F1 2030 V8 Power Unit

Documento vivo di tracciamento delle scelte tecniche, geometriche e di packaging per il progetto CAD parametrico in **Siemens NX 2412** (Python `NXOpen`).
Base dati iniziale: [f1_2030_v8_cad_brief.md](file:///Users/marisolbrongo/Documents/V8%20project/f1_2030_v8_cad_brief.md).

---

## 1. Ambiente CAD & Convenzioni

| Voce | Decisione | Note |
| :--- | :--- | :--- |
| **Software CAD** | **Siemens NX 2412** | Unità di progetto: **millimetri (mm)** |
| **Linguaggio Journal** | **Python (`NXOpen`)** | Feature native modificabili, `UndoMark`, zero handle fragili |
| **Sistema di Coordinate** | Destrorso FIA (`+X` retrotreno, `+Y` sinistra LH, `+Z` alto) | Origine `(0, 0, 0)` su paratia monoscocca (`X=0`), mezzeria (`Y=0`), Reference Plane (`Z=0`) |
| **Organizzazione Layer (`00_MASTER_SKELETON`)** | `10` Base/Crank, `11` Bancate/Cilindri, `12` Hot-V Turbo, `13` MGU-K, `90` Volumi Ingombro | Layer 90 translucido per controllo rapido luci/interferenze |

---

## 2. Registro Decisioni Tecniche

### DEC-001 — Architettura Sovralimentazione: Twin-Turbo "Hot-V" Ultra-Compatto
- **Data:** 2026-12-01
- **Scelta:** **Twin-Turbo "Hot-V"** (due micro-turbocompressori a bassa inerzia alloggiati all'interno della V a 90°).
- **Impatto Packaging:**
  - Scarichi 4-in-1 ultra-corti in Inconel 3D-printed dentro la V.
  - Aspirazione sui lati esterni delle teste cilindri con plenum compatti / intercooler conformali.
  - Quote skeleton iniziali: `Turbo_X = 340.0 mm`, `Turbo_Y_Offset = 72.0 mm`, `Turbo_Z = 355.0 mm`, `Turbo_Env_Dia = 126.0 mm`, `Turbo_Env_Len = 135.0 mm`.
  - Verifica luce: distanza libera tra i due turbo = 18 mm; luce rispetto alla parete interna delle teste ≈ 15,5 mm; quota superiore turbo = 418 mm (< 440 mm target).

### DEC-002 — Posizionamento MGU-K (~200 kW Flusso Assiale): Opzione A (Fianco Sinistro Basso)
- **Data:** 2026-12-01
- **Scelta:** **Opzione A** — Montaggio sul fianco sinistro (`+Y`, lato LH) basso del basamento, asse parallelo all'albero motore, collegamento tramite cascata ingranaggi posteriore.
- **Motivazione:** Sfrutta i fianchi bassi liberati dal layout Hot-V, non allunga il passo della vettura (resta entro `Block_Length = 540 mm`), mantiene baricentro basso e bilancia le pompe olio/acqua sul fianco destro (`-Y`).
- **Quote skeleton iniziali:** `MGUK_X = 455.0 mm`, `MGUK_Y = 275.0 mm`, `MGUK_Z = 145.0 mm`, `MGUK_Dia = 180.0 mm`, `MGUK_Len = 85.0 mm`.
- **Verifica luce:** bordo inferiore a $Z = 55\text{ mm}$ (sopra lo Step Plane FIA a $Z = 50\text{ mm}$); luce rispetto alla parete inferiore della bancata LH ≈ 7,6 mm; estensione longitudinale `412,5–497,5 mm` dentro il basamento.

### DEC-003 — Geometria Base ICE & Sfalsamento Bancate
- **Data:** 2026-12-01
- **Parametri confermati:** V8 90°, alesaggio `80,0 mm`, corsa `53,0 mm`, interasse `101,0 mm`, deck height `168,0 mm`, biella `120,0 mm`, asse albero motore `Z = 90,0 mm`, lunghezza blocco `540,0 mm`.
- **Sfalsamento bancate (Bank Stagger):** `ICE_Bank_Offset = 20,0 mm` (bancata RH arretrata di +20 mm rispetto a LH per bielle affiancate sul perno di manovella flat-plane).
- **Posizione cilindri:**
  - Bancata LH (`+Y`): `X = 115, 216, 317, 418 mm`
  - Bancata RH (`-Y`): `X = 135, 236, 337, 438 mm`

### DEC-004 — Manovellismo `01A_Rotating_Assembly`: Albero Flat-Plane Knife-Edge, Bielle H-Beam, Pistoni TJI
- **Data:** 2026-12-01
- **Scelta:**
  - **Albero motore flat-plane (180°, schema `UDDU`):** 5 perni di banco `Ø 45,0 mm` (`≥ 44,95 mm` FIA), 4 perni di biella condivisi `Ø 38,0 mm × 40,2 mm` (sovrapposizione radiale `+15,0 mm`), forature assiali di alleggerimento (`Ø 20 mm` banco, `Ø 18 mm` perni), 8 maschette/contrappesi *knife-edge* `R = 56,0 mm` e flangia posteriore alleggerita `Ø 86,0 mm`.
  - **Bielle (8× Ti-6Al-4V):** interasse `120,0 mm`, larghezza `19,6 mm` affiancate a coppie su ogni perno, fusto rastremato con tasche ad H su entrambi i lati.
  - **Pistoni (8× Al-Li Slipper Box-in-Box):** diametro `79,85 mm`, altezza di compressione `20,6 mm` (`squish = 0,9 mm` a PMS rispetto a `Deck = 168,0 mm`), camera centrale **TJI**, 2 cave segmenti, mantello scaricato sui lati spinotto e spinotti cavi DLC `Ø 18 / Ø 11 mm`.
- **Vincolo derivato per il Basamento (`01B`):** raggio massimo di spazzamento manovellismo `Crank_Max_Sweep_R = 57,0 mm` → raggio interno minimo camera di manovella `61,0 mm`.

### DEC-005 — Concept Estetico/Strutturale Basamento (`01B_Crankcase_Block_TopOpt`)
- **Data:** 2026-12-01
- **Scelta:** Basamento closed-deck con **nervature esterne organiche e tralicci diagonali a vista** (ispirazione Additive Manufacturing DMLS) che trasferiscono i carichi tra i 6 attacchi monoscocca (`X = 0`) e la flangia cambio (`X = 540 mm`), accoppiato a un **bedplate inferiore strutturale** per carter secco scolpito attorno a `R = 61,0 mm`.

### DEC-006 — Teste Cilindri `01C_Cylinder_Heads_TopEnd`: Reverse-Flow Hot-V, Distribuzione Pneumatica, TJI 500 bar
- **Data:** 2026-12-15
- **Scelta:**
  - **Flusso inverso Hot-V:** 8 luci di scarico interne (`Ø 33 mm`) affacciate nella V a 90° sotto i due micro-turbo (luce minima verificata testa-turbo = `19,1 mm`) e 8 condotti di aspirazione esterni sdoppiati (`2 × Ø 25,5 mm`).
  - **Compattazione verticale:** altezza fusione/DMLS testa `54,0 mm` + coperchio punterie sdoppiato in fibra di carbonio `24,0 mm` grazie al richiamo valvole pneumatico con regolatore $N_2$ anteriore integrato.
  - **Gola centrale aperta:** espone le 8 torrette centrali **Pre-Camera TJI** collegate ai 2 rail e-fuel ad alta pressione (`500 bar`).

### DEC-007 — Sovralimentazione & Scarico `03_TURBO_EXHAUST_ASM`: Hot-V Nuda a Vista + Megafono Centrale 2-in-1
- **Data:** 2026-12-15
- **Scelta:**
  - **Estetica Hot-V 100% a vista:** assenza di scudi termici coprenti per mostrare integralmente i collettori 4-in-1 cavi in Inconel 718 stampati 3D (`OD 32 / ID 28 mm`, parete `2,0 mm`), i due merge collector DMLS, i due micro-turbo (`Y = ±72 mm, Z = 355 mm`) e gli attuatori wastegate elettrici.
  - **Uscita posteriore Opzione A:** 2 downpipe `Ø 50 / Ø 46 mm` convergenti in un collettore centrale **2-in-1 a Y (`Y = 0, Z = 338 mm`)** seguito da **Megafono Acustico F1 conico (`Ø 58 → Ø 88 mm`)** affiancato da **2 Screamer Pipes wastegate indipendenti (`Ø 26 / Ø 22 mm`)**.

### DEC-008 — Aspirazione & Charge Cooling `02_INTAKE_PLENUM_ASM`: Twin-Plenum Laterali Carbonio + W2A + Y-Snorkel
- **Data:** 2026-12-20
- **Scelta:**
  - **2 Plenum laterali aerodinamici in carbonio (`|Y| = 248 mm, Z = 286 mm`):** lasciano 100% scoperta la Hot-V centrale e alimentano le teste tramite **16 condotti individuali curvi** (`2 × Ø 28 / Ø 23,5 mm` per cilindro) sagomati per scavalcare l'anello della culla MGU-K sul fianco sinistro.
  - **2 Intercooler Aria-Acqua (W2A) conformali CNC (`Z = 344 mm`):** incastonati sopra i plenum e alimentati dalle mandate dei due compressori tramite tubi boost G1-tangenti con fascette rapide **Wiggins** blu anodizzato.
  - **Y-Snorkel superiore Roll-Hoop (`Layer 43`):** presa dinamica Ram-Air sdoppiata verso i due compressori, posta su Layer dedicato per poter mostrare/nascondere le giranti a vista con un clic.

### DEC-009 — Sistema Ibrido `04_HYBRID_ERS_ASM`: MGU-K 200 kW + Inverter SiC + Energy Store 800V (6 Moduli Pouch)
- **Data:** 2026-12-21
- **Scelta:**
  - **MGU-K 200 kW a Flusso Assiale (`Ø 180 × 102 mm`):** incastonata nei 2 anelli della culla sul fianco sinistro di `01B` (`455, +275, 145`), accoppiata all'albero motore tramite **cascata ingranaggi CNC a 3 stadi** montata sulla faccia cambio (`X = 540,5..562,5 mm`).
  - **Inverter SiC integrato (`X = 332..404, Y = +278, Z = 132, Ø 132 mm`):** imbullonato sul fronte MGU-K con `17,2 mm` di luce dai condotti aspirazione `02` e collegato tramite **2 busbar rigide schermate HV** (`Ø 15 mm`) + connettori Deutsch blu.
  - **Energy Store 800V (~2,5 MJ, Opzione 1):** **6 moduli di celle Pouch Ultra-High-Power (`216S`, griglia `2×3`)** intervallati da **5 piastre di raffreddamento dielettrico CNC** e unità **BMS/IMD** nella vasca in carbonio in monoscocca (`X = -460..-36, Z = 22..138 mm`), con coperchio superiore su **Layer `53` apribile**.

### DEC-010 — Ausiliari Carter Secco & Interfacce FIA `05_ANCILLARIES_COOLING_ASM` + `06_STRUCTURAL_INTERFACES`
- **Data:** 2026-12-21
- **Scelta:**
  - **Treno pompe olio 5-stadi + pompa acqua centrifuga CNC (Fianco RH `-Y`, Layer `60`):** `Y = -126 mm` (`|Y|_max = 149 < 150 mm` Reference Plane FIA), innestato direttamente sulle 4 bocche *scavenge* del Bedplate `01B` con manicotti rapidi Wiggins blu.
  - **Serbatoio olio verticale conformale F1 ("Bell-Tank", Layer `61`):** posizionato a `(X = -62, Y = 0, Z = 145..352 mm)` sopra il retro dell'Energy Store e davanti alla paratia `X = 0`, con cupola superiore separatore centrifugo aria/olio CNC e 2 linee AN-16 G1-tangenti.
  - **Interfacce strutturali in Titanio Ti-6Al-4V (Layer `62`):** 6 prigionieri calibrati monoscocca (`X = 0`) + 8 perno-boccole campana cambio (`X = 540 mm`).

---

## 3. Avanzamento Moduli Journal

| Modulo | Script | Stato | Note |
| :--- | :--- | :---: | :--- |
| `00_MASTER_SKELETON` | [create_00_master_skeleton.py](file:///Users/marisolbrongo/Documents/V8%20project/journals/00_skeleton/create_00_master_skeleton.py) | Verificato in NX 2412 ✅ | 21 Expressions, piani/assi associativi e 11 volumi ingombro generati senza errori |
| `01A_Rotating_Assembly` | [create_01a_rotating_assembly.py](file:///Users/marisolbrongo/Documents/V8%20project/journals/01_ice_core/create_01a_rotating_assembly.py) | Verificato in NX 2412 ✅ | 25 solidi nativi (albero flat-plane cavo knife-edge, 8 bielle H-beam, 8 pistoni slipper TJI, 8 spinotti) |
| `01B_Crankcase_Block_TopOpt` | [create_01b_crankcase_block.py](file:///Users/marisolbrongo/Documents/V8%20project/journals/01_ice_core/create_01b_crankcase_block.py) | Verificato in NX 2412 ✅ | 2 solidi nativi senza errori (Blocco Closed-Deck X-Truss + culla MGU-K + Bedplate 4 scavenge) |
| `01C_Cylinder_Heads_TopEnd` | [create_01c_cylinder_heads.py](file:///Users/marisolbrongo/Documents/V8%20project/journals/01_ice_core/create_01c_cylinder_heads.py) | Verificato in NX 2412 ✅ | 8 solidi nativi (2 teste CNC argento Hot-V, 2 coperchi carbonio, 2 sistemi TJI 500 bar + 2 reg. N2 blu) |
| `01_ICE_CORE_ASM` | [create_01_ice_core_asm.py](file:///Users/marisolbrongo/Documents/V8%20project/journals/01_ice_core/create_01_ice_core_asm.py) | Verificato in NX 2412 ✅ | Assieme completo `01A + 01B + 01C` su Origine Assoluta FIA con valle Hot-V 90° sigillata |
| `02_Intake_Plenum_ChargeCooler` | [create_02_intake_plenum.py](file:///Users/marisolbrongo/Documents/V8%20project/journals/02_intake_plenum/create_02_intake_plenum.py) | Verificato in NX 2412 ✅ | 2 Plenum carbonio + 16 runners + 2 Intercooler W2A CNC + Boost/Wiggins + Y-Snorkel (Layer 43) |
| `03_Turbo_Exhaust_HotV` | [create_03_turbo_exhaust.py](file:///Users/marisolbrongo/Documents/V8%20project/journals/03_turbo_exhaust/create_03_turbo_exhaust.py) | Verificato in NX 2412 ✅ | Collettori 4-in-1 Inconel cavi + 2 Micro-Turbo Hot-V + Megafono Centrale 2-in-1 & Screamers |
| `04_Hybrid_ERS_MGUK` | [create_04_hybrid_ers.py](file:///Users/marisolbrongo/Documents/V8%20project/journals/04_hybrid_ers/create_04_hybrid_ers.py) | Verificato in NX 2412 ✅ | MGU-K 200 kW + Cascata Ingranaggi + Inverter SiC + Busbar HV + Energy Store 800V 6 Moduli Pouch |
| `05_Ancillaries_DrySump` (+ `06`) | [create_05_ancillaries_drysump.py](file:///Users/marisolbrongo/Documents/V8%20project/journals/05_ancillaries_cooling/create_05_ancillaries_drysump.py) | Verificato in NX 2412 ✅ | Pompe Olio 5-Stadi & Acqua RH + Serbatoio Olio F1 + Linee AN-16 + 14 Prigionieri Titanio FIA |
| `F1_2030_V8_PU_ASM` | [create_f1_2030_master_asm.py](file:///Users/marisolbrongo/Documents/V8%20project/journals/00_skeleton/create_f1_2030_master_asm.py) | Verificato in NX 2412 ✅ | Assemblatore generale incrementale di tutta la Power Unit (`01A..05/06`) |
