# F1 2030 V8 Resurgence — Senior Powertrain Engineering Dossier

> **Comprehensive Mechanical, Thermodynamic, Structural, Aerothermal, Acoustic, and 800V Hybrid ERS Design Specification for the Parametric 2.1L 90° Twin-Turbo Hot-V Formula 1 Power Unit.**

---

## 1. Executive Philosophy & Regulatory Baseline

The Formula 1 2030 Power Unit concept addresses the fundamental mass and packaging trade-offs of modern hybrid Grand Prix powertrains:
1. **35 kg Power Unit Mass Reduction (`~185 kg → ~150 kg`):** Achieved by deleting the MGU-H, right-sizing the Energy Store from 4.0 MJ (`~35 kg` enclosure) down to **~2.5 MJ (`~18–22 kg` structural CFRP survival-cell pack)**, replacing heavy radial-flux electric machines with a **~200 kW axial-flux ("pancake") MGU-K**, and exploiting **Laser Powder Bed Fusion (LPBF / DMLS)** structural topology optimization across the stressed crankcase and Inconel exhaust manifolds.
2. **R&D Cost Continuity via Single-Cylinder Inheritance:** Retaining the statutory FIA 2026 single-cylinder combustion chamber (`B = 80.0 mm`, `S = 53.0 mm`, `Pitch = 101.0 mm`, active/passive pre-chamber Turbulent Jet Ignition, `CR = 16.0:1`) allows direct transfer of e-fuel flame-propagation and injector spray research from 1.6L V6 single-cylinder dynos to an 8-cylinder `2,131.26 cm³` architecture.
3. **100% Advanced Sustainable e-Fuel & Acoustic Restoration:** Eliminating the MGU-H turbine energy-harvesting choke restores tailpipe exhaust pressure pulsations. Paired with a `180°` flat-plane crankshaft spinning to **16,500 RPM** and a central **2-in-1 conical F1 megaphone**, the engine recovers high-frequency V8 acoustic harmonics while maintaining >50% brake thermal efficiency (`BTE`).

---

## 2. Internal Combustion Engine Kinematics & Rotating Assembly (`01A`)

### 2.1 Unitary & Total Displacement Geometry
- **Bore ($B$):** $80.0\text{ mm}$
- **Stroke ($S$):** $53.0\text{ mm}$ (Crank throw radius $r = S / 2 = 26.5\text{ mm}$)
- **Bore-to-Stroke Ratio ($B/S$):** $1.5094$ (oversquare high-RPM breathing geometry allowing large intake/exhaust valve curtain areas without excessive piston mass)
- **Unitary Swept Volume ($V_u$):**
  $$V_u = \frac{\pi}{4} B^2 S = \frac{\pi}{4} (8.0\text{ cm})^2 (5.3\text{ cm}) = 266.408\text{ cm}^3$$
- **Total Swept Volume ($V_d$, 8 Cylinders):**
  $$V_d = 8 \times V_u = \mathbf{2,131.26\text{ cm}^3}$$

### 2.2 High-Speed Piston Kinematics at 16,500 RPM
With a forged Ti-6Al-4V connecting rod center-to-center length $L = 120.0\text{ mm}$, the crank-to-rod ratio is:
$$\lambda = \frac{r}{L} = \frac{26.5\text{ mm}}{120.0\text{ mm}} = \mathbf{0.22083}$$

At the design redline $N = 16,500\text{ RPM}$ ($\omega = 2\pi N / 60 = 1,727.88\text{ rad/s}$):
- **Mean Piston Speed ($v_{p,\text{mean}}$):**
  $$v_{p,\text{mean}} = \frac{2 \cdot S \cdot N}{60} = 2 \times 0.053\text{ m} \times 275\text{ s}^{-1} = \mathbf{29.15\text{ m/s}}$$
  *(Well within proven F1 DLC-coated Al-Li / forged steel-crown slipper piston limits of ~28–31 m/s.)*
- **Peak Piston Acceleration at Top Dead Center ($a_{\text{TDC}}$):**
  $$a_{\text{TDC}} = \omega^2 r (1 + \lambda) = (1727.88)^2 \times 0.0265 \times (1 + 0.22083) \approx \mathbf{96,592\text{ m/s}^2}\;\;(\approx \mathbf{9,846\,g})$$

