from pprint import pprint
from opentrons import protocol_api
from collections import defaultdict
from opentrons.types import Point

# metadata
experiment = 'AB-05-001'
metadata = {
    "protocolName": experiment,
    "author": "Annabel Basford <a.basford20@imperial.ac.uk>",
    "description": "ht-plate",
    "apiLevel": "2.9",
}

# === AUTO-GENERATED: source stock locations with buffered/rounded/capped amounts ===
substance_locations = {
    "5": {
        "name": "Stock",
        "type": "analyticalsales_24_wellplate_80000ul",
        "A1": {
            "substance": "Di1",
            "amount": 1500
        },
        "A2": {
            "substance": "Di10",
            "amount": 1500
        },
        "A3": {
            "substance": "Di11",
            "amount": 2000
        },
        "A4": {
            "substance": "Di12",
            "amount": 2000
        },
        "A5": {
            "substance": "Di13",
            "amount": 2500
        },
        "A6": {
            "substance": "Di14",
            "amount": 2000
        },
        "B1": {
            "substance": "Di15",
            "amount": 2500
        },
        "B2": {
            "substance": "Di16",
            "amount": 2500
        },
        "B3": {
            "substance": "Di2",
            "amount": 2000
        },
        "B4": {
            "substance": "Di3",
            "amount": 2000
        },
        "B5": {
            "substance": "Di4",
            "amount": 1500
        },
        "B6": {
            "substance": "Di5",
            "amount": 2000
        },
        "C1": {
            "substance": "Di6",
            "amount": 2000
        },
        "C2": {
            "substance": "Di7",
            "amount": 2000
        },
        "C3": {
            "substance": "Di8",
            "amount": 2000
        },
        "C4": {
            "substance": "Di9",
            "amount": 2000
        },
        "C5": {
            "substance": "TriC",
            "amount": 2500
        },
        "C6": {
            "substance": "TriV",
            "amount": 3000
        },
        "D1": {
            "substance": "TriW",
            "amount": 4000
        }
    }
}

