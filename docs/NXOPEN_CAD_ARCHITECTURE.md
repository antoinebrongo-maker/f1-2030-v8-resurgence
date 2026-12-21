# F1 2030 V8 Resurgence — Siemens NX 2412 `NXOpen` Parametric Code-to-CAD Architecture

> **Software Architecture, Parasolid Kernel Modeling Patterns, Analytical 3D G1-Tangent Tube Routing, and Parametric Governance Behind the F1 2030 V8 Power Unit Codebase.**

---

## 1. Computational CAD Design Principles

Building an entire multi-subsystem Formula 1 Power Unit purely through Python `NXOpen` scripts requires treating CAD geometry with the same rigor as production systems software:

1. **Zero Recorded Macro Fragility:** Standard NX macro recordings rely on transient topological journal identifiers (e.g., `workPart.Features.FindObject("HANDLE R-4192")`, face edge tags, or viewport pick coordinates) that shatter the moment an upstream parameter changes. In this codebase, **100% of object references are captured programmatically in Python memory** at creation time (`feat.GetBodies()`, analytical vector rules, and collector builders).
2. **Idempotent Self-Cleaning Journals:** Every script starts by scanning `work_part.Features`, preserving only the base `NXOpen.Features.DatumCsys`, and batch-deleting prior features inside an invisible `UndoMark` via `session.UpdateManager.AddObjectsToDeleteList(old_feats)`. You can tweak any dimension in Python and press `Alt + F8` repeatedly in the same open `.prt` file without manual cleanup.
3. **Car-Line Absolute Coordinate Assembly (`I₃` Transform):** All subsystems derive their spatial locations analytically from the shared **FIA Car-Line Coordinate System** (`Origin = Rear Monocoque Bulkhead / Centerline / Reference Plane`). Consequently, `create_f1_2030_master_asm.py` mounts every subsystem at `(0.0, 0.0, 0.0)` with an identity orientation matrix `I₃` and `"Entire Part"` reference sets — completely immune to broken face-mate constraints during parametric regeneration.

---

## 2. Master Parametric `Expressions` Schema

All primary geometric drivers are registered natively in Siemens NX's **Expressions Table (`Ctrl + E`)** with explicit `MilliMeter` or `Degrees` units via `work_part.Expressions.CreateWithUnits(...)`:

| NX Expression Name | Nominal Value | Unit | Governing Subsystem(s) & Downstream Role |
| :--- | :---: | :---: | :--- |
| `ICE_Bore` | `80.0` | `mm` | `00, 01A, 01B, 01C` — Cylinder liner bore, slipper piston OD (`Bore - 0.15`), head chamber pitch |
| `ICE_Stroke` | `53.0` | `mm` | `00, 01A, 01B` — Crankpin throw radius (`Stroke / 2 = 26.5 mm`), TDC/BDC kinematics |
| `ICE_Pitch` | `101.0` | `mm` | `00..05` — Axial spacing of all 8 bores, main bulkheads, exhaust/intake ports, and scavenge stages |
| `ICE_V_Angle` | `90.0` | `deg` | `00, 01B, 01C, 02, 03` — ±45° bank centerplane unit vectors $\mathbf{u}_{\text{bank}}, \mathbf{t}_{\text{bank}}$ |
| `ICE_Deck_Height` | `168.0` | `mm` | `00, 01A, 01B, 01C` — Crankshaft axis to cylinder head gasket plane distance |
| `ICE_Conrod_Length` | `120.0` | `mm` | `00, 01A` — Forged Ti-6Al-4V H-beam center-to-center length |
| `ICE_Main_Journal_Dia` | `45.0` | `mm` | `00, 01A, 01B` — Flat-plane crankshaft main journals & crankcase saddle bores |
| `ICE_Crank_Pin_Dia` | `38.0` | `mm` | `01A` — Shared crankpin diameter (`+15.0 mm` radial overlap) |
| `ICE_Bank_Offset` | `20.0` | `mm` | `00..05` — Longitudinal stagger of RH (`-Y`) bank rearward of LH (`+Y`) bank |
| `Crank_Z` | `90.0` | `mm` | `00..06` — Crankshaft centerline elevation above FIA Reference Plane (`Z = 0`) |
| `X_Cyl1_LH` | `115.0` | `mm` | `00..05` — Longitudinal datum of Cylinder 1 (`LH` front bore) behind `X = 0` bulkhead |
| `Block_Length` | `540.0` | `mm` | `00, 01B, 04, 06` — Monocoque bulkhead (`X = 0`) to rear gearbox bellhousing face (`X = 540`) |
| `Turbo_Y_Offset` | `72.0` | `mm` | `00, 02, 03` — Lateral offset (`±Y`) of twin micro-turbochargers inside the 90° Hot-V |
| `Turbo_Z` | `368.0` | `mm` | `02, 03` — Vertical axis of twin Hot-V turbocharger rotor shafts |
| `MGUK_X / Y / Z` | `455 / 275 / 145` | `mm` | `00, 01B, 02, 04` — 200 kW axial-flux MGU-K center & crankcase cradle bore coordinates |
| `MGUK_Dia / Len` | `180.0 / 102.0` | `mm` | `00, 01B, 04` — Stator housing envelope (`Z_min = 55.0 mm > 50.0 mm` FIA Step Plane) |