### 2.3 Ultralight `180° UDDU` Flat-Plane Crankshaft & Bank Stagger
- **Pin Phasing:** `0° – 180° – 180° – 0°` (`Up – Down – Down – Up`), providing uniform `180°` crank-angle firing intervals within each 4-cylinder bank without heavy cross-plane balance counterweights.
- **Torsional Stiffness via Radial Overlap:** Main journals (`Ø 45.0 mm`, exceeding the `44.95 mm` FIA minimum) and shared crankpins (`Ø 38.0 mm × 40.2 mm` width) sit at a throw radius of `26.5 mm`, yielding a **positive radial journal overlap**:
  $$\Delta R_{\text{overlap}} = \frac{D_{\text{main}} + D_{\text{pin}}}{2} - r = \frac{45.0 + 38.0}{2} - 26.5 = \mathbf{+15.0\text{ mm}}$$
- **Mass & Windage Reduction:** Both main journals (`Ø 20.0 mm` ID) and crankpins (`Ø 18.0 mm` ID) are gun-drilled hollow, while the 8 counterweights (`R = 56.0 mm`) feature chamfered **knife-edge aerodynamic profiles** to slice through crankcase oil mist at peripheral speeds exceeding `96 m/s`.
- **Bank Stagger (`+20.0 mm` RH):** Side-by-side forged Ti-6Al-4V H-beam connecting rods (`19.6 mm` big-end width each, `0.33 mm` axial oil-clearance stages on `40.2 mm` pins) dictate an exact **`+20.0 mm` longitudinal offset** of the Right-Hand (`-Y`) cylinder bank relative to the Left-Hand (`+Y`) bank:
  - **LH Bank (`+Y`, Cylinders 1–4):** `X = 115.0, 216.0, 317.0, 418.0 mm`
  - **RH Bank (`-Y`, Cylinders 5–8):** `X = 135.0, 236.0, 337.0, 438.0 mm`
  - **Shared Crankpin Centers:** `X = 125.0, 226.0, 327.0, 428.0 mm`
- **TDC Deck Clearance:** With `Deck_Height = 168.0 mm`, crank throw `26.5 mm`, rod length `120.0 mm`, and slipper piston compression height `20.6 mm`, the piston crown reaches $26.5 + 120.0 + 20.6 = 167.1\text{ mm}$ along the cylinder axis, establishing a precise **`0.90 mm` mechanical squish clearance** below the head gasket deck plane.

---

## 3. Stressed-Member Crankcase & DMLS X-Truss Exoskeleton (`01B`)

In Formula 1, the engine crankcase and cylinder heads act as a **fully stressed chassis member**, carrying all rear suspension cornering, braking, aerodynamic downforce, and impact loads between the carbon survival cell (`X = 0.0 mm`) and the 8-speed carbon gearbox (`X = 540.0 mm`).

<p align="center">
  <img src="./assets/nx_01b_crankcase_block_verified.jpg" alt="01B Closed-Deck DMLS X-Truss Crankcase & Sculpted Dry-Sump Bedplate" width="76%">
</p>

1. **Closed-Deck Upper Block with Exposed Diagonal X-Truss Exoskeleton:**
   - Designed around high-strength additive manufacturing / semi-solid aerospace aluminum alloys (`Scalmalloy / AlSi10Mg / A20X`), the outer flank walls carry **four bays of exposed diagonal X-trusses** aligned directly with the 5 main bearing bulkheads (`X = 74.5, 175.5, 276.5, 377.5, 478.5 mm`).
   - Diagonal shear struts convert global bending and torsional torque between the upper/middle monocoque studs (`Z = 134..226 mm`) and the rear bellhousing flange into pure axial tension/compression paths, eliminating dead parasitic wall thickness.
2. **Sealed 90° Hot-V Valley:**
   - Inner bank walls (`t = -56.0 mm` in local bank coordinates) converge seamlessly onto the central main-bearing gallery saddle, maintaining **`16.0 mm` of solid structural/water-jacket wall** around the `Ø 80.0 mm` cylinder liners while thermally isolating the crankcase from the overhead Hot-V exhaust headers.