# === AUTO-GENERATED: move commands (copied from *_commands.json) ===
move_commands = [
    {
        "substance": "Di1",
        "amount": 164,
        "plate": 4,
        "location": [
            "A1"
        ]
    },
    {
        "substance": "Di1",
        "amount": 164,
        "plate": 4,
        "location": [
            "C1"
        ]
    },
    {
        "substance": "Di1",
        "amount": 164,
        "plate": 4,
        "location": [
            "E1"
        ]
    },
    {
        "substance": "Di10",
        "amount": 164,
        "plate": 4,
        "location": [
            "B2"
        ]
    },
    {
        "substance": "Di10",
        "amount": 164,
        "plate": 4,
        "location": [
            "D2"
        ]
    },
    {
        "substance": "Di10",
        "amount": 164,
        "plate": 4,
        "location": [
            "F2"
        ]
    },
    {
        "substance": "Di11",
        "amount": 263,
        "plate": 4,
        "location": [
            "B3"
        ]
    },
    {
        "substance": "Di11",
        "amount": 263,
        "plate": 4,
        "location": [
            "D3"
        ]
    },
    {
        "substance": "Di11",
        "amount": 263,
        "plate": 4,
        "location": [
            "F3"
        ]
    },
    {
        "substance": "Di12",
        "amount": 263,
        "plate": 4,
        "location": [
            "B4"
        ]
    },
    {
        "substance": "Di12",
        "amount": 263,
        "plate": 4,
        "location": [
            "D4"
        ]
    },
    {
        "substance": "Di12",
        "amount": 263,
        "plate": 4,
        "location": [
            "F4"
        ]
    },
    {
        "substance": "Di13",
        "amount": 405,
        "plate": 4,
        "location": [
            "B5"
        ]
    },
    {
        "substance": "Di13",
        "amount": 405,
        "plate": 4,
        "location": [
            "D5"
        ]
    },
    {
        "substance": "Di13",
        "amount": 405,
        "plate": 4,
        "location": [
            "F5"
        ]
    },
    {
        "substance": "Di14",
        "amount": 231,
        "plate": 4,
        "location": [
            "B6"
        ]
    },
    {
        "substance": "Di14",
        "amount": 231,
        "plate": 4,
        "location": [
            "D6"
        ]
    },
    {
        "substance": "Di14",
        "amount": 231,
        "plate": 4,
        "location": [
            "F6"
        ]
    },
    {
        "substance": "Di15",
        "amount": 349,
        "plate": 4,
        "location": [
            "B7"
        ]
    },
    {
        "substance": "Di15",
        "amount": 349,
        "plate": 4,
        "location": [
            "D7"
        ]
    },
    {
        "substance": "Di15",
        "amount": 349,
        "plate": 4,
        "location": [
            "F7"
        ]
    },
    {
        "substance": "Di16",
        "amount": 358,
        "plate": 4,
        "location": [
            "B8"
        ]
    },
    {
        "substance": "Di16",
        "amount": 358,
        "plate": 4,
        "location": [
            "D8"
        ]
    },
    {
        "substance": "Di16",
        "amount": 358,
        "plate": 4,
        "location": [
            "F8"
        ]
    },
    {
        "substance": "Di2",
        "amount": 253,
        "plate": 4,
        "location": [
            "A2"
        ]
    },
    {
        "substance": "Di2",
        "amount": 253,
        "plate": 4,
        "location": [
            "C2"
        ]
    },
    {
        "substance": "Di2",
        "amount": 253,
        "plate": 4,
        "location": [
            "E2"
        ]
    },
    {
        "substance": "Di3",
        "amount": 240,
        "plate": 4,
        "location": [
            "A3"
        ]
    },
    {
        "substance": "Di3",
        "amount": 240,
        "plate": 4,
        "location": [
            "C3"
        ]
    },
    {
        "substance": "Di3",
        "amount": 240,
        "plate": 4,
        "location": [
            "E3"
        ]
    },
    {
        "substance": "Di4",
        "amount": 164,
        "plate": 4,
        "location": [
            "A4"
        ]
    },
    {
        "substance": "Di4",
        "amount": 164,
        "plate": 4,
        "location": [
            "C4"
        ]
    },
    {
        "substance": "Di4",
        "amount": 164,
        "plate": 4,
        "location": [
            "E4"
        ]
    },
    {
        "substance": "Di5",
        "amount": 253,
        "plate": 4,
        "location": [
            "A5"
        ]
    },
    {
        "substance": "Di5",
        "amount": 253,
        "plate": 4,
        "location": [
            "C5"
        ]
    },
    {
        "substance": "Di5",
        "amount": 253,
        "plate": 4,
        "location": [
            "E5"
        ]
    },
    {
        "substance": "Di6",
        "amount": 258,
        "plate": 4,
        "location": [
            "A6"
        ]
    },
    {
        "substance": "Di6",
        "amount": 258,
        "plate": 4,
        "location": [
            "C6"
        ]
    },
    {
        "substance": "Di6",
        "amount": 258,
        "plate": 4,
        "location": [
            "E6"
        ]
    },
    {
        "substance": "Di7",
        "amount": 287,
        "plate": 4,
        "location": [
            "A7"
        ]
    },
    {
        "substance": "Di7",
        "amount": 287,
        "plate": 4,
        "location": [
            "C7"
        ]
    },
    {
        "substance": "Di7",
        "amount": 287,
        "plate": 4,
        "location": [
            "E7"
        ]
    },
    {
        "substance": "Di8",
        "amount": 290,
        "plate": 4,
        "location": [
            "A8"
        ]
    },
    {
        "substance": "Di8",
        "amount": 290,
        "plate": 4,
        "location": [
            "C8"
        ]
    },
    {
        "substance": "Di8",
        "amount": 290,
        "plate": 4,
        "location": [
            "E8"
        ]
    },
    {
        "substance": "Di9",
        "amount": 172,
        "plate": 4,
        "location": [
            "B1"
        ]
    },
    {
        "substance": "Di9",
        "amount": 172,
        "plate": 4,
        "location": [
            "D1"
        ]
    },
    {
        "substance": "Di9",
        "amount": 172,
        "plate": 4,
        "location": [
            "F1"
        ]
    },
    {
        "substance": "TriC",
        "amount": 90,
        "plate": 4,
        "location": [
            "A1"
        ]
    },
    {
        "substance": "TriC",
        "amount": 90,
        "plate": 4,
        "location": [
            "A2"
        ]
    },
    {
        "substance": "TriC",
        "amount": 90,
        "plate": 4,
        "location": [
            "A3"
        ]
    },
    {
        "substance": "TriC",
        "amount": 90,
        "plate": 4,
        "location": [
            "A4"
        ]
    },
    {
        "substance": "TriC",
        "amount": 90,
        "plate": 4,
        "location": [
            "A5"
        ]
    },
    {
        "substance": "TriC",
        "amount": 90,
        "plate": 4,
        "location": [
            "A6"
        ]
    },
    {
        "substance": "TriC",
        "amount": 90,
        "plate": 4,
        "location": [
            "A7"
        ]
    },
    {
        "substance": "TriC",
        "amount": 90,
        "plate": 4,
        "location": [
            "A8"
        ]
    },
    {
        "substance": "TriC",
        "amount": 90,
        "plate": 4,
        "location": [
            "B1"
        ]
    },
    {
        "substance": "TriC",
        "amount": 90,
        "plate": 4,
        "location": [
            "B2"
        ]
    },
    {
        "substance": "TriC",
        "amount": 90,
        "plate": 4,
        "location": [
            "B3"
        ]
    },
    {
        "substance": "TriC",
        "amount": 90,
        "plate": 4,
        "location": [
            "B4"
        ]
    },
    {
        "substance": "TriC",
        "amount": 90,
        "plate": 4,
        "location": [
            "B5"
        ]
    },
    {
        "substance": "TriC",
        "amount": 90,
        "plate": 4,
        "location": [
            "B6"
        ]
    },
    {
        "substance": "TriC",
        "amount": 90,
        "plate": 4,
        "location": [
            "B7"
        ]
    },
    {
        "substance": "TriC",
        "amount": 90,
        "plate": 4,
        "location": [
            "B8"
        ]
    },
    {
        "substance": "TriV",
        "amount": 115,
        "plate": 4,
        "location": [
            "C1"
        ]
    },
    {
        "substance": "TriV",
        "amount": 115,
        "plate": 4,
        "location": [
            "C2"
        ]
    },
    {
        "substance": "TriV",
        "amount": 115,
        "plate": 4,
        "location": [
            "C3"
        ]
    },
    {
        "substance": "TriV",
        "amount": 115,
        "plate": 4,
        "location": [
            "C4"
        ]
    },
    {
        "substance": "TriV",
        "amount": 115,
        "plate": 4,
        "location": [
            "C5"
        ]
    },
    {
        "substance": "TriV",
        "amount": 115,
        "plate": 4,
        "location": [
            "C6"
        ]
    },
    {
        "substance": "TriV",
        "amount": 115,
        "plate": 4,
        "location": [
            "C7"
        ]
    },
    {
        "substance": "TriV",
        "amount": 115,
        "plate": 4,
        "location": [
            "C8"
        ]
    },
    {
        "substance": "TriV",
        "amount": 115,
        "plate": 4,
        "location": [
            "D1"
        ]
    },
    {
        "substance": "TriV",
        "amount": 115,
        "plate": 4,
        "location": [
            "D2"
        ]
    },
    {
        "substance": "TriV",
        "amount": 115,
        "plate": 4,
        "location": [
            "D3"
        ]
    },
    {
        "substance": "TriV",
        "amount": 115,
        "plate": 4,
        "location": [
            "D4"
        ]
    },
    {
        "substance": "TriV",
        "amount": 115,
        "plate": 4,
        "location": [
            "D5"
        ]
    },
    {
        "substance": "TriV",
        "amount": 115,
        "plate": 4,
        "location": [
            "D6"
        ]
    },
    {
        "substance": "TriV",
        "amount": 115,
        "plate": 4,
        "location": [
            "D7"
        ]
    },
    {
        "substance": "TriV",
        "amount": 115,
        "plate": 4,
        "location": [
            "D8"
        ]
    },
    {
        "substance": "TriW",
        "amount": 167,
        "plate": 4,
        "location": [
            "E1"
        ]
    },
    {
        "substance": "TriW",
        "amount": 167,
        "plate": 4,
        "location": [
            "E2"
        ]
    },
    {
        "substance": "TriW",
        "amount": 167,
        "plate": 4,
        "location": [
            "E3"
        ]
    },
    {
        "substance": "TriW",
        "amount": 167,
        "plate": 4,
        "location": [
            "E4"
        ]
    },
    {
        "substance": "TriW",
        "amount": 167,
        "plate": 4,
        "location": [
            "E5"
        ]
    },
    {
        "substance": "TriW",
        "amount": 167,
        "plate": 4,
        "location": [
            "E6"
        ]
    },
    {
        "substance": "TriW",
        "amount": 167,
        "plate": 4,
        "location": [
            "E7"
        ]
    },
    {
        "substance": "TriW",
        "amount": 167,
        "plate": 4,
        "location": [
            "E8"
        ]
    },
    {
        "substance": "TriW",
        "amount": 167,
        "plate": 4,
        "location": [
            "F1"
        ]
    },
    {
        "substance": "TriW",
        "amount": 167,
        "plate": 4,
        "location": [
            "F2"
        ]
    },
    {
        "substance": "TriW",
        "amount": 167,
        "plate": 4,
        "location": [
            "F3"
        ]
    },
    {
        "substance": "TriW",
        "amount": 167,
        "plate": 4,
        "location": [
            "F4"
        ]
    },
    {
        "substance": "TriW",
        "amount": 167,
        "plate": 4,
        "location": [
            "F5"
        ]
    },
    {
        "substance": "TriW",
        "amount": 167,
        "plate": 4,
        "location": [
            "F6"
        ]
    },
    {
        "substance": "TriW",
        "amount": 167,
        "plate": 4,
        "location": [
            "F7"
        ]
    },
    {
        "substance": "TriW",
        "amount": 167,
        "plate": 4,
        "location": [
            "F8"
        ]
    }
]

