#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path
from typing import Any, Dict, List
from collections import defaultdict

# ---------- helpers ----------
def load_json(path: Path) -> Any:
    with path.open("r") as f:
        return json.load(f)

def flatten_moves(move_lists: List[List[dict]]) -> List[dict]:
    out: List[dict] = []
    for lst in move_lists:
        if not isinstance(lst, list):
            raise ValueError("Each commands JSON must be a list of move dicts.")
        out.extend(lst)
    return out

def sum_amounts_by_substance(moves: List[dict]) -> Dict[str, int]:
    totals: Dict[str, int] = defaultdict(int)
    for m in moves:
        subs = m.get("substance")
        amt  = m.get("amount", 0)
        if subs is None:
            continue
        totals[subs] += int(round(float(amt)))
    return dict(totals)

def well_sequence(rows: str, cols: range) -> List[str]:
    return [f"{r}{c}" for r in rows for c in cols]

def ceil_to_multiple(x: int, mult: int) -> int:
    return ((x + mult - 1) // mult) * mult

def buffered_rounded_capped(total_ul: int) -> int:
    # +1000 µL buffer, round UP to nearest 500 µL, cap at 6000 µL
    return min(6000, ceil_to_multiple(total_ul + 1000, 500))

def build_substance_locations_single_plate(
    totals: Dict[str, int],
    *,
    plate_num: int = 5,
    plate_type: str = "analyticalsales_24_wellplate_80000ul",
) -> Dict[str, Dict[str, Any]]:
    """
    Put every (non-solvent) substance on deck 5, one well per substance, using:
      amount = min(6000, ceil_500(total + 1000))
    Wells assigned A1..D6 (24 wells).
    """
    wells = well_sequence("ABCD", range(1, 7))  # 24 wells
    if len(totals) > len(wells):
        raise RuntimeError("Not enough wells on stock plate to place all substances.")

    names = sorted(totals.keys())  # deterministic order

    stock_block: Dict[str, Any] = {"name": "Stock", "type": plate_type}
    for well, name in zip(wells, names):
        amt = buffered_rounded_capped(int(totals[name]))
        stock_block[well] = {"substance": name, "amount": int(amt)}

    return {str(plate_num): stock_block}

def dumps_pretty(obj: Any) -> str:
    return json.dumps(obj, indent=4, ensure_ascii=False)

# ---------- embedded opentrons script template ----------
SCRIPT_TEMPLATE = """\
from pprint import pprint
from opentrons import protocol_api
from collections import defaultdict
from opentrons.types import Point

# metadata
experiment = {experiment!r}
metadata = {{
    "protocolName": experiment,
    "author": "Annabel Basford <a.basford20@imperial.ac.uk>",
    "description": "ht-plate",
    "apiLevel": "2.9",
}}

# === AUTO-GENERATED: source stock locations with buffered/rounded/capped amounts ===
substance_locations = {substance_locations_json}

# === AUTO-GENERATED: move commands (copied from *_commands.json) ===
move_commands = {move_commands_json}

class Opentrons:
    def __init__(self, protocol: protocol_api.ProtocolContext, deck_info: dict):
        self.protocol = protocol
        self.protocol.max_speeds["X"] = 250
        self.protocol.max_speeds["Y"] = 250
        self.protocol.max_speeds["Z"] = 250

        self.tiprack20 = self.protocol.load_labware("opentrons_96_tiprack_20ul", 1)
        self.tiprack300 = self.protocol.load_labware("opentrons_96_tiprack_300ul", 2)
        self.plate = self.protocol.load_labware("analyticalsales_48_wellplate_2000ul", 4)

        self.labware = {{4: self.plate, 1: self.tiprack20, 2: self.tiprack300}}

        for deck_number in deck_info:
            self.labware[int(deck_number)] = self.protocol.load_labware(
                deck_info[deck_number]["type"], int(deck_number)
            )

        deck_info_clean = {{}}
        for deck_number, info in deck_info.items():
            wells_only = {{k: v for k, v in info.items() if k not in ("name", "type")}}
            deck_info_clean[deck_number] = wells_only

        self.left_pipette = protocol.load_instrument(
            "p300_single_gen2", "left", tip_racks=[self.tiprack300]
        )
        self.left_pipette.flow_rate.aspirate = 70
        self.left_pipette.flow_rate.dispense = 70
        self.left_pipette.swelled = False

        self.substances = defaultdict(list)
        for position in deck_info_clean:
            position_int = int(position)
            for well, substance in deck_info_clean[position].items():
                substance_position = self.labware[position_int][well]
                substance_name = substance["substance"]
                amount = int(substance["amount"])
                self.substances[substance_name].append({{
                    "position": substance_position,
                    "amount": amount,
                }})

    def swell_tip(self, pipette, position):
        for _ in range(1):
            pipette.aspirate(100, position)
            self.protocol.delay(10)
            pipette.move_to(position.top())
            pipette.dispense(100, location=position)
        pipette.swelled = True

    def move_without_drip(self, position_to, position_from, pipette, amount):
        pipette.aspirate(amount, position_from)
        pipette.air_gap(15)
        pipette.dispense(location=position_to.top(z=2))
        pipette.blow_out(location=position_to.top(z=2))

    def move_substance(self, amount, substance_name, position_to, pipette):
        try:
            substance_position = self.substances[substance_name][0]["position"]
        except Exception:
            pprint(self.substances)
            raise RuntimeError(f"Substance {{substance_name}} not found on deck.")

        if pipette.swelled != substance_name:
            self.swell_tip(pipette=pipette, position=substance_position)
            pipette.swelled = substance_name

        minimum_volume = 600
        if amount > (self.substances[substance_name][0]["amount"] - minimum_volume):
            self.substances[substance_name].pop(0)
            if len(self.substances[substance_name]) == 0:
                raise RuntimeError(f"No more {{substance_name}} left on the deck.")
            return self.move_substance(amount, substance_name, position_to, pipette)

        assert pipette.swelled == substance_name
        self.move_without_drip(
            pipette=pipette,
            position_to=position_to,
            position_from=substance_position,
            amount=amount,
        )
        self.substances[substance_name][0]["amount"] -= amount

def run(protocol: protocol_api.ProtocolContext):
    amount_added = defaultdict(lambda: 0)
    deck_info = substance_locations
    move_info = move_commands

    ot = Opentrons(protocol=protocol, deck_info=deck_info)

    moves = []
    for cmd in move_info:
        for loc in cmd["location"]:
            moves.append({{
                "substance": cmd["substance"],
                "location": loc,
                "amount": int(cmd["amount"]),
                "plate": int(cmd["plate"]),
            }})

    added_substances = []
    positions_added = defaultdict(str)
    pipette_max_volume = 250

    for move in moves:
        location = move["location"]
        amount = int(move["amount"])
        plate = int(move["plate"])
        substance = move["substance"]

        target_well = ot.labware[plate].wells(location)[0]

        num_moves = amount // pipette_max_volume
        added = 0

        if len(added_substances) == 0:
            ot.left_pipette.pick_up_tip()
            added_substances.append(substance)
        elif substance != added_substances[-1]:
            ot.left_pipette.drop_tip()
            ot.left_pipette.pick_up_tip()
            added_substances.append(substance)

        for i in range(num_moves + 1):
            amount_to_add = (amount - added) if i == num_moves else pipette_max_volume
            if amount_to_add <= 0:
                continue
            ot.move_substance(
                amount=amount_to_add,
                substance_name=substance,
                position_to=target_well,
                pipette=ot.left_pipette,
            )
            added += amount_to_add
            amount_added[location] += amount_to_add
        positions_added[location] += substance + " "

    for _ in protocol.commands():
        continue
    pprint(dict(amount_added))
    pprint(dict(positions_added))
"""

# ---------- main ----------
def main():
    ap = argparse.ArgumentParser(
        description="Generate a self-contained opentrons_script.py from *_commands.json (no solvents on stock plate)."
    )
    ap.add_argument("--experiment", required=True, help="Protocol name to embed in metadata")
    ap.add_argument("--commands", nargs="+", required=True, type=Path, help="One or more *_commands.json files")
    ap.add_argument("--out", type=Path, default=Path("opentrons_script.py"), help="Output script path")
    # Deck 5 only
    ap.add_argument("--stock-plate-num", type=int, default=5)
    ap.add_argument("--stock-plate-type", type=str, default="analyticalsales_24_wellplate_80000ul")
    # Names to treat as solvents and EXCLUDE from stock 5
    ap.add_argument("--solvent-names", nargs="*", default=["CHCl3"], help="Excludes these from stock placement")
    args = ap.parse_args()

    move_lists = [load_json(p) for p in args.commands]
    move_commands = flatten_moves(move_lists)
    totals_all = sum_amounts_by_substance(move_commands)

    # Remove solvents from stock 5
    totals = {k: v for k, v in totals_all.items() if k not in set(args.solvent_names)}

    substance_locations = build_substance_locations_single_plate(
        totals,
        plate_num=args.stock_plate_num,
        plate_type=args.stock_plate_type,
    )

    script_text = SCRIPT_TEMPLATE.format(
        experiment=args.experiment,
        substance_locations_json=dumps_pretty(substance_locations),
        move_commands_json=dumps_pretty(move_commands),
    )

    args.out.write_text(script_text, encoding="utf-8")
    print(
        f"Wrote {args.out} with {len(move_commands)} moves and {len(totals)} non-solvent substances "
        f"(buffer + round-up-to-500, cap 6000). Solvents excluded: {', '.join(args.solvent_names)}"
    )

if __name__ == "__main__":
    main()