3. **Integrated Twin-Ring LH MGU-K Structural Cradle:**
   - Two CNC-bored structural mounting rings are cast/printed monolithically onto the lower Left-Hand (`+Y`) flank centered at `(Y = +275.0 mm, Z = 145.0 mm)` to clamp the `Ø 180 mm` axial-flux MGU-K stator housing directly into the main bulkhead load structure without bolt-on adapter brackets.
4. **Sculpted Dry-Sump Lower Bedplate:**
   - Wraps tightly around the `R_sweep = 57.0 mm` rotating assembly envelope with an internal crank-bay radius `R_bay = 61.5 mm` (`4.5 mm` windage-stripping clearance), individual crank-bay windage partitions, and **4 dedicated Right-Hand (`-Y`) tangential scavenge ports** (`X = 125, 226, 327, 428 mm; Y = -92 mm, Z = 34 mm`).

---

## 4. Reverse-Flow Hot-V Cylinder Heads, Pneumatic Valvetrain & 500-bar TJI (`01C`)

<p align="center">
  <img src="./assets/nx_01c_cylinder_heads_verified.jpg" alt="01C Reverse-Flow DOHC Pneumatic Cylinder Heads with 500-bar TJI Rails" width="76%">
</p>

### 4.1 Reverse-Flow Porting Rationale ("Hot-V" vs. Conventional Outboard Exhaust)
Conventional V-engines place intake plenums inside the V and hot exhaust headers outboard. Reversing this flow for the 2030 Twin-Turbo V8 delivers three decisive F1 advantages:
- **Zero-Lag Turbine Enthalpy Preservation (Critical Without MGU-H):** With no electric motor on the turbo shaft (`MGU-H` banned), transient boost response depends entirely on exhaust pulse energy and rotor inertia. Placing the `Ø 33.0 mm` exhaust ports inside the 90° V shortens primary runner length by >55%, minimizing wall heat loss and gas volume before the turbine nozzles.
- **Extreme Sidepod Undercut & Coke-Bottle Aerodynamics:** Removing glowing `950 °C` Inconel headers and bulky ceramic heat shields from the outer flanks allows carbon bodywork and radiator ducting to shrink-wrap tightly around the cool external CFRP intake plenums.
- **Zero Intake Charge Heat Soak:** Fresh compressed air enters from the cool outer flanks (`2 × Ø 25.5 mm` twin siamesed intake ports per cylinder) completely separated from the hot central valley.

### 4.2 Nitrogen ($N_2$) Pneumatic Valve Return & 500-bar TJI Combustion
- **Vertical Compaction:** Replacing coil springs (which surge above ~13,000 RPM) with pressurized nitrogen ($N_2$) pneumatic cylinders reduces total head casting height to **`54.0 mm`** plus **`24.0 mm` split structural CFRP cam covers**, lowering the top-end center of gravity. Front anodized blue $N_2$ pressure regulator towers sit at the nose of each bank.
- **Active Pre-Chamber Turbulent Jet Ignition (`TJI`):** An open central valley between the intake and exhaust camshaft covers houses **8 central TJI pre-chamber towers** fed by **500-bar stainless e-fuel rails**. Supersonic radical jets discharge through multi-orifice pre-chamber nozzles into the main `Ø 80.0 mm` bore, enabling ultra-fast, knock-resistant lean burn ($\lambda \approx 1.35 - 1.45$) at a `16.0:1` compression ratio on 100% sustainable e-fuel.

---

## 5. Twin-Turbo Hot-V & Acoustic 2-in-1 Megaphone Exhaust (`03`)

### 5.1 Additive-Manufactured Hollow Inconel 718 4-in-1 Manifolds
- Each bank feeds its dedicated micro-turbocharger through four `OD 32.0 mm / ID 28.0 mm` (`2.0 mm` wall) hollow Inconel 718 primaries bolted via sculpted CNC/DMLS **dog-bone M6 flanges** (`19.1 mm` verified clearance between cylinder head inner walls and turbo housings).
- The four primaries converge into a DMLS conical **4-in-1 merge collector** (`|Y| = 54.0 mm, Z ≥ 284.0 mm`) feeding directly into the radial/mixed-flow turbine volute (`X = 428.0 mm, Y = ±72.0 mm, Z = 368.0 mm`).

