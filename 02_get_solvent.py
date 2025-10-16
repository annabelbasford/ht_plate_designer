#!/usr/bin/env python3
"""
add_solvent.py

Second step: generate solvent-only move commands from a samples JSON.

It expects each sample to contain:
  - "solvent": str
  - "plate_location": str (e.g., "B6")
And for solvent volume:
  - Prefer "reaction_solvent_ul" if present
  - Otherwise compute as (total_ul - sum(reaction_vol)) where reaction_vol
    is assumed to contain *reagent-only* volumes.

Usage:
    python add_solvent.py --in plate_01_conditions.json
    # optional flags:
    # --out out.json --total-ul 1000 --plate 4
"""

from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any, Dict, List


def load_json(path: Path) -> Any:
    with path.open("r") as f:
        return json.load(f)


def save_json(obj: Any, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        json.dump(obj, f, indent=4)


def infer_solvent_ul(sample: Dict[str, Any], total_ul: int) -> int:
    """
    Determine solvent volume for a sample:
      1) If 'reaction_solvent_ul' exists, use it.
      2) Else, if 'reaction_vol' exists (assumed reagent-only), compute total_ul - sum(reaction_vol).
      3) Fallback to total_ul (not recommended, but keeps script robust).
    """
    if "reaction_solvent_ul" in sample:
        amt = int(round(float(sample["reaction_solvent_ul"])))
        return max(0, amt)

    if "reaction_vol" in sample and isinstance(sample["reaction_vol"], list):
        try:
            reag_ul = sum(int(round(float(v))) for v in sample["reaction_vol"])
            return max(0, total_ul - reag_ul)
        except Exception:
            # If something is off, fall back below
            pass

    # Fallback if no info—give full total_ul as solvent (conservative default)
    return total_ul


def build_solvent_commands(
    samples: List[Dict[str, Any]],
    *,
    total_ul: int,
    plate: int,
) -> List[Dict[str, Any]]:
    cmds: List[Dict[str, Any]] = []

    for s in samples:
        solvent = s.get("solvent")
        loc = s.get("plate_location")

        if solvent is None or loc is None:
            # Skip malformed entries silently; you can also raise if you prefer
            # raise ValueError(f"Sample missing solvent/plate_location: {s}")
            continue

        amt_ul = infer_solvent_ul(s, total_ul)

        if amt_ul <= 0:
            # Skip zero/negative solvent additions
            continue

        cmds.append(
            {
                "substance": solvent,
                "amount": amt_ul,
                "plate": plate,
                "location": [loc],
            }
        )

    # Sort commands by substance name, then location for tidy ordering
    cmds.sort(key=lambda x: (x["substance"], x["location"][0]))
    return cmds


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate solvent-only move commands from a samples JSON.")
    ap.add_argument("--in", dest="infile", required=True, type=Path, help="Input samples JSON")
    ap.add_argument("--out", dest="outfile", type=Path, default=None, help="Output solvent commands JSON")
    ap.add_argument("--total-ul", type=int, default=1000, help="Target total volume per well (default: 1000 µL)")
    ap.add_argument("--plate", type=int, default=4, help="Source plate index for solvent (default: 4)")
    args = ap.parse_args()

    samples = load_json(args.infile)
    if not isinstance(samples, list):
        raise ValueError("Input JSON must be a list of sample dicts.")

    commands = build_solvent_commands(samples, total_ul=args.total_ul, plate=args.plate)

    outpath = args.outfile or args.infile.with_name(args.infile.stem + "_solvent_commands.json")
    save_json(commands, outpath)
    print(f"Wrote {len(commands)} solvent commands → {outpath}")


if __name__ == "__main__":
    main()
