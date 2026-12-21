# Architectural Decision Log (`DEC-001` – `DEC-010`)

> **Chronological Engineering & Spatial Packaging Decision Records for the F1 2030 V8 Power Unit (`Siemens NX 2412` / Python `NXOpen`).**

---

## CAD Environment & Coordinate Baseline

- **CAD Platform:** Siemens NX 2412 (`Millimeters`)
- **Automation Stack:** Python 3 `NXOpen` API (100% native editable Parasolid features, zero static STEP imports)
- **FIA Car-Line Coordinate System (Right-Handed):**
  - `Origin (0, 0, 0)`: Rear Monocoque Survival-Cell Bulkhead (`X = 0`), Car Centerline (`Y = 0`), FIA Reference Plane (`Z = 0`)
  - `+X`: Rearward toward carbon gearbox face (`X = 540.0 mm`)
  - `+Y`: Left-Hand side (`LH`); `-Y`: Right-Hand side (`RH`)
  - `+Z`: Vertically upward (`Z = 50.0 mm` FIA Step Plane; `Z = 90.0 mm` Crankshaft Axis)

---

### `DEC-001` — Forced Induction Topology: Ultra-Compact Twin-Turbo "Hot-V"
- **Status:** Verified in NX 2412 (`00_MASTER_SKELETON`, `03_Turbo_Exhaust_HotV`)
- **Decision:** Adopt an unshielded, low-inertia **Twin-Turbo "Hot-V"** architecture housing two parallel micro-turbochargers inside the 90° V-valley (`Y = ±72.0 mm`, `Z = 368.0 mm`, `X_comp = 336.0 mm`, `X_turb = 428.0 mm`) instead of a single rear-mounted mono-turbo.
- **Engineering Rationale:** With the MGU-H eliminated under the 2030 framework, splitting exhaust mass flow across two smaller low-inertia rotors cuts polar inertia ($J \propto D^5$) by ~65% and places turbine inlets immediately above short 3D-printed Inconel 4-in-1 primaries, virtually eliminating turbo lag while keeping overall powertrain length within `540.0 mm`.
- **3D Clearance Verification:** Minimum clearance between twin turbo housings = `18.0 mm`; verified cylinder-head-to-turbine clearance = `19.1 mm`; top compressor envelope stays well below the `440.0 mm` roll-hoop shadow target.

---

### `DEC-002` — MGU-K Packaging (~200 kW Axial-Flux): Low Left-Hand Crankcase Cradle (`Option A`)
- **Status:** Verified in NX 2412 (`01B_Crankcase_Block_TopOpt`, `04_Hybrid_ERS_MGUK`)
- **Decision:** Package the `Ø 180.0 × 102.0 mm` axial-flux MGU-K parallel to the crankshaft on the lower Left-Hand (`+Y`) flank of the crankcase at `(X = 455.0, Y = +275.0, Z = 145.0 mm)`, coupled to the crankshaft tail via a 3-stage rear CNC spur gear train (`X = 540.5 .. 562.5 mm`).
- **Engineering Rationale:** Exploits the lower flank volume freed by the Reverse-Flow Hot-V exhaust, adds zero axial overhang to the wheelbase, keeps the `~10.5 kg` electric machine at an ultra-low center of gravity, and laterally counter-balances the Right-Hand (`-Y`) dry-sump/water pump train.
- **3D Clearance Verification:** Lowest stator point sits at `Z = 55.0 mm` (`+5.0 mm` above the `Z = 50.0 mm` FIA Step Plane); clearance to lower LH cylinder bank wall = `7.6 mm`.

---

### `DEC-003` — Core V8 Combustion Geometry & `+20.0 mm` Bank Stagger
- **Status:** Verified in NX 2412 (`00_MASTER_SKELETON`, `01A..01C`)
- **Decision:** Fix unitary cylinder dimensions to `80.0 mm` bore × `53.0 mm` stroke (`2,131.26 cm³` across 8 cylinders at 90°), `101.0 mm` bore pitch, `168.0 mm` deck height, `120.0 mm` conrod length, `Z = 90.0 mm` crank height, and stagger the Right-Hand (`-Y`) cylinder bank **`+20.0 mm` rearward** relative to the Left-Hand (`+Y`) bank.
- **Spatial Coordinates:**
  - `LH` Cylinders (`1..4`): `X = 115.0, 216.0, 317.0, 418.0 mm`
  - `RH` Cylinders (`5..8`): `X = 135.0, 236.0, 337.0, 438.0 mm`