class Opentrons:
    def __init__(self, protocol: protocol_api.ProtocolContext, deck_info: dict):
        self.protocol = protocol
        self.protocol.max_speeds["X"] = 250
        self.protocol.max_speeds["Y"] = 250
        self.protocol.max_speeds["Z"] = 250

        self.tiprack20 = self.protocol.load_labware("opentrons_96_tiprack_20ul", 1)
        self.tiprack300 = self.protocol.load_labware("opentrons_96_tiprack_300ul", 2)
        self.plate = self.protocol.load_labware("analyticalsales_48_wellplate_2000ul", 4)

        self.labware = {4: self.plate, 1: self.tiprack20, 2: self.tiprack300}

        for deck_number in deck_info:
            self.labware[int(deck_number)] = self.protocol.load_labware(
                deck_info[deck_number]["type"], int(deck_number)
            )

        deck_info_clean = {}
        for deck_number, info in deck_info.items():
            wells_only = {k: v for k, v in info.items() if k not in ("name", "type")}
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
                self.substances[substance_name].append({
                    "position": substance_position,
                    "amount": amount,
                })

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
            raise RuntimeError(f"Substance {substance_name} not found on deck.")

        if pipette.swelled != substance_name:
            self.swell_tip(pipette=pipette, position=substance_position)
            pipette.swelled = substance_name

        minimum_volume = 600
        if amount > (self.substances[substance_name][0]["amount"] - minimum_volume):
            self.substances[substance_name].pop(0)
            if len(self.substances[substance_name]) == 0:
                raise RuntimeError(f"No more {substance_name} left on the deck.")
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
            moves.append({
                "substance": cmd["substance"],
                "location": loc,
                "amount": int(cmd["amount"]),
                "plate": int(cmd["plate"]),
            })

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