### 5.2 Twin Micro-Turbos & Acoustic Tailpipe Synthesis
- **Low-Inertia Rotor Sizing:** Splitting mass flow across two smaller parallel turbochargers reduces polar moment of inertia ($J \propto D^5$) by ~65% compared to a single large FIA mono-turbo, delivering instantaneous throttle response out of slow corners without MGU-H torque assist.
- **Acoustic 2-in-1 Central Conical Megaphone (`Option A`):** Both turbine outlets (`Ø 50 / Ø 46 mm` downpipes) cross-couple inside a central **2-in-1 Y-collector (`Y = 0.0 mm, Z = 338.0 mm`)** feeding a divergent **conical F1 megaphone (`Ø 58.0 → Ø 88.0 mm`)**. Cross-coupling both flat-plane banks into a single horn merges all 8 firing pulses per 2 crank revolutions:
  $$f_{\text{fundamental}} = \frac{8\text{ firings}}{2\text{ rev}} \times \frac{16,500\text{ RPM}}{60} = \mathbf{1,100\text{ Hz}}$$
  Flanking the main megaphone are **two independent `Ø 26 / Ø 22 mm` electric-wastegate screamer pipes**, providing active boost control and raw un-muffled bypass acoustics at full load.

---

## 6. External Twin-Plenum Intake, Conformal W2A Intercoolers & Y-Snorkel (`02`)

1. **Overhead Roll-Hoop Ram-Air Y-Snorkel (`Layer 43`):** Splits dynamic airbox pressure smoothly from `(X = 180, Y = 0, Z = 468 mm)` down into both compressor bellmouths (`X = 304, Y = ±72, Z = 368 mm`). Placed on dedicated **Layer `43`** so it can be toggled off in NX to showcase the exposed billet compressor impellers.
2. **G1-Tangent Boost Ducts & Conformal Water-to-Air Charge Coolers (`Layers 41–42`):** Compressed charge air exits each compressor scroll into G1-tangent aluminum boost pipes secured with **anodized blue Wiggins motorsport quick-clamps**, entering **twin conformal CNC Water-to-Air (`W2A`) intercooler cores** (`Z = 344.0 mm`) perched directly above each side plenum. Liquid-to-air heat exchange avoids bulky sidepod air-to-air ducting and minimizes pressurized boost volume (further reducing throttle lag).
3. **Aerodynamic Twin CFRP Plenums & 16 Curved Runners (`Layer 40`):** Tapered carbon-fiber plenums (`|Y| = 248.0 mm, Z = 286.0 mm`) feed **16 individual curved CFRP runners** (`2 × OD 28.0 / ID 23.5 mm` per cylinder). On the Left-Hand side, the runner curvature is geometrically tailored to arch cleanly over the MGU-K structural cradle rings while maintaining **`17.2 mm` minimum clearance** to the SiC inverter housing.

---

## 7. 800V Hybrid ERS: 200 kW Axial-Flux MGU-K, SiC Inverter & `216S` Pouch ES (`04`)

<p align="center">
  <img src="./assets/nx_04_hybrid_ers_verified.jpg" alt="04 Hybrid ERS — 200 kW Axial-Flux MGU-K, Spur Gear Cascade, SiC Inverter & 800V 216S Pouch Battery" width="76%">
</p>

### 7.1 Low-CG LH Axial-Flux MGU-K (`200 kW`) & 3-Stage Rear Spur Gear Cascade
- **Spatial Packaging (`Option A`):** Mounted parallel to the crankshaft on the lower Left-Hand crankcase flank at `(X = 455.0, Y = +275.0, Z = 145.0 mm)` with outer diameter `Ø 180.0 mm` and axial length `102.0 mm`.
  - Lowest point sits at `Z = 145.0 - 90.0 = 55.0 mm`, preserving a **`+5.0 mm` statutory margin above the FIA Step Plane (`Z = 50.0 mm`)**.
  - Axial-flux ("pancake") permanent-magnet rotor topology achieves **~18–20 kW/kg** specific power (`~10.5 kg` machine mass) and zero overhang beyond `Block_Length = 540.0 mm`, preserving ultra-short wheelbase agility.