---

### `DEC-004` — Rotating Assembly (`01A`): Hollow Flat-Plane Knife-Edge Crank, Ti H-Beam Rods & TJI Pistons
- **Status:** Verified in NX 2412 (`01A_Rotating_Assembly.prt` — 25 native solid bodies)
- **Decision:**
  - **Crankshaft:** `180°` flat-plane (`UDDU` pin phasing), 5× `Ø 45.0 mm` hollow mains (`Ø 20 mm` bore), 4× `Ø 38.0 × 40.2 mm` hollow shared crankpins (`Ø 18 mm` bore, `+15.0 mm` radial overlap), 8× aerodynamic knife-edge counterweights (`R = 56.0 mm`), and lightened `Ø 86.0 mm` rear drive flange.
  - **Conrods:** 8× forged Ti-6Al-4V H-beam rods (`120.0 mm` length, `19.6 mm` width paired side-by-side on each crankpin).
  - **Pistons:** 8× box-in-box slipper Al-Li pistons (`Ø 79.85 mm`, compression height `20.6 mm` -> `0.90 mm` TDC squish clearance, central TJI bowl, dual ring grooves, `Ø 18 / Ø 11 mm` hollow DLC wrist pins).
- **Derived Downstream Constraint:** Maximum rotating sweep radius `Crank_Max_Sweep_R = 57.0 mm` -> sets minimum internal crankcase/bedplate bay radius to `61.5 mm`.

---

### `DEC-005` — Stressed Crankcase (`01B`): Closed-Deck DMLS Diagonal X-Truss & 4-Scavenge Dry-Sump Bedplate
- **Status:** Verified in NX 2412 (`01B_Crankcase_Block_TopOpt.prt` — including V-valley seal validation in `01_ICE_CORE_ASM`)
- **Decision:** Construct a 2-piece stressed aluminum crankcase featuring:
  1. Closed-deck upper block with **4 bays of exposed DMLS diagonal X-trusses** transferring shear/torsion directly between the `X = 0` monocoque mounts and `X = 540 mm` gearbox bellhousing, an intrinsically sealed 90° V-valley (`16.0 mm` solid bore walls), and monolithic twin-ring LH MGU-K cradle bosses.
  2. Structural dry-sump bedplate sculpted tightly around `R_bay = 61.5 mm` with 4 dedicated RH (`-Y`) scavenge extraction ports (`Y = -92, Z = 34 mm`).

---

### `DEC-006` — Cylinder Heads (`01C`): Reverse-Flow Hot-V, Nitrogen Pneumatic Valvetrain & 500-bar TJI
- **Status:** Verified in NX 2412 (`01C_Cylinder_Heads_TopEnd.prt` — 8 native solid bodies)
- **Decision:** Model ultra-low-profile (`54.0 mm` casting + `24.0 mm` split CFRP cam covers) DOHC pneumatic-valve cylinder heads with `Ø 33.0 mm` inner Hot-V exhaust ports, dual `2 × Ø 25.5 mm` outer intake ports per cylinder, front anodized blue $N_2$ pneumatic regulators, and an open central cam-cover valley exposing the **8 central TJI pre-chamber towers** and **500-bar e-fuel rails**.

---