---

## 3. Local V-Bank Coordinate Transformation Basis

To place inclined features (cylinder bores, closed-deck head bolts, reverse-flow intake/exhaust ports, TJI towers, cam covers, dog-bone header flanges, and curved intake runners) without manual datum-plane sketches, each bank (`s = +1.0` for `LH`, `s = -1.0` for `RH`) defines an exact orthonormal 2D basis $(\mathbf{u}, \mathbf{t})$ in the transverse $(Y, Z)$ plane relative to the crankshaft center $(0, Z_{\text{crank}})$:

$$\mathbf{u}_s = \begin{bmatrix} 0 \\ s \cdot \sin(45^\circ) \\ \cos(45^\circ) \end{bmatrix}, \qquad \mathbf{t}_s = \begin{bmatrix} 0 \\ s \cdot \cos(45^\circ) \\ -\sin(45^\circ) \end{bmatrix}$$

- **$\mathbf{u}_s$ (Radial Bank Axis):** Points outward from the crankshaft center along the cylinder bore axis toward the deck plane ($u = 168.0\text{ mm}$) and cam covers.
- **$\mathbf{t}_s$ (Transverse Cross-Bank Axis):** Points **outboard** away from the 90° V-valley ($t > 0$ = cool outer intake flank; $t < 0$ = hot inner 90° V exhaust valley).

Any local point $(x, u, t)$ maps to FIA Car-Line $(X, Y, Z)$ coordinates via:

$$\mathbf{P}(x, u, t) = \begin{bmatrix} x \\ u \cdot u_{s,y} + t \cdot t_{s,y} \\ Z_{\text{crank}} + u \cdot u_{s,z} + t \cdot t_{s,z} \end{bmatrix}$$

This guarantees **exact mathematical symmetry** across both banks and rock-solid alignment across separate NX part files (`01B` ↔ `01C` ↔ `02` ↔ `03`).

---

## 4. Analytical 3D G1-Tangent Pipe Routing Engine

Multi-bend 3D aerospace piping (the 8 equal-concept Inconel 4-in-1 exhaust primaries, 2 turbo-to-intercooler boost ducts, overhead Y-snorkel branches, 2 shielded 800V HV busbars, and 2 AN-16 dry-sump oil lines) frequently causes Parasolid sweep failures if corners are un-filleted or if bend radii overlap on short segments.

Every tubular conduit in this repository uses a custom analytical **3D G1-Tangent Pipe Router (`compute_g1_pipe_segments`)**:

1. Given an ordered 3D waypoint polyline $[\mathbf{W}_0, \mathbf{W}_1, \dots, \mathbf{W}_{m-1}]$ and a nominal bend radius $R_b$:
2. At each interior vertex $\mathbf{W}_k$, incoming and outgoing unit tangent vectors $\hat{\mathbf{d}}_1, \hat{\mathbf{d}}_2$ define the deflection angle $\phi = \arccos(\hat{\mathbf{d}}_1 \cdot \hat{\mathbf{d}}_2)$.
3. The tangent trim setback distance $d_t = R_b \tan(\phi / 2)$ is automatically clamped to $d_{t,\max} = 0.42 \cdot \min(L_1, L_2)$ so adjacent bends can **never overlap or invert**, dynamically scaling $R_{\text{use}} = d_t / \tan(\phi / 2)$ when tight packaging requires it.
4. Exact G1-continuous tangent entry point $\mathbf{T}_1$, circular arc midpoint $\mathbf{M}$, and tangent exit point $\mathbf{T}_2$ are computed in closed form:
   $$\mathbf{T}_1 = \mathbf{W}_k - d_t \hat{\mathbf{d}}_1, \qquad \mathbf{T}_2 = \mathbf{W}_k + d_t \hat{\mathbf{d}}_2, \qquad \mathbf{M} = \mathbf{W}_k + R_{\text{use}}\left(\sec\frac{\phi}{2} - 1\right)\frac{\hat{\mathbf{d}}_2 - \hat{\mathbf{d}}_1}{\|\hat{\mathbf{d}}_2 - \hat{\mathbf{d}}_1\|}$$