- **3-Stage CNC Spur Gear Train (`X = 540.5 .. 562.5 mm`):** Transfers ±200 kW bidirectional torque between the crankshaft tail gear (`Y = 0, Z = 90`) and the MGU-K shaft (`Y = +275, Z = 145`) via two intermediate idler gears running on the rear bellhousing face.
- **Direct Housing-Integrated SiC Inverter (`Layer 51`):** Co-packaged directly onto the front face of the MGU-K (`X = 332..404 mm, Ø 132 mm`) using 1200V Silicon Carbide (`SiC`) MOSFET power modules, eliminating heavy 3-phase AC phase cables between chassis and engine.

### 7.2 800V Survival-Cell Structural Energy Store (`~2.5 MJ`, `216S` Pouch Architecture)
- **Enclosure Geometry:** Recessed into the carbon monocoque floor directly ahead of the `X = 0` firewall (`X = -460.0 .. -36.0 mm`, `Y = ±175.0 mm`, `Z = 22.0 .. 138.0 mm`), keeping battery mass (`~20 kg`) just `22 mm` above the FIA Reference Plane for maximum vertical CG reduction.
- **Internal Cell Chemistry & Topology (`Layer 52`, viewable by hiding Lid `Layer 53`):**
  - **6 Ultra-High-Power Lithium-Silicon Anode Pouch Modules** arranged in a `2 × 3` structural bay (`36S` per module = **`216S1P` total**, nominal **`799.2 V`**, peak **`907.2 V`** at `4.20 V/cell`).
  - Operating at **800V+** cuts DC traction current at `200 kW` down to **`~250 A`** (vs. `~500 A` on 400V systems), quartering $I^2R$ busbar heating losses ($P_{\text{loss}} \propto I^2$) and allowing compact **`Ø 15.0 mm` rigid shielded HV busbars** with anodized blue motorsport Deutsch HV connectors.
  - Interleaved with **5 precision CNC micro-channel dielectric liquid cold plates** plus a forward **BMS & Dual-Channel IMD (Insulation Monitoring Device)** electronics bay.

---

## 8. 5-Stage Dry-Sump Lubrication, Swirl Bell-Tank & FIA Titanium Interfaces (`05` & `06`)

### 8.1 Lateral Mass Balance & FIA Reference Plane Compliance (`Layer 60`)
To counter-balance the Left-Hand MGU-K (`Y = +275 mm`), all mechanical fluid pumps are consolidated along the lower Right-Hand (`-Y`) crankcase skirt at `(Y = -126.0 mm)`:
- **5-Stage Modular CNC Oil Pump (`Z = 46.0 mm`):** Comprises 4 dedicated crankcase-bay scavenge stages (`X = 125..428 mm`, mated directly to the 4 bedplate scavenge ports via blue Wiggins sleeves) plus 1 front High-Pressure (`HP`) main-gallery supply stage (`X = 74..108 mm`).
  - Outer lateral extremity at `Z < 50 mm` reaches `|Y|_max = 126 + 23 = 149.0 mm`, strictly respecting the **`|Y| ≤ 150.0 mm` FIA Reference-to-Step-Plane narrow floor box**.
- **Centrifugal CNC Water Pump (`X = 32..66 mm, Y = -126.0 mm, Z = 96.0 mm`):** Driven via an enclosed vertical auxiliary spur tower (`Z = 46..96 mm`) directly above the front oil-pump shaft.

### 8.2 Conformal Front CFRP Oil "Bell-Tank" & Swirl De-Aerator (`Layer 61`)
- Packaged in the zero-drag pyramidal space above the rear half of the Energy Store and immediately ahead of the `X = 0` bulkhead (`X = -62.0 mm, Y = 0.0 mm, Z = 145.0 .. 352.0 mm`).
- Aerated scavenge oil enters tangentially at the top of the **CNC aluminum Centrifugal Swirl De-Aerator Dome (`Z = 303..352 mm`)** via an `AN-16` G1-tangent return line, separating entrained crankcase blow-by gases under high-$g$ cornering/braking before feeding pure de-aerated oil from the tank floor (`Z = 162 mm`) back to the HP stage.