### `DEC-007` — Exhaust & Acoustic Architecture (`03`): Exposed Inconel 4-in-1 Headers & Central 2-in-1 Megaphone
- **Status:** Verified in NX 2412 (`03_Turbo_Exhaust_HotV.prt`)
- **Decision:**
  - Leave the entire Hot-V **100% mechanically exposed** (no covering heat shields) to showcase the hollow 3D-printed Inconel 718 4-in-1 headers (`OD 32 / ID 28 mm`), sculpted dog-bone M6 flanges, conical merge collectors (`|Y| = 54 mm, Z ≥ 284 mm`), and twin micro-turbos with electric wastegate actuators.
  - Route both turbine downpipes (`Ø 50 / Ø 46 mm`) into a **single central 2-in-1 Y-collector (`Y = 0, Z = 338 mm`)** feeding a **conical F1 acoustic megaphone (`Ø 58 → Ø 88 mm`)** flanked by **2 independent `Ø 26 / Ø 22 mm` wastegate screamer pipes** (`Option A`).

---

### `DEC-008` — Charge Air System (`02`): External Twin CFRP Side Plenums, Conformal W2A Coolers & Toggleable Y-Snorkel
- **Status:** Verified in NX 2412 (`02_Intake_Plenum_ChargeCooler.prt`)
- **Decision:**
  - Mount **2 tapered external CFRP plenums (`|Y| = 248.0 mm, Z = 286.0 mm`)** feeding **16 individual curved runners** (`2 × Ø 28 / Ø 23.5 mm` per cylinder) arched over the LH MGU-K cradle.
  - Integrate **2 conformal CNC Water-to-Air (`W2A`) intercooler cores (`Z = 344.0 mm`)** directly atop the plenums, connected to the compressor outlets via G1-tangent boost tubes with anodized blue Wiggins clamps.
  - Place the overhead **Roll-Hoop CFRP Ram-Air Y-Snorkel** on dedicated **Layer `43`** for one-click visibility toggling.

---

### `DEC-009` — 800V Hybrid ERS (`04`): Housing-Integrated SiC Inverter & `216S` 6-Module Pouch Energy Store
- **Status:** Verified in NX 2412 (`04_Hybrid_ERS_MGUK.prt`)
- **Decision:**
  - Bolt a compact cylindrical **SiC Inverter (`X = 332..404, Y = +278, Z = 132, Ø 132 mm`)** directly onto the front face of the MGU-K (`17.2 mm` clearance to LH intake runners), linked to the survival-cell battery via **2 rigid shielded `Ø 15 mm` HV busbars** with blue Deutsch HV connectors.
  - Populate the structural survival-cell CFRP battery tub (`X = -460..-36, Y = ±175, Z = 22..138 mm`) with **6 Ultra-High-Power `216S` (`800V`, `~2.5 MJ`) Pouch Cell Modules** (`2 × 3` grid) interleaved with **5 CNC dielectric liquid cold plates** and a forward **BMS/IMD** unit (`Layer 52`), enclosed by a removable ribbed CFRP lid on toggleable **Layer `53`**.

---

### `DEC-010` — Dry-Sump Ancillaries & FIA Stressed Interfaces (`05` & `06`)
- **Status:** Generated & Anti-Tangency Verified (`05_Ancillaries_DrySump.prt`)
- **Decision:**
  - **Layer `60`:** Mount a **5-stage modular CNC dry-sump oil pump** (`4 scavenge + 1 HP` @ `Y = -126, Z = 46 mm`, keeping `|Y|_max = 149 mm < 150 mm` FIA Reference Plane limit) mated via blue Wiggins couplers to the 4 bedplate scavenge ports, paired with an enclosed gear-driven **front RH centrifugal CNC water pump** (`Z = 96 mm`).
  - **Layer `61`:** Mount a conformal vertical **CFRP Oil Bell-Tank (`X = -62, Y = 0, Z = 145..305 mm`)** ahead of the `X = 0` bulkhead above the rear of the Energy Store, topped by a **CNC Centrifugal Swirl De-Aerator Dome (`Z = 303..352 mm`)** and plumbed with **2 G1-tangent `AN-16` oil lines**.
  - **Layer `62`:** Populate all **14× Ti-6Al-4V FIA structural fasteners** (`6` calibrated front monocoque studs with 12-point flanged nuts at `X = 0.0 mm` + `8` rear carbon gearbox bellhousing bolts/dowels at `X = 540.0 mm`, with `GBX_IN_LH` flush-mounted to clear the MGU-K spur gear cascade).