5. Each segment is instantiated natively (`work_part.Curves.CreateLine` and `work_part.Curves.CreateArc`), added rule-by-rule into `TubeBuilder.PathSection` (`DistanceTolerance = 0.01 mm`, `ChainingTolerance = 0.0095 mm`, `OutputOption = MultipleSegments`), swept into solid/hollow bodies (`OuterDiameter` & `InnerDiameter`), united via `BooleanBuilderUsingCollector`, and construction curves are blanked cleanly (`DisplayManager.BlankObjects`).

---

## 5. Deterministic Parasolid Solid Modeling & Anti-Tangency Patterns

During development and live verification in **Siemens NX 2412**, several critical `NXOpen` / Parasolid behaviors were engineered into reusable patterns across the codebase:

| NX 2412 / Parasolid Pitfall | Root Cause | Engineered Solution in Codebase |
| :--- | :--- | :--- |
| **`ExtrudeBuilder` direction inversion across mirrored LH/RH polygons** | Planar closed-loop curve winding flips sign when mirroring $Y \to -Y$, causing NX to align symmetric/positive limits against the curve normal rather than `Direction`. | Prefer deterministic analytical builders (`CylinderBuilder`, `ConeBuilder(NXOpen.Features.Cone.Null)`, `SphereBuilder` with `Types.CenterPointAndDiameter`, `BlockFeatureBuilder`) whose origin and vector direction are 100% invariant to curve winding. |
| **`CreateArc` / `AddComponent` tuple return signatures in Python `NXOpen`** | Certain NX 2412 Python bindings return `(NXObject, bool/status)` 2-tuples rather than bare objects, breaking `ScRuleFactory.CreateRuleCurveDumb`. | Always unwrap `res[0] if isinstance(res, tuple) else res` and build one `SelectionIntentRule` per individual curve segment. |
| **Zero-thickness non-manifold edges (`Boolean Unite / Subtract`)** | Coincident tangent cylinder walls ($R_1 + R_2$ or flush end-caps grazing curved skins) create non-manifold knife edges rejected by Parasolid. | Every boolean union embeds at least **`2.0 – 8.0 mm`** inside the parent solid body, and every boolean subtraction extends past open faces or stays strictly inset (`≥ 3.0 mm`) from tapered nose/tail cones. |
| **Disjoint target body error (`BooleanType.Unite`)** | Attempting `BooleanType.Unite` before an intermediate bridging feature exists creates a multi-lump disjoint target exception. | Strictly order sequential booleans front-to-back with guaranteed volumetric intersection at every step. |
| **`BodyFeature.GetEntities()` returning empty arrays for display styling** | On solid `BodyFeature` instances in NX 2412, `feat.GetEntities()` returns wireframe/helper entities rather than the solid B-Rep. | Always apply `session.DisplayManager.NewDisplayModification()` directly onto **`list(feat.GetBodies())`**. |

---

## 6. Layer & NX 2412 CDF Color Standard

All scripts enforce a consistent **Color Definition File (CDF)** visual material standard and Layer assignment:

| NX CDF Color ID | Visual Finish in NX 2412 | Represented Motorsport Material / System |
| :---: | :--- | :--- |
| **`49`** | Bright CNC Machined Silver | Billet / Cast / DMLS Aluminum (`Heads, W2A Cores, Compressor Housings, Spur Gears, Pumps, De-Aerator`) |
| **`201`** | Deep Anthracite / Carbon Charcoal | Autoclave Prepreg CFRP & Stator Housings (`Cam Covers, Plenums, Y-Snorkel, MGU-K Stator, ES Tub, Oil Tank`) |
| **`198` / `186`** | Anodized Crimson / High-Voltage Racing Red | Stressed Upper Block X-Truss (`198`) & 800V Shielded High-Voltage Busbars (`186`) |
| **`203`** | Heat-Tinted Violet / Titanium-Bronze | Dry-Sump Bedplate, Acoustic 2-in-1 Conical Megaphone, Screamer Pipes & Braided AN-16 Lines |
| **`211`** | Anodized Motorsport Blue | Wiggins Quick-Disconnect Clamps, $N_2$ Pneumatic Regulators, 500-bar TJI Rails, AN-16 & Deutsch HV Fittings |
| **`36`** | Metallic Alloy Accent | 3D-Printed LPBF Inconel 718 4-in-1 Headers & Ti-6Al-4V FIA Structural Studs *(customizable anytime via `Ctrl + J`)* |
