# F1 2030 V8 Resurgence — Parametric Code-to-CAD Power Unit (`NXOpen`)

[![Siemens NX](https://img.shields.io/badge/Siemens_NX-2412-009999?style=for-the-badge&logo=siemens&logoColor=white)](https://plm.sw.siemens.com/en-US/nx/)
[![Python NXOpen](https://img.shields.io/badge/Python-NXOpen_API-3776AB?style=for-the-badge&logo=python&logoColor=white)](./docs/NXOPEN_CAD_ARCHITECTURE.md)
[![CAD Paradigm](https://img.shields.io/badge/CAD-100%25_Native_Parametric_Features-success?style=for-the-badge)](./docs/NXOPEN_CAD_ARCHITECTURE.md)
[![FIA 2030 Concept](https://img.shields.io/badge/FIA_2030-2.1L_90%C2%B0_Twin--Turbo_Hot--V_V8-E10600?style=for-the-badge)](./docs/ENGINEERING_DOSSIER.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](./LICENSE)

> **A complete, engineering-grade Formula 1 2030 2.1-Liter 90° Twin-Turbo Hybrid V8 Power Unit generated 100% programmatically through Python `NXOpen` scripts in Siemens NX 2412 — zero static STEP/IGES imports, 100% native editable Parasolid feature trees, associative NX `Expressions`, and deterministic car-line packaging.**

<p align="center">
  <img src="./docs/assets/studio_hero_render.jpg" alt="F1 2030 V8 Resurgence — Studio Visualization of the Complete Power Unit" width="100%">
  <br>
  <sub><em>Studio visualization (AI-enhanced rendering of the native NX 2412 assembly geometry). Raw, unedited Siemens NX viewport captures are shown in the <a href="#verified-siemens-nx-2412-viewport-gallery">Verified NX 2412 Gallery</a>.</em></sub>
</p>

<p align="center">
  <img src="./docs/assets/studio_cutaway_render.jpg" alt="F1 2030 V8 Resurgence — Studio X-Ray Mechanical Cutaway" width="100%">
  <br>
  <sub><em>Studio X-Ray cutaway: 180° flat-plane crankshaft, Ti-6Al-4V H-beam rods, slipper pistons, 3-stage MGU-K spur gear cascade & twin Hot-V turbos.</em></sub>
</p>

---

## Table of Contents

1. [Project Vision & Regulatory Context (FIA 2030 Framework)](#1-project-vision--regulatory-context-fia-2030-framework)
2. [Why Code-to-CAD (`NXOpen`) Instead of Static CAD Files?](#2-why-code-to-cad-nxopen-instead-of-static-cad-files)
3. [Master Technical Specifications](#3-master-technical-specifications)
4. [System Architecture & FIA Car-Line Coordinate Convention](#4-system-architecture--fia-car-line-coordinate-convention)
5. [Modular Subsystem Breakdown & Verified NX 2412 Gallery](#5-modular-subsystem-breakdown--verified-nx-2412-gallery)
6. [How to Build the Entire Power Unit in Siemens NX 2412](#6-how-to-build-the-entire-power-unit-in-siemens-nx-2412)
7. [Interactive Show-Car Layer Governance (`Ctrl + L`)](#7-interactive-show-car-layer-governance-ctrl--l)
8. [Repository Structure & Deep-Dive Documentation](#8-repository-structure--deep-dive-documentation)
9. [License](#9-license)

---

## 1. Project Vision & Regulatory Context (FIA 2030 Framework)

This project translates the emerging **Formula 1 2030 Power Unit framework** into a complete, spatially verified, stressed-member motorsport powertrain assembly. Designed to overcome the mass penalty (~185 kg) and architectural complexity of the 2026–2029 50/50 V6 era, the 2030 concept focuses on **lightweight agility (~150 kg dry PU target for sub-700 kg cars), 100% advanced sustainable e-fuels, tactical ~200 kW axial-flux hybridization (no MGU-H), and the return of a high-revving 16,500 RPM flat-plane V8 acoustic signature**.

### The *"Add-Two-Cylinders"* Engineering Law
To preserve R&D cost-effectiveness across engine manufacturers, the 2.1L V8 retains the exact FIA single-cylinder combustion geometry of the 1.6L V6 regulation (`80.0 mm` bore × `53.0 mm` stroke = `266.41 cm³` unitary displacement) and scales it across eight cylinders in a 90° V-angle:

$$V_d = 8 \times \left(\frac{\pi}{4} \cdot B^2 \cdot S\right) = 8 \times 266.408\text{ cm}^3 = \mathbf{2,131.26\text{ cm}^3}\;\;(\approx 2.1\text{ L})$$

Compared to the naturally aspirated 2006–2013 2.4L F1 V8s (`98.0 mm` bore × `39.8 mm` stroke), this `80.0 mm`-bore architecture is **significantly narrower across the cylinder banks**, unlocking tight rear *"coke-bottle"* aerodynamics even while packaging twin low-inertia turbochargers, conformal water-to-air charge coolers, and a 200 kW axial-flux MGU-K within a `540 mm` stressed crankcase length.

---

## 2. Why Code-to-CAD (`NXOpen`) Instead of Static CAD Files?

Traditional CAD repositories share dead `.step` or `.stl` boundary representations (`B-Rep` / meshes) with no design history, no parametric intent, and binary diffs unsuitable for Git version control.

Every single bolt, hollow crankshaft journal, DMLS X-truss rib, 3D-printed hollow Inconel 4-in-1 header, G1-tangent hydraulic line, and 800V pouch battery module in this repository is **synthesized from pure Python source code** driving the **Siemens NX 2412 `NXOpen` API**:

- **100% Native Editable Feature Trees:** Generates clean, human-readable features in the NX *Part Navigator* (`Expressions`, `Datum Planes/Axes`, `Sketches`, `Cylinders`, `Cones`, `Blocks`, `Tubes`, `Boolean Unite/Subtract`) — zero `FindObject("HANDLE R-...")` macro-recorder fragility.
- **Parametric Expression Engine:** Key architectural dimensions (`ICE_Bore`, `ICE_Stroke`, `ICE_Pitch`, `ICE_V_Angle`, `ICE_Deck_Height`, `ICE_Bank_Offset`, `Crank_Z`, `Block_Length`, `Turbo_Y_Offset`, `MGUK_Dia`) live natively inside the Siemens NX `Expressions` table (`Ctrl + E`).
- **Custom Analytical 3D G1-Tangent Pipe Router:** All multi-bend fluid and electrical conduits (Inconel 4-in-1 exhaust primaries, compressor boost ducts, shielded 800V HV busbars, and AN-16 dry-sump oil lines) are computed analytically via 3D vector trigonometry (`Line` + tangent `3-Point Arc` chains) and swept through `NXOpen.Features.TubeBuilder` with `0.01 mm` Parasolid tolerances.
- **Idempotent Self-Cleaning Execution:** Every module automatically purges outdated features (preserving the base `DatumCsys`) and wraps execution in visible NX `UndoMarks`, allowing instant iterative code edits and re-runs inside the NX Journal Editor (`Alt + F8`).

---

## 3. Master Technical Specifications

| Category | Parameter | CAD Value | Technical Notes & Regulatory Rationale |
| :--- | :--- | :--- | :--- |
| **ICE Geometry** | Configuration | **90° V8, Flat-Plane (`180° UDDU`)** | Even bank firing intervals; high-frequency F1 V8 exhaust harmonics (`1,100 Hz` @ 16,500 RPM) |
| | Total Displacement ($V_d$) | **2,131.26 cm³** (`2.1 L`) | 8 × `266.41 cm³` ("Add-Two-Cylinders" continuity from FIA 1.6L V6 unitary cylinder) |
| | Bore × Stroke ($B \times S$) | **80.0 mm × 53.0 mm** | Oversquare ratio $B/S = 1.509$; mean piston speed $29.15\text{ m/s}$ @ `16,500 RPM` |
| | Cylinder Bore Pitch | **101.0 mm** | FIA statutory inter-cylinder spacing (`±2.0 mm` window) |
| | Bank Stagger (`RH` vs. `LH`) | **+20.0 mm (`RH` rearward)** | `LH` bores at `X = 115, 216, 317, 418 mm`; `RH` bores at `X = 135, 236, 337, 438 mm` |
| | Deck Height | **168.0 mm** | Measured from crankshaft centerline along ±45° bank centerplanes |
| | Connecting Rod Length ($L$) | **120.0 mm** | Forged Ti-6Al-4V H-beam (`19.6 mm` width, side-by-side on `40.2 mm` crankpins; $\lambda = 0.2208$) |
| | Crankshaft Main / Pin Dia. | **Ø 45.0 mm / Ø 38.0 mm** | Hollow-bored (`Ø 20 / Ø 18 mm`), `+15.0 mm` radial journal overlap, knife-edge webs (`R = 56 mm`) |
| | Crankshaft Axis Height | **`Y = 0.0 mm`, `Z = 90.0 mm`** | Referenced to FIA Car Reference Plane (`Z = 0.0 mm`) |
| | Stressed Block Length | **540.0 mm** (`X = 0 .. 540 mm`) | Front survival-cell bulkhead (`X = 0`) to rear carbon gearbox face (`X = 540 mm`) |
| **Combustion & Valvetrain** | Cylinder Head Flow Layout | **Reverse-Flow "Hot-V"** | Twin outer intake ports (`2 × Ø 25.5 mm`); inner 90° V exhaust ports (`Ø 33.0 mm`) |
| | Fuel & Ignition System | **500-bar Direct + Active TJI** | 100% Advanced Sustainable e-Fuel, central Turbulent Jet Ignition pre-chambers (`CR = 16.0:1`) |
| | Valvetrain Actuation | **DOHC Pneumatic Return ($N_2$)** | Compact `54.0 mm` head height + `24.0 mm` split CFRP cam covers + front nitrogen regulators |
| **Forced Induction** | Architecture | **Twin-Turbo "Hot-V"** | Dual low-inertia micro-turbos inside the 90° V (`Y = ±72.0 mm, Z = 368.0 mm`); **no MGU-H** |
| | Exhaust Manifolds | **DMLS Inconel 718 4-in-1** | Hollow `OD 32.0 / ID 28.0 mm` (`2.0 mm` wall) tuned primaries + conical merge collectors |
| | Tailpipe Architecture | **Central 2-in-1 Acoustic Megaphone** | Conical diffuser (`Ø 58 → Ø 88 mm` @ `Y = 0, Z = 338 mm`) + dual electric-WG screamer pipes |
| | Charge Cooling | **Twin Conformal W2A Intercoolers** | CNC Water-to-Air cores (`Z = 344 mm`) mounted atop dual side CFRP plenums (`|Y| = 248 mm`) |
| **800V Hybrid ERS** | MGU-K Unit | **~200 kW Axial-Flux ("Pancake")** | Low-CG LH crankcase cradle (`X = 455, Y = +275, Z = 145 mm`, `Ø 180 × 102 mm`), 3-stage rear spur gears |
| | Power Electronics | **Integrated SiC Inverter** | Direct front-housing mount (`Ø 132 mm`) + 2 rigid shielded HV busbars (`Ø 15 mm`) |
| | Energy Store (Battery) | **800V ~2.5 MJ (`216S` Pouch)** | 6 Ultra-High-Power Pouch modules (`2×3` grid) + 5 CNC dielectric cold plates inside survival cell (`X = -460..-36 mm`) |
| **Ancillaries & Chassis** | Lubrication & Cooling | **5-Stage Dry-Sump + Swirl Tank** | 4-scavenge + 1-HP pump train & centrifugal water pump on RH (`Y = -126 mm`) + front CFRP Bell-Tank (`X = -62 mm`) |
| | Stressed-Member Mounts | **14× Ti-6Al-4V Structural Studs** | 6 calibrated front monocoque studs (`X = 0`) + 8 rear gearbox bellhousing bolts/dowels (`X = 540 mm`) |
| | Target Dry Mass | **~150 kg** (`148 – 154 kg` range) | ~35 kg lighter than 2026 V6 Power Units |

---

## 4. System Architecture & FIA Car-Line Coordinate Convention

All parts share a unified **FIA Right-Handed Car-Line Coordinate System (CSYS)** so every component assembles deterministically onto the Absolute Origin `(0, 0, 0)` with an identity rotation matrix (`I₃`):

- **Origin `(0, 0, 0)`:** Intersection of the **Rear Monocoque Bulkhead Plane (`X = 0`)**, **Car Longitudinal Centerline (`Y = 0`)**, and **FIA Reference Plane (`Z = 0`)**.
- **`+X` Axis:** Rearward toward the gearbox bellhousing interface (`X = +540.0 mm`); negative `X` extends forward into the survival-cell floor recess (`Energy Store` & `Conformal Oil Bell-Tank`).
- **`+Y` Axis:** Left-Hand side of the car (`LH`, Bank 1..4 & Axial-Flux MGU-K); **`-Y` Axis:** Right-Hand side (`RH`, Bank 5..8 & 5-Stage Dry-Sump / Water Pumps).
- **`+Z` Axis:** Vertically upward (`Z = 50.0 mm` FIA Step Plane; `Z = 90.0 mm` Crankshaft Axis).

```mermaid
flowchart LR
    subgraph Monocoque["Survival Cell (X < 0 mm)"]
        ES["04: 800V Energy Store\n6x 216S Pouch Modules + Cold Plates\n(X = -460..-36, Z = 22..138)"]
        TANK["05: Conformal CFRP Oil Bell-Tank\n+ Centrifugal Swirl De-Aerator\n(X = -62, Y = 0, Z = 145..352)"]
    end

    subgraph StressedBay["Stressed Power Unit Bay (X = 0 .. 540 mm)"]
        STUDS_F["06: 6x Ti-6Al-4V\nMonocoque Studs (X = 0)"]
        ICE["01A/01B/01C: 2.1L 90° V8 Core\nFlat-Plane Crank + DMLS X-Truss Block\n+ Reverse-Flow Pneumatic TJI Heads"]
        HOTV["03: Twin-Turbo Hot-V\nInconel 4-in-1 Headers + 2x Micro-Turbos\n(Y = ±72, Z = 368)"]
        PLENUM["02: Twin Side CFRP Plenums\n16x Runners + Conformal W2A Coolers\n(|Y| = 248, Z = 286..344)"]
        MGUK["04: 200 kW Axial-Flux MGU-K\n+ Housing-Integrated SiC Inverter\n(LH: Y = +275, Z = 145)"]
        PUMPS["05: 5-Stage Dry-Sump Scavenge/HP\n+ Centrifugal Water Pump\n(RH: Y = -126, Z = 46..96)"]
    end

    subgraph RearEnd["Rear Gearbox & Exhaust Exit (X > 540 mm)"]
        GEARS["04: 3-Stage CNC Spur Gear Train\n(X = 540.5..562.5)"]
        STUDS_R["06: 8x Ti-6Al-4V\nBellhousing Bolts (X = 540)"]
        MEGA["03: 2-in-1 Conical Acoustic Megaphone\n+ Dual Wastegate Screamers\n(Y = 0, Z = 338)"]
    end

    ES <==>|"Rigid Shielded HV Busbars"| MGUK
    MGUK <==>|"Rear Spur Cascade"| GEARS
    GEARS <==>|"Crank Tail"| ICE
    TANK <==>|"AN-16 G1 Lines"| PUMPS
    PUMPS <==>|"4x Wiggins Scavenge"| ICE
    STUDS_F === ICE
    ICE === STUDS_R
    ICE ==>|"8x Inner Exhaust Ports"| HOTV
    HOTV ==>|"Boost Pipes"| PLENUM
    PLENUM ==>|"16x Outer Runners"| ICE
    HOTV ==>|"Twin Downpipes"| MEGA
```

---

## 5. Modular Subsystem Breakdown & Verified NX 2412 Gallery

Every subsystem is generated by a dedicated, modular Python journal located under [`journals/`](./journals/).

| Module ID | Target NX Part (`.prt`) | NXOpen Journal Script | NX Layers | Engineering Highlights |
| :--- | :--- | :--- | :---: | :--- |
| **`00`** | `00_MASTER_SKELETON.prt` | [`create_00_master_skeleton.py`](./journals/00_skeleton/create_00_master_skeleton.py) | `10–13, 90` | 21 master parametric `Expressions`, FIA car-line reference planes, ±45° V-bank datum planes, 8 staggered cylinder bore axes, and 11 translucent packaging check envelopes. |
| **`01A`** | `01A_Rotating_Assembly.prt` | [`create_01a_rotating_assembly.py`](./journals/01_ice_core/create_01a_rotating_assembly.py) | `20–23` | 25 native solids: hollow `180° UDDU` flat-plane crankshaft with aerodynamic knife-edge counterweights, 8 forged Ti-6Al-4V H-beam conrods, 8 box-in-box slipper TJI pistons, and 8 hollow DLC wrist pins. |
| **`01B`** | `01B_Crankcase_Block_TopOpt.prt` | [`create_01b_crankcase_block.py`](./journals/01_ice_core/create_01b_crankcase_block.py) | `24–25` | 2-piece stressed crankcase: closed-deck upper block with DMLS diagonal **X-Truss** structural exoskeleton, sealed 90° Hot-V valley, integrated twin-ring LH MGU-K cradle, and sculpted dry-sump bedplate with 4 RH scavenge ports. |
| **`01C`** | `01C_Cylinder_Heads_TopEnd.prt` | [`create_01c_cylinder_heads.py`](./journals/01_ice_core/create_01c_cylinder_heads.py) | `26–28` | Reverse-flow DOHC pneumatic cylinder heads (inner V exhaust, dual outer intake), split CFRP cam covers, exposed 500-bar e-fuel rails, 8 central TJI pre-chamber towers, and front $N_2$ pressure regulators. |
| **`01_ASM`** | `01_ICE_CORE_ASM.prt` | [`create_01_ice_core_asm.py`](./journals/01_ice_core/create_01_ice_core_asm.py) | `20–28` | Dedicated ICE Core sub-assembly combining `01A + 01B + 01C` on the FIA Absolute Origin. |
| **`02`** | `02_Intake_Plenum_ChargeCooler.prt` | [`create_02_intake_plenum.py`](./journals/02_intake_plenum/create_02_intake_plenum.py) | `40–43` | Twin external CFRP side plenums, 16 curved runners arching over the LH MGU-K cradle, 2 conformal CNC Water-to-Air intercoolers, G1-tangent boost tubes with anodized blue Wiggins clamps, and toggleable Roll-Hoop Y-Snorkel (`Layer 43`). |
| **`03`** | `03_Turbo_Exhaust_HotV.prt` | [`create_03_turbo_exhaust.py`](./journals/03_turbo_exhaust/create_03_turbo_exhaust.py) | `30–32` | Exposed 3D-printed hollow Inconel 718 4-in-1 headers, sculpted dog-bone flanges, 2 Hot-V micro-turbos with electric wastegates, central 2-in-1 conical F1 acoustic megaphone, and 2 independent screamer pipes. |
| **`04`** | `04_Hybrid_ERS_MGUK.prt` | [`create_04_hybrid_ers.py`](./journals/04_hybrid_ers/create_04_hybrid_ers.py) | `50–53` | 200 kW axial-flux MGU-K, 3-stage rear CNC spur gear cascade, housing-integrated SiC inverter, 2 rigid shielded HV busbars, and 800V survival-cell CFRP Energy Store with 6× `216S` Pouch modules, 5 dielectric cold plates, BMS/IMD, and removable lid (`Layer 53`). |
| **`05 + 06`** | `05_Ancillaries_DrySump.prt` | [`create_05_ancillaries_drysump.py`](./journals/05_ancillaries_cooling/create_05_ancillaries_drysump.py) | `60–62` | RH 5-stage dry-sump oil pump + centrifugal water pump with blue Wiggins couplers (`Layer 60`), front conformal CFRP Bell-Tank with CNC swirl de-aerator & AN-16 lines (`Layer 61`), and all 14 Ti-6Al-4V FIA monocoque/gearbox structural fasteners (`Layer 62`). |
| **`MASTER`** | `F1_2030_V8_PU_ASM.prt` | [`create_f1_2030_master_asm.py`](./journals/00_skeleton/create_f1_2030_master_asm.py) | `20–70` | Incremental, duplicate-safe top-level Master Power Unit Assembly builder mounting all subsystems onto the FIA Absolute Origin `(0, 0, 0)` with `"Entire Part"` reference sets. |

### Verified Siemens NX 2412 Viewport Gallery

| Full Power Unit — Rear-Left 3/4 (MGU-K, ERS & Megaphone) | Full Power Unit — Right-Hand 3/4 (Dry-Sump & Oil Bell-Tank) |
| :---: | :---: |
| ![Full PU Rear LH](./docs/assets/nx_full_pu_hero_rear_lh.jpg) | ![Full PU RH Dry Sump](./docs/assets/nx_full_pu_rh_drysump.jpg) |
| **Complete `F1_2030_V8_PU_ASM`: 200 kW MGU-K, 3-stage gears, SiC inverter, HV busbars & 2-in-1 megaphone** | **RH 5-stage oil pump, centrifugal water pump, CFRP swirl Bell-Tank, AN-16 lines & Ti-6Al-4V studs** |

| `00` — Parametric Master Skeleton | `01A` — Flat-Plane Rotating Assembly |
| :---: | :---: |
| ![00 Master Skeleton](./docs/assets/nx_00_master_skeleton_verified.jpg) | ![01A Rotating Assembly](./docs/assets/nx_01a_rotating_assembly_verified.jpg) |
| **21 Expressions, ±45° V-bank planes, 8 bore axes & translucent FIA check volumes** | **Hollow 180° `UDDU` knife-edge crank, 8× Ti-6Al-4V H-beam rods & 8× TJI pistons** |

| `01B` — DMLS X-Truss Crankcase & Bedplate | `01C` — Reverse-Flow Hot-V Pneumatic TJI Heads |
| :---: | :---: |
| ![01B Crankcase Block](./docs/assets/nx_01b_crankcase_block_verified.jpg) | ![01C Cylinder Heads](./docs/assets/nx_01c_cylinder_heads_verified.jpg) |
| **Closed-deck upper block with diagonal X-Truss exoskeleton, LH MGU-K cradle & 4-scavenge bedplate** | **Inner V exhaust flanges, dual outer intake ports, split CFRP cam covers & 500-bar TJI rails** |

| `02` — Twin CFRP Plenums, Conformal W2A & Y-Snorkel | `01 + 03` — ICE Core & Exposed Twin-Turbo Hot-V |
| :---: | :---: |
| ![02 Intake Plenum](./docs/assets/nx_02_intake_plenum_verified.jpg) | ![03 Turbo Exhaust Assembly](./docs/assets/nx_03_turbo_exhaust_asm_verified.jpg) |
| **16 curved runners, twin side CFRP plenums, CNC W2A cores, boost pipes with blue Wiggins & Y-snorkel** | **Hollow Inconel 4-in-1 headers, twin micro-turbos & central 2-in-1 conical F1 megaphone** |

| `04` — 200 kW Axial-Flux MGU-K & 800V Pouch ES | `01_ASM` — Complete ICE Core Sub-Assembly |
| :---: | :---: |
| ![04 Hybrid ERS](./docs/assets/nx_04_hybrid_ers_verified.jpg) | ![01 ICE Core Assembly](./docs/assets/nx_01_ice_core_asm_verified.jpg) |
| **3-stage spur gear train, MGU-K + SiC inverter, rigid HV busbars & 6× `216S` Pouch battery pack** | **Integrated rotating assembly, closed-deck X-Truss block, bedplate & Reverse-Flow TJI heads** |

---

## 6. How to Build the Entire Power Unit in Siemens NX 2412

### Prerequisites
- **CAD Software:** **Siemens NX 2412** (compatible with NX 2212 / 2306 / 2312 / 2406+ series featuring Python 3 `NXOpen` journaling).
- **License Requirement:** An NX license bundle supporting **Journal Execution (`Tools -> Journal -> Play`, `Alt + F8`)** (e.g., *NX Mach Designer / Academic / Enterprise* bundles with Python `NXOpen` runtime).
- **Units:** Every `.prt` file **must** be initialized in **Millimeters (`mm`)**.

### Step-by-Step Build Sequence
1. Create a clean local working directory for the generated NX parts (e.g., `Documents/V8_CAD/`).
2. Clone this repository:
   ```bash
   git clone https://github.com/antoinebrongo-maker/f1-2030-v8-resurgence.git
   ```
3. In **Siemens NX 2412**, create each blank **Model (`Millimeters`)** listed below inside `Documents/V8_CAD/`, press **`Alt + F8`** (*Play Journal*), run the corresponding Python script, and press **`Ctrl + S`** to save:

| Step | Create New Blank NX Part (`mm`) | Run Python Journal (`Alt + F8`) | Approx. Build Time |
| :---: | :--- | :--- | :---: |
| **1** | `00_MASTER_SKELETON.prt` | `journals/00_skeleton/create_00_master_skeleton.py` | ~2 s |
| **2** | `01A_Rotating_Assembly.prt` | `journals/01_ice_core/create_01a_rotating_assembly.py` | ~6 s |
| **3** | `01B_Crankcase_Block_TopOpt.prt` | `journals/01_ice_core/create_01b_crankcase_block.py` | ~5 s |
| **4** | `01C_Cylinder_Heads_TopEnd.prt` | `journals/01_ice_core/create_01c_cylinder_heads.py` | ~5 s |
| **5** | `02_Intake_Plenum_ChargeCooler.prt` | `journals/02_intake_plenum/create_02_intake_plenum.py` | ~7 s |
| **6** | `03_Turbo_Exhaust_HotV.prt` | `journals/03_turbo_exhaust/create_03_turbo_exhaust.py` | ~8 s |
| **7** | `04_Hybrid_ERS_MGUK.prt` | `journals/04_hybrid_ers/create_04_hybrid_ers.py` | ~5 s |
| **8** | `05_Ancillaries_DrySump.prt` | `journals/05_ancillaries_cooling/create_05_ancillaries_drysump.py` | ~4 s |
| **9** | **`F1_2030_V8_PU_ASM.prt`** | **`journals/00_skeleton/create_f1_2030_master_asm.py`** | **~3 s** |

> **Tip — Incremental Assembly Updates:** `create_f1_2030_master_asm.py` automatically scans both active NX session tabs and `Documents/V8_CAD/`, skips already-mounted components (preventing duplicates), attaches newly created subsystems at `(0, 0, 0)` with `"Entire Part"` reference sets, and enables Layers `20..70`.

---

## 7. Interactive Show-Car Layer Governance (`Ctrl + L`)

In `F1_2030_V8_PU_ASM.prt`, subsystems are organized across a structured motorsport CAD layer schema so engineers can isolate systems or reveal internal cutaways in a single click via **`Ctrl + L`** (*Layer Settings*):

<p align="center">
  <img src="./docs/assets/nx_full_pu_cutaway_xray.jpg" alt="F1 2030 V8 Power Unit — Show-Car X-Ray Cutaway (Layers 24, 25 & 43 Hidden in Siemens NX 2412)" width="88%">
  <br>
  <em>Interactive X-Ray Cutaway in Siemens NX 2412 (Layers <code>24</code>, <code>25</code> &amp; <code>43</code> toggled OFF): exposing the 180° flat-plane crankshaft, Ti-6Al-4V H-beam conrods, TJI slipper pistons, twin Hot-V turbo impellers &amp; 3-stage MGU-K spur gear cascade.</em>
</p>

| NX Layer Range | Subsystem / Component Group | Show-Car Inspection Tip |
| :---: | :--- | :--- |
| **`10 – 13`** | Master Skeleton Datums, Bore Axes, Turbo & MGU-K Axes | Keep hidden in final renders; enable for kinematic/packaging checks |
| **`20 – 23`** | Crankshaft (`20`), Ti Conrods (`21`), TJI Pistons (`22`), DLC Pins (`23`) | Hide Layers `24–25` to inspect complete internal rotating kinematics |
| **`24 – 25`** | Closed-Deck X-Truss Upper Block (`24`) & Dry-Sump Bedplate (`25`) | Structural stressed-member core |
| **`26 – 28`** | Reverse-Flow Heads (`26`), Split CFRP Cam Covers (`27`), 500-bar TJI & $N_2$ (`28`) | Exposed pre-chamber valley architecture |
| **`30 – 32`** | Inconel 4-in-1 Headers (`30`), Twin Hot-V Micro-Turbos (`31`), 2-in-1 Megaphone (`32`) | 100% unshielded mechanical Hot-V showcase |
| **`40 – 42`** | Twin CFRP Side Plenums & 16 Runners (`40`), Conformal W2A Coolers (`41`), Boost Pipes (`42`) | External cool-side charge air path |
| **`43`** | **Overhead Roll-Hoop CFRP Y-Snorkel** | **Toggle OFF** to expose the twin CNC compressor wheels inside the Hot-V |
| **`50 – 52`** | 200 kW MGU-K & Spur Gears (`50`), SiC Inverter & HV Busbars (`51`), 800V Pouch Cells (`52`) | Complete 800V hybrid powertrain |
| **`53`** | **800V Energy Store Ribbed CFRP Top Lid** | **Toggle OFF** to reveal the 6 internal `216S` Pouch modules, 5 cold plates & BMS |
| **`60 – 62`** | RH 5-Stage Oil/Water Pumps (`60`), Front CFRP Swirl Oil Tank (`61`), 14× Ti-6Al-4V Studs (`62`) | Dry-sump lubrication circuit & FIA chassis/gearbox interfaces |
| **`90`** | Translucent FIA Packaging Envelopes (`00_MASTER_SKELETON`) | Enable to verify FIA Reference/Step Plane and turbo/MGU-K clearances |

---

## 8. Repository Structure & Deep-Dive Documentation

```text
.
├── README.md                                          # Master project overview & NX 2412 build guide
├── LICENSE                                            # MIT Open-Source License
├── .gitignore                                         # NX temporary/binary lock filters & Python ignores
├── docs/
│   ├── ENGINEERING_DOSSIER.md                         # Full thermodynamic, mechanical, aerothermal & ERS calculations
│   ├── NXOPEN_CAD_ARCHITECTURE.md                     # NXOpen API architecture, G1 pipe router & Parasolid patterns
│   ├── DECISION_LOG_EN.md                             # Architectural Decision Records (DEC-001 .. DEC-010)
│   └── assets/                                        # Verified Siemens NX 2412 viewport captures
├── journals/
│   ├── 00_skeleton/
│   │   ├── create_00_master_skeleton.py               # Parametric skeleton, datums & FIA check envelopes
│   │   └── create_f1_2030_master_asm.py               # Top-level incremental Power Unit assembly builder
│   ├── 01_ice_core/
│   │   ├── create_01a_rotating_assembly.py            # Hollow flat-plane crank, 8x Ti H-beam rods, 8x TJI pistons
│   │   ├── create_01b_crankcase_block.py              # Closed-deck DMLS X-Truss block & 4-scavenge dry-sump bedplate
│   │   ├── create_01c_cylinder_heads.py               # Reverse-flow DOHC pneumatic heads, CFRP covers & 500-bar TJI
│   │   └── create_01_ice_core_asm.py                  # Standalone ICE Core sub-assembly builder
│   ├── 02_intake_plenum/
│   │   └── create_02_intake_plenum.py                 # Twin CFRP plenums, 16 runners, conformal W2A & Roll-Hoop Y-snorkel
│   ├── 03_turbo_exhaust/
│   │   └── create_03_turbo_exhaust.py                 # Hollow Inconel 4-in-1 headers, twin Hot-V turbos & 2-in-1 megaphone
│   ├── 04_hybrid_ers/
│   │   └── create_04_hybrid_ers.py                    # 200 kW axial-flux MGU-K, spur gears, SiC inverter & 800V Pouch ES
│   └── 05_ancillaries_cooling/
│       └── create_05_ancillaries_drysump.py           # 5-stage oil/water pumps, CFRP swirl oil tank & 14x Ti FIA studs
├── f1_2030_v8_cad_brief.md                            # Original Italian regulatory & packaging brief
└── design_decisions.md                                # Original Italian live co-design decision log
```

### Deep-Dive Technical Documents
- **[Engineering Dossier (`docs/ENGINEERING_DOSSIER.md`)](./docs/ENGINEERING_DOSSIER.md):** Complete kinematic, structural, aerothermal, acoustic, electrical, and ~150 kg mass-budget derivations.
- **[NXOpen CAD Architecture (`docs/NXOPEN_CAD_ARCHITECTURE.md`)](./docs/NXOPEN_CAD_ARCHITECTURE.md):** Deep dive into deterministic Parasolid solid modeling, parametric `Expressions`, analytical 3D G1-tangent tube routing, and NX 2412 Python API engineering patterns.
- **[Architectural Decision Log (`docs/DECISION_LOG_EN.md`)](./docs/DECISION_LOG_EN.md):** Chronological engineering trade-off records (`DEC-001` through `DEC-010`) with exact 3D clearance checks.

---

## 9. License

Released under the [MIT License](./LICENSE). Designed and engineered for computational CAD research, motorsport powertrain design education, and advanced Siemens NX `NXOpen` automation.
