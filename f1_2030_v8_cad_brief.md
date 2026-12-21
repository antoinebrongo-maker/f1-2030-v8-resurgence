# Dossier Tecnico CAD: Power Unit Formula 1 V8 2030 (2.1L Turbo-Ibrida)

Questo documento raccoglie tutti i parametri normativi, le quote geometriche di riferimento, i vincoli di packaging e le soluzioni ingegneristiche futuristiche per impostare un progetto CAD completo (assieme + sottosistemi) della Power Unit V8 di Formula 1 prevista per il **2030**.

---

## 1. Contesto Normativo Reale (Framework FIA 2030)

FIA, FOM, team e motoristi hanno raggiunto un accordo unanime sul quadro tecnico della Power Unit 2030, concepito per superare la complessità e il peso elevato della generazione 2026–2029 (V6 50/50) puntando su **leggerezza, semplicità, riduzione dei costi, carburanti 100% sostenibili e ritorno del sound V8**:

* **Architettura ICE:** **V8 2.1 litri turbocompresso** (basato sulla continuità geometrica del cilindro singolo dell'era V6 per contenere i costi di R&S).
* **Carburante:** **100% Advanced Sustainable Fuel** (e-fuel / biocarburanti avanzati net-zero).
* **Ibridazione ridotta:** Eliminata definitivamente la MGU-H; **MGU-K ridimensionata** rispetto ai 350 kW del 2026 (target intorno a **200 kW**, con uso tattico/overtake anziché gestione energetica estrema).
* **Target di peso Power Unit:** **~150 kg** a secco (circa 30–35 kg in meno rispetto ai ~185 kg della PU 2026).
* **Target di peso vettura:** **< 700 kg** complessivi, con telaio più compatto e agile.
* **Timeline regolamentare:** Congelamento V6 a metà 2028 (13ª gara); test al banco monocilindro V8 dal 1° ottobre 2027; banco completo V8 dal 1° luglio 2028; debutto in pista nel **2030**.

> [!NOTE]
> Il testo regolamentare definitivo è soggetto a ratifica finale del Consiglio Mondiale FIA (WMSC). Le quote al millimetro riportate di seguito combinano i parametri del framework 2030 con i vincoli geometrici ufficiali FIA del monocilindro 2026 che vengono ereditati direttamente.

---

## 2. Geometria Fondamentale e Quote CAD (ICE 2.1L V8)

La logica progettuale del 2.1L V8 è l'approccio **"Add-Two-Cylinders"**: mantenere il volume unitario del cilindro del V6 1.6L ($1600\text{ cc} / 6 \approx 266{,}4\text{ cc}$) e portarlo a 8 cilindri ($266{,}4\text{ cc} \times 8 \approx 2131\text{ cc} \rightarrow \mathbf{2{,}1\text{ L}}$).

| Parametro | Valore di Riferimento CAD | Note Tecniche / Origine |
| :--- | :--- | :--- |
| **Architettura** | V8 a **90°** (45° per bancata) | Bilanciamento primario/secondario ottimale, baricentro basso |
| **Cilindrata totale** | **2.131 cc** (nominale 2.1 L) | 8 cilindri × 266,41 cc |
| **Alesaggio (Bore)** | **80,0 mm** (±0,1 mm) | Ereditato dal regolamento FIA V6 |
| **Corsa (Stroke)** | **53,0 mm** | Rapporto superquadro ($B/S = 1{,}51$) |
| **Interasse cilindri (Pitch)** | **101,0 mm** (±2,0 mm) | Vincolo FIA per compatibilità basamento/teste |
| **Altezza Deck (Deck Height)** | **≥ 168,0 mm** | Distanza asse albero motore – piano testa per bancata |
| **Lunghezza Biella** | **119,5 – 120,5 mm** | Valore regolamentare FIA di riferimento |
| **Diametro perni di banco** | **≥ 44,95 mm** | Albero motore flat-plane (180°) per sound e reattività |
| **Altezza asse albero motore** | **$Y = 0$, $Z = 90,0 \pm 0{,}5\text{ mm}$** | Riferito al piano di riferimento vettura (Reference Plane) |
| **Rapporto di compressione** | **15,0:1 – 16,0:1** | 16,0:1 è il limite massimo FIA 2026 con TJI |
| **Regime massimo (Concept)** | **15.000 – 16.500 RPM** | Più elevato rispetto all'uso pratico del V6 turbo per enfasi acustica |
| **Ingombro stimato blocco (L × W × H)** | **~540 × 520 × 440 mm** | Circa +101 mm in lunghezza rispetto al V6 1.6L (~440 mm) |

> [!TIP]
> **Riferimento storico utile:** Per le proporzioni di un V8 aspirato F1 (era 2006–2013, 2.4L), l'alesaggio era 98 mm e la corsa ~39,8 mm con peso minimo 95 kg. Il **2.1L V8 2030** è quindi **più stretto** trasversalmente (alesaggio 80 mm vs 98 mm) e più compatto in larghezza bancate, ma integra sovralimentazione, intercooler e sistema ibrido.

---

## 3. Architettura di Packaging e Sottosistemi

```mermaid
flowchart LR
    subgraph SurvivalCell["Cellula di Sopravvivenza (Monoscocca)"]
        ES["Energy Store (Batteria)\n~18-24 kg | Bassa sotto/dietro pilota"]
        CE["Control Electronics (CE)\nInverter SiC compatto"]
    end

    subgraph EngineBay["Vano Motore (Strutturale / Stressed Member)"]
        ICE["ICE V8 90° 2.1L\n80x53 mm | Blocco + Teste TJI"]
        TURBO["Gruppo Turbo Compatto\nLow-Inertia (Mono o Hot-V)"]
        MGUK["MGU-K ~200 kW\nAsse parallelo all'albero motore\n~10-12 kg (Flusso Assiale)"]
        PLENUM["Airbox & Plenum Carbonio\nIntercooler integrato Aria-Acqua"]
    end

    subgraph Rear["Retrotreno"]
        GBX["Cambio 8 marce\nCassa strutturale in carbonio"]
        EXH["Scarico Inconel/Titanio\n4-in-1 Equal-Length + Terminale"]
    end

    ES <--> CE
    CE <--> MGUK
    MGUK <--> ICE
    PLENUM --> ICE
    ICE --> TURBO
    TURBO --> EXH
    ICE === GBX
```

### 3.1 Sovralimentazione (Turbocharger)
Il turbo viene mantenuto sia per efficienza termodinamica sia per rispettare i limiti acustici nei circuiti cittadini (Melbourne, Miami, Singapore, Baku, Las Vegas), ma **ridimensionato** per azzerare il turbo-lag e non soffocare la timbrica del V8.
Per la tua **visione CAD futuristica**, puoi scegliere tra due configurazioni:
1. **Mono-Turbo Centrale Compatto (aderente al regolamento FIA):** Posizionato sull'asse longitudinale ($Y \le 25\text{ mm}$ di offset), orizzontale (entro 1°), non "split" (turbina e compressore ravvicinati), girante compressore Ø **95–105 mm**, peso **~10–12 kg**, posizionato dietro o parzialmente incassato nella parte posteriore della V.
2. **Twin-Turbo "Hot-V" Ultra-Compatto (visione concept/futuristica):** Due micro-turbocompressori a bassissima inerzia (uno per bancata) alloggiati *all'interno* della V a 90°, con collettori di scarico cortissimi stampati in 3D in Inconel e aspirazione sui lati esterni. Visivamente di grande impatto per un render CAD 2030.

### 3.2 Sistema Ibrido Semplificato (MGU-K + ES + CE)
* **MGU-K (~200 kW):**
  * **Vincolo geometrico:** Asse di rotazione **parallelo all'albero motore**.
  * **Concept 2030:** Motore-generatore a **flusso assiale (axial-flux "pancake")** ad altissima densità di potenza (~15–20 kW/kg), peso **10–12 kg**, diametro ~180–210 mm, spessore ~70–90 mm, montato sul lato sinistro del basamento (o integrato nella zona volano/campana cambio) con **inverter al Carburo di Silicio (SiC)** integrato direttamente sul guscio per eliminare fasci di cavi ad alta tensione.
* **Energy Store (Batteria):**
  * Capacità utile ridotta rispetto al 2026 (da 4 MJ con 35 kg di enclosure a **~2,0–2,5 MJ** con massa totale enclosure **~18–24 kg**).
  * Packaging: Cella strutturale piatta alloggiata nel fondo della cellula di sopravvivenza (sotto/dietro il serbatoio carburante), con sensori DC doppi e IMD (Insulation Monitoring Device).

### 3.3 Interfacce Strutturali (Stressed Member)
La Power Unit è un elemento portante del telaio:
* **Interfaccia anteriore (Monoscocca):** 6 prigionieri strutturali (4 superiori/laterali sulle teste/blocco + 2 inferiori sul basamento) accoppiati alla paratia posteriore della cellula di sopravvivenza.
* **Interfaccia posteriore (Cambio):** Flangia posteriore del basamento con 6–8 punti di fissaggio ad alta rigidezza torsionale verso la scatola del cambio in composito di carbonio.

---

## 4. Elementi di Design "Futuristico 2030" per il CAD

Per rendere il modello CAD riconoscibile come una **visione del 2030** (e non un semplice V8 del 2008 o un V6 del 2026), integra questi dettagli costruttivi e formali:

1. **Additive Manufacturing & Ottimizzazione Topologica (DMLS/LPBF):**
   * Basamento in lega di alluminio-scalmaloy/AlSi10Mg con nervature organiche/bioniche esterne generate topologicamente (superfici fluide, alleggerimenti a traliccio interno nelle zone non pressurizzate).
   * Supporti ausiliari, staffe MGU-K e collettori di scarico stampati in 3D in **Inconel 718** o **Ti-6Al-4V** a parete ultrasottile (0,8–1,2 mm) con canali di raffreddamento conformali integrati.
2. **Packaging "Shrink-Wrapped" e Integrazione Termica:**
   * **Intercooler aria-acqua conformale** integrato direttamente alla base del plenum in fibra di carbonio, sagomato per seguire la linea del cofano motore rastremato (coke-bottle estremo).
   * Scudi termici in **composito ceramico (CMC)** o carbonio con finitura oro/titanio modellati a filo delle bancate.
3. **Teste Cilindri Ultra-Compatte con Pre-Camera (TJI):**
   * Distribuzione pneumatica compatta (senza molle meccaniche) per regimi elevati.
   * Iniettori ad alta pressione (350–500 bar) e candele a pre-camera centrale (**Turbulent Jet Ignition**) ottimizzate per la combustione magra di e-fuel 100% sostenibili.
4. **Scarichi Accordati Acusticamente:**
   * Collettori **4-in-1 a lunghezza uguale (equal-length)** per ciascuna bancata, con geometria sinuosa "a nido di serpente" che confluisce nella chiocciola turbina, progettati visivamente e fluidodinamicamente per esaltare le armoniche alte del V8 flat-plane.
5. **Micro-Architettura Elettrica Pulita:**
   * Busbar rigide in alluminio/rame schermate e sagomate lungo il basamento al posto di cavi flessibili voluminosi, con connettori rapidi motorsport (tipo Deutsch/Souriaud HV) anodizzati arancio/nero.

---

## 5. Struttura Consigliata dell'Assieme CAD (Albero Modello)

Per gestire il progetto in modo ordinato (SolidWorks, Fusion 360, CATIA, NX, Creo o Blender/Alias per concept), organizza l'albero in **7 sotto-assiemi principali** usando uno **scheletro parametrico (Master Sketch)** centrato su $X=0$ (piano paratia monoscocca), $Y=0$ (piano mediano), $Z=90\text{ mm}$ (asse albero motore):

```text
F1_2030_V8_PU_ASM
├── 00_MASTER_SKELETON (Assi cilindri 90°, interasse 101 mm, piani deck 168 mm, ingombri telaio)
├── 01_ICE_CORE_ASM
│   ├── Crankcase_Block_TopOpt (Basamento superiore + inferiore/bedplate)
│   ├── Rotating_Assembly (Albero motore flat-plane, bielle 120 mm, pistoni Ø80 mm)
│   ├── Cylinder_Heads_LH_RH (Teste DOHC, valvole pneumatiche, iniettori TJI)
│   └── Cam_Covers_Carbon (Coperchi punterie strutturali)
├── 02_INTAKE_PLENUM_ASM
│   ├── Carbon_Airbox_Plenum (Plenum aerodinamico + trombette a geometria compatta)
│   └── Integrated_Charge_Cooler (Scambiatore aria-acqua + condotti)
├── 03_TURBO_EXHAUST_ASM
│   ├── Exhaust_Headers_4in1_LH_RH (Collettori equal-length 3D-printed)
│   ├── Turbocharger_Unit (Turbina + compressore + wastegate elettrica)
│   └── Tailpipe_Acoustic_Nozzle (Terminale di scarico)
├── 04_HYBRID_ERS_ASM
│   ├── MGUK_AxialFlux_200kW (Motore + ingranaggi di accoppiamento + inverter SiC)
│   ├── Energy_Store_Pack (Pacco batteria compatto ~20 kg in cellula)
│   └── HV_Busbars_Harness (Connessioni alta tensione schermate)
├── 05_ANCILLARIES_COOLING_ASM
│   ├── Oil_Water_Pumps (Pompe olio scavenge/pressione + pompa acqua compatte)
│   └── Dry_Sump_Oil_Tank (Serbatoio olio anteriore integrato tra blocco e monoscocca)
└── 06_STRUCTURAL_INTERFACES
    ├── Front_Monocoque_Studs (6 attacchi telaio)
    └── Rear_Gearbox_Flange (Interfaccia campana cambio)
```

---

## 6. Budget Pesi Target per Verifica CAD (Mass Properties)

Se assegni i materiali reali nel CAD (AlSi10Mg/Alluminio 2,7 g/cm³, Titanio 4,43 g/cm³, Inconel 8,19 g/cm³, Carbonio 1,55 g/cm³, Acciaio albero 7,85 g/cm³), puoi verificare il bilanciamento rispetto al target FIA di **~150 kg**:

| Sottosistema | Massa Target (kg) | Materiali Principali |
| :--- | :---: | :--- |
| **ICE (Blocco, teste, manovellismo, distribuzione)** | 82 – 88 kg | Lega Al/Al-Li, Ti-6Al-4V, Acciaio maraging |
| **Gruppo Turbo + Scarichi 4-in-1** | 16 – 19 kg | Inconel 718, Titanio, lega Ni |
| **Aspirazione + Plenum + Intercooler** | 8 – 10 kg | CFRP (fibra di carbonio), Alluminio brasato |
| **MGU-K (Flusso assiale) + Inverter SiC** | 12 – 15 kg | Carbonio, Rame/Alluminio, magneti NdFeB, SiC |
| **Energy Store (Batteria + Enclosure)** | 18 – 22 kg | Celle Li-ion alta densità, scocca CFRP |
| **Ausiliari, pompe, cablaggi, sensori** | 8 – 10 kg | Alluminio, Titanio, PEEK |
| **TOTALE POWER UNIT** | **~148 – 155 kg** | **Target FIA 2030: ~150 kg** |

---

## 7. Risorse Utili di Riferimento per Modellazione CAD

* **Modelli di riferimento open-source (GrabCAD):** Cerca progetti comunitari come *F8V91* (V8 F1 2.4L) o *F1 V6 Turbo Hybrid PU* per studiare i dettagli di fissaggio, pompe a secco e ingombri reali dei coperchi punterie e della campana cambio.
* **Regolamenti Tecnici FIA (Sezione Power Unit):** I documenti pubblici FIA (2026 Technical Regulations – Power Unit) contengono le tavole ufficiali dei sistemi di coordinate $(X, Y, Z)$, i box di ingombro consentiti e i disegni quotati delle flange di interfaccia tra motore, cellula di sopravvivenza e cambio.
