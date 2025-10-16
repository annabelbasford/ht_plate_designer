# High-Throughput Cage Plate Planner

Generate plate setup and liquid-handling **move commands** for high-throughput cage reactions from simple JSON inputs.

- Reads **precursor SMILES** and **sample templates**  
- Annotates samples with **experiment/plate/locations/conditions**  
- Computes **equivalents, mmol (4 d.p.)**, and **dispense volumes (µL)**  
- Emits reagent **conditions** and **move commands** (step 1)  
- Computes **solvent-only** move commands to reach a target total volume (step 2)  
- Combines all commands and stock info into an **Opentrons-ready protocol script** (step 3)

```
[precursors.json] + [samples_*.json]
          │
          ▼
01_generate_ht_plates.py     → plate_XX.json, plate_XX_conditions.json, plate_XX_commands.json
          │
          ▼
02_get_solvent.py            → plate_XX_conditions_solvent_commands.json
          │
          ▼
03_make_opentrons_script.py  → opentrons_script.py
```

---

## Quick start

```bash
# 1) Environment
conda create -n cage-plates python=3.11 -y
conda activate cage-plates
conda install -c conda-forge rdkit -y

# 2) Step 1 — generate reagent conditions & commands
python 01_generate_ht_plates.py   --precursors examples/precursors.json   --samples    examples/samples_1.json   --experiment AB-05-001   --plate 1   --temperature 25   --solvent CHCl3   --outdir outputs

# 3) Step 2 — generate solvent-only commands to reach target total volume (default 1000 µL)
python 02_get_solvent.py   --in outputs/plate_01_conditions.json

# 4) Step 3 — combine all into an Opentrons script
python 03_make_opentrons_script.py   --experiment AB-05-001   --commands outputs/plate_01_commands.json outputs/plate_01_conditions_solvent_commands.json   --out outputs/opentrons_script.py
```

---

## Installation

- **Python**: 3.9–3.12 (tested with 3.11)
- **Dependency**: `rdkit` (conda-forge)

```bash
conda create -n cage-plates python=3.11 -y
conda activate cage-plates
conda install -c conda-forge rdkit -y
```

---

## 01_generate_ht_plates.py

Generate plate setup + **reagent** move commands.

### Inputs

**`precursors.json`** — mapping **name → SMILES**

**`samples_*.json`** — list of sample dicts with `reaction_type` as one of:
- `"two_component_tridi"` — Tri + Di (default **4:8**, total **0.0092 mmol**)  
- `"three_component_OCP"` — Tri + Di + Tri2 perturbant (**3:3** + **1**, total **0.0092 mmol**)  
- `"two_component_tritri"` — Tri + Tri2 (**4:4**, total **0.0092 mmol**)

### Outputs

- `plate_XX.json` — annotated samples  
- `plate_XX_conditions.json` — adds mmol and volumes  
- `plate_XX_commands.json` — reagent move commands

### Notes

- 48-well layout (`A1..F8`), auto-assigned locations
- Rounding: mmol to 4 d.p., volumes to nearest µL
- `"plate": 4` is the reagent source deck slot (change as needed)

---

## 02_get_solvent.py

Generate **solvent-only** move commands.

### What it does

Calculates solvent volumes per well to reach a total (default 1000 µL):
1. Use `reaction_solvent_ul` if provided  
2. Else use `total_ul - sum(reaction_vol)`  
3. Else default to total_ul

Skips wells with missing solvent or 0 µL volume.

### CLI

```bash
python 02_get_solvent.py --in plate_01_conditions.json [--out out.json] [--total-ul 1000] [--plate 4]
```

### Output

`plate_XX_conditions_solvent_commands.json` — list of solvent moves.

---

## 03_make_opentrons_script.py

Combines all command JSONs and generates a complete **Opentrons protocol**.

### Functionality

- Merges reagent + solvent command files  
- Sums total µL required per substance  
- Assigns non-solvent substances to a **stock plate** (deck 5, 24 wells)  
- Buffers (+1000 µL), rounds up (nearest 500 µL), and caps at 6000 µL  
- Excludes solvents (e.g., `CHCl3`) from stock placement  
- Embeds all into a standalone Opentrons `.py` script

### CLI

```bash
python 03_make_opentrons_script.py   --experiment AB-05-001   --commands outputs/plate_01_commands.json outputs/plate_01_conditions_solvent_commands.json   --out outputs/opentrons_script.py   --stock-plate-num 5   --stock-plate-type analyticalsales_24_wellplate_80000ul   --solvent-names CHCl3
```

### Notes

- Stock wells filled A1..D6 (24 total)  
- Exceeding 24 non-solvent substances raises an error  
- Default Opentrons deck mapping:  
  - Tipracks: slots 1 & 2  
  - Destination plate: slot 4 (`analyticalsales_48_wellplate_2000ul`)  
  - Stock plate: slot 5 (`analyticalsales_24_wellplate_80000ul`)  
- Uses `p300_single_gen2` pipette, chunked transfers (max 250 µL each)

---

## License

MIT License — see LICENSE file.
