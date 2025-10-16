#!/usr/bin/env python3
"""
Generate plate setup + move commands for cage reactions.

- Reads precursor SMILES and sample templates.
- Annotates samples (experiment/plate/locations/conditions).
- Computes equivalents, mmol (rounded to 4 dp), and dispense volumes (µL).
- Emits `<plate>_conditions.json` and `<plate>_commands.json`.

Usage:
    python plan_reactions.py \
        --precursors precursors.json \
        --samples samples_1.json \
        --experiment AB-05-001 \
        --plate 1 \
        --temperature 25 \
        --solvent CHCl3
"""

from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

from rdkit import Chem
from rdkit.Chem import Descriptors


def load_json(path: Path) -> Any:
    with path.open("r") as f:
        return json.load(f)

def save_json(obj: Any, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        json.dump(obj, f, indent=4)

# --------------------------- Chemistry helpers ---------------------------

def exact_mw_from_smiles(smiles: str) -> float:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES: {smiles}")
    return Descriptors.ExactMolWt(mol)

def mg_per_ml_to_mmol_per_ml(conc_mg_ml: float, mw_g_per_mol: float) -> float:
    # (mg/mL) * (1 g / 1000 mg) / (g/mol) * 1000 mmol/mol = mmol/mL
    return (conc_mg_ml / 1000.0) / mw_g_per_mol * 1000.0

def round4(x: float) -> float:
    return round(x, 4)

def ul(x_ml: float) -> int:
    # round to nearest µL
    return int(round(x_ml * 1000.0))

# --------------------------- Plate labelling ---------------------------

def generate_plate_locations(rows: int = 6, cols: int = 8) -> List[str]:
    row_labels = [chr(ord("A") + r) for r in range(rows)]
    col_labels = [str(c) for c in range(1, cols + 1)]
    return [f"{r}{c}" for r in row_labels for c in col_labels]  # A1..F8

# --------------------------- Reaction recipes ---------------------------

def two_component_tridi(tri_smiles: str, di_smiles: str) -> Tuple[List[int], List[float], List[int]]:
    """4:8 Tri:Di, total 0.0092 mmol, both stocks 5 mg/mL."""
    tri_mw = exact_mw_from_smiles(tri_smiles)
    di_mw  = exact_mw_from_smiles(di_smiles)

    tri_conc = mg_per_ml_to_mmol_per_ml(5.0, tri_mw)  # mmol/mL
    di_conc  = mg_per_ml_to_mmol_per_ml(5.0, di_mw)

    tri_eq, di_eq = 4, 8 # change when required
    total_mmol = 0.0092 # change when required
    tri_mmol = (total_mmol / (tri_eq + di_eq)) * tri_eq
    di_mmol  = (total_mmol / (tri_eq + di_eq)) * di_eq

    tri_vol_ml = tri_mmol / tri_conc
    di_vol_ml  = di_mmol  / di_conc

    tri_vol_ul = ul(tri_vol_ml)
    di_vol_ul  = ul(di_vol_ml)

    reaction_equiv = [tri_eq, di_eq]
    reaction_mmol  = [round4(tri_mmol), round4(di_mmol)]
    reaction_vol   = [tri_vol_ul, di_vol_ul]
    return reaction_equiv, reaction_mmol, reaction_vol

def three_component_OCP(tri_smiles: str, di_smiles: str, tri2_smiles: str) -> Tuple[List[int], List[float], List[int]]:
    """
    3:3 Tri:Di with a Tri2 'perturbant' set to eq=1 (denominator intentionally tri+di).
    All stocks 5 mg/mL; total_mmol = 0.0092.
    """
    tri_mw  = exact_mw_from_smiles(tri_smiles)
    di_mw   = exact_mw_from_smiles(di_smiles)
    tri2_mw = exact_mw_from_smiles(tri2_smiles)

    tri_conc  = mg_per_ml_to_mmol_per_ml(5.0, tri_mw)
    di_conc   = mg_per_ml_to_mmol_per_ml(5.0, di_mw)
    tri2_conc = mg_per_ml_to_mmol_per_ml(5.0, tri2_mw)

    tri_eq, di_eq, tri2_eq = 3, 3, 1
    total_mmol = 0.0092
    # Note: denominator excludes tri2_eq by design (as in original script).
    tri_mmol  = (total_mmol / (tri_eq + di_eq)) * tri_eq
    di_mmol   = (total_mmol / (tri_eq + di_eq)) * di_eq
    tri2_mmol = (total_mmol / (tri_eq + di_eq)) * tri2_eq

    tri_vol_ml  = tri_mmol  / tri_conc
    di_vol_ml   = di_mmol   / di_conc
    tri2_vol_ml = tri2_mmol / tri2_conc

    tri_vol_ul  = ul(tri_vol_ml)
    di_vol_ul   = ul(di_vol_ml)
    tri2_vol_ul = ul(tri2_vol_ml)

    reaction_equiv = [tri_eq, di_eq, tri2_eq]
    reaction_mmol  = [round4(tri_mmol), round4(di_mmol), round4(tri2_mmol)]
    reaction_vol   = [tri_vol_ul, di_vol_ul, tri2_vol_ul]
    return reaction_equiv, reaction_mmol, reaction_vol

def two_component_tritri(tri_smiles: str, tri2_smiles: str) -> Tuple[List[int], List[float], List[int]]:
    """4:4 Tri:Tri2, total 0.0092 mmol, both stocks 5 mg/mL."""
    tri_mw  = exact_mw_from_smiles(tri_smiles)
    tri2_mw = exact_mw_from_smiles(tri2_smiles)

    tri_conc  = mg_per_ml_to_mmol_per_ml(5.0, tri_mw)
    tri2_conc = mg_per_ml_to_mmol_per_ml(5.0, tri2_mw)

    tri_eq, tri2_eq = 4, 4
    total_mmol = 0.0092
    tri_mmol  = (total_mmol / (tri_eq + tri2_eq)) * tri_eq
    tri2_mmol = (total_mmol / (tri_eq + tri2_eq)) * tri2_eq

    tri_vol_ml  = tri_mmol  / tri_conc
    tri2_vol_ml = tri2_mmol / tri2_conc

    tri_vol_ul  = ul(tri_vol_ml)
    tri2_vol_ul = ul(tri2_vol_ml)

    reaction_equiv = [tri_eq, tri2_eq]
    reaction_mmol  = [round4(tri_mmol), round4(tri2_mmol)]
    reaction_vol   = [tri_vol_ul, tri2_vol_ul]
    return reaction_equiv, reaction_mmol, reaction_vol

# --------------------------- Annotation + processing ---------------------------

def annotate_samples(
    samples: List[Dict[str, Any]],
    experiment: str,
    plate: int,
    temperature: float | int | None = None,
    solvent: str | None = None,
) -> List[Dict[str, Any]]:
    """Add experiment, plate, formulation number, and plate_location (A1..F8)."""
    plate_locations = generate_plate_locations(rows=6, cols=8)  # 48-well

    for i, s in enumerate(samples):
        s.setdefault("experiment", experiment)
        s["plate"] = plate
        s["formulation_number"] = f"{i+1:02d}"
        s["plate_location"] = plate_locations[i % len(plate_locations)]
        if temperature is not None and "temperature" not in s:
            s["temperature"] = temperature
        if solvent is not None and "solvent" not in s:
            s["solvent"] = solvent
    return samples

def add_reaction_conditions_to_samples(json_in: Path, json_out_conditions: Path, json_out_commands: Path) -> List[Dict[str, Any]]:
    samples: List[Dict[str, Any]] = load_json(json_in)

    move_commands: List[Dict[str, Any]] = []
    for s in samples:
        rtype = s.get("reaction_type")
        if rtype == "two_component_tridi":
            eqv, mmol, vols = two_component_tridi(s["tri_smiles"], s["di_smiles"])
            tri_vol, di_vol = vols
            tri_name, di_name = s["tri_name"], s["di_name"]

            s.update({"reaction_equiv": eqv, "reaction_mmol": mmol, "reaction_vol": vols})

            move_commands += [
                {"substance": tri_name, "amount": tri_vol, "plate": 4, "location": [s["plate_location"]]},
                {"substance": di_name,  "amount": di_vol,  "plate": 4, "location": [s["plate_location"]]}
            ]

        elif rtype == "three_component_OCP":
            eqv, mmol, vols = three_component_OCP(s["tri_smiles"], s["di_smiles"], s["tri2_smiles"])
            tri_vol, di_vol, tri2_vol = vols
            tri_name, di_name, tri2_namet = s["tri_name"], s["di_name"], s["tri2_name"]

            s.update({"reaction_equiv": eqv, "reaction_mmol": mmol, "reaction_vol": vols})

            move_commands += [
                {"substance": tri_name,  "amount": tri_vol,  "plate": 4, "location": [s["plate_location"]]},
                {"substance": di_name,   "amount": di_vol,   "plate": 4, "location": [s["plate_location"]]},
                {"substance": tri2_name, "amount": tri2_vol, "plate": 4, "location": [s["plate_location"]]}
            ]

        elif rtype == "two_component_tritri":
            eqv, mmol, vols = two_component_tritri(s["tri_smiles"], s["tri2_smiles"])
            tri_vol, tri2_vol = vols
            tri_name, tri2_name= s["tri_name"], s["tri2_name"]

            s.update({"reaction_equiv": eqv, "reaction_mmol": mmol, "reaction_vol": vols})

            move_commands += [
                {"substance": tri_name,  "amount": tri_vol,  "plate": 4, "location": [s["plate_location"]]},
                {"substance": tri2_name, "amount": tri2_vol, "plate": 4, "location": [s["plate_location"]]}
            ]

        else:
            raise ValueError(f"Unknown reaction_type: {rtype}")

    # tidy: remove zero-amount moves; sort by substance
    move_commands = [m for m in move_commands if m.get("amount", 0) != 0]
    move_commands.sort(key=lambda x: x["substance"])

    # write once
    save_json(samples, json_out_conditions)
    save_json(move_commands, json_out_commands)
    return move_commands

# --------------------------- CLI / main ---------------------------

def main() -> None:
    p = argparse.ArgumentParser(description="Plan cage reaction plates and move commands.")
    p.add_argument("--precursors", required=True, type=Path, help="JSON mapping {name: SMILES}")
    p.add_argument("--samples", required=True, type=Path, help="JSON list of sample dicts")
    p.add_argument("--experiment", required=True, help="Experiment code, e.g. AB-05-001")
    p.add_argument("--plate", required=True, type=int, help="Plate number")
    p.add_argument("--temperature", type=float, default=None, help="Temperature (°C) to set if missing")
    p.add_argument("--solvent", type=str, default=None, help="Solvent to set if missing")
    p.add_argument("--outdir", type=Path, default=Path("."), help="Output directory")
    args = p.parse_args()

    precursors: Dict[str, str] = load_json(args.precursors)
    samples: List[Dict[str, Any]] = load_json(args.samples)

    # attach SMILES from precursor names where needed
    for s in samples:
        if "tri_name" in s and "tri_smiles" not in s:
            s["tri_smiles"] = precursors[s["tri_name"]]
        if "di_name" in s and "di_smiles" not in s:
            s["di_smiles"] = precursors[s["di_name"]]
        if "tri2_name" in s and "tri2_smiles" not in s and s.get("tri2_name"):
            s["tri2_smiles"] = precursors[s["tri2_name"]]

    samples = annotate_samples(
        samples,
        experiment=args.experiment,
        plate=args.plate,
        temperature=args.temperature,
        solvent=args.solvent,
    )

    plate_tag = f"plate_{args.plate:02d}"
    plate_json = args.outdir / f"{plate_tag}.json"
    save_json(samples, plate_json)

    conditions_json = args.outdir / f"{plate_tag}_conditions.json"
    commands_json   = args.outdir / f"{plate_tag}_commands.json"
    add_reaction_conditions_to_samples(plate_json, conditions_json, commands_json)

if __name__ == "__main__":
    main()