### 8.3 Stressed-Member Titanium Fastener Kit (`Layer 62`)
All primary structural interfaces are modeled with **Ti-6Al-4V (`Grade 5`)** calibrated studs, 12-point flanged nuts, and hollow shear dowels:
- **6× Front Monocoque Bulkhead Studs (`X = 0.0 mm`):** Upper pair (`Y = ±126, Z = 226 mm`), Middle pair (`Y = ±108, Z = 134 mm`), and Lower Bedplate pair (`Y = ±82, Z = 44 mm`).
- **8× Rear Carbon Gearbox Bellhousing Studs/Dowels (`X = 540.0 mm`):** Distributed symmetrically for maximum polar moment of inertia ($J_p$), with the inner-left bolt (`GBX_IN_LH` at `Y = +82, Z = 108 mm`) recessed flush at `X = 540.0 mm` to provide unobstructed axial clearance for the 3-stage MGU-K spur gear cascade (`X = 540.5..562.5 mm`).

---

## 9. FIA ~150 kg Dry Mass Budget & CAD Material Assignment Reference

Assigning the aerospace material densities below to the corresponding NX Layers inside Siemens NX (*Tools -> Materials -> Assign Materials* / *Measure Bodies*) validates alignment with the **~150 kg FIA 2030 dry Power Unit target**:

| Subsystem | NX Layers | Primary Aerospace Materials | Reference Density ($\text{g/cm}^3$) | Target Mass Budget (kg) |
| :--- | :---: | :--- | :---: | :---: |
| **01A — Rotating Assembly** | `20 – 23` | Maraging Steel / 300M Crank (`20`), Ti-6Al-4V Rods (`21`), Al-Li Pistons (`22`), DLC Steel Pins (`23`) | `7.85 / 4.43 / 2.65` | **18.5 – 20.0 kg** |
| **01B — Stressed Block & Bedplate** | `24 – 25` | DMLS Scalmalloy / A20X Aluminum + Nikasil/MMC Liners | `2.68 – 2.72` | **37.0 – 39.5 kg** |
| **01C — Reverse-Flow Heads & TJI** | `26 – 28` | A356-T6 / DMLS Al Alloy (`26`), Prepreg CFRP Covers (`27`), Stainless/Ti TJI (`28`) | `2.70 / 1.55 / 4.43` | **26.5 – 28.0 kg** |
| **02 — Plenums, W2A & Y-Snorkel** | `40 – 43` | Autoclave CFRP Plenums & Snorkel (`40, 43`), Brazed 6061-T6 W2A Cores (`41, 42`) | `1.55 / 2.70` | **8.5 – 9.8 kg** |
| **03 — Hot-V Turbos & Inconel Exhaust** | `30 – 32` | LPBF Inconel 718 Headers & Megaphone (`30, 32`), TiAl / Ni-Superalloy Micro-Turbos (`31`) | `8.19 / 4.43 / 2.70` | **16.5 – 18.5 kg** |
| **04 — Axial-Flux MGU-K, SiC & 800V ES** | `50 – 53` | NdFeB/Cu/Al Axial-Flux + Case-Hardened Gears (`50`), SiC/Cu Busbars (`51`), Li-Si Pouch + CFRP (`52, 53`) | `Composite Assembly` | **31.0 – 34.5 kg** *(~12.5 kg MGU-K/Inv + ~20 kg ES)* |
| **05 & 06 — Dry-Sump Pumps, Tank & Studs** | `60 – 62` | Billet 7075-T6 Pumps (`60`), CFRP/Al Swirl Tank (`61`), Ti-6Al-4V Studs (`62`) | `2.81 / 1.55 / 4.43` | **8.5 – 9.7 kg** |
| **TOTAL F1 2030 V8 POWER UNIT** | **`20 – 62`** | **Multi-Material Stressed Hybrid Powertrain** | — | **146.5 – 160.0 kg (Nominal: ~151 kg)** |
