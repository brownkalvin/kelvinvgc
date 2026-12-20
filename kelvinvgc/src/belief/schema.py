# A database schema is the blueprint or architecture that defines
# how data is organized, structured, and related within a database
# tidies up data e.g. normalizing IDs, validating constraints, and ensuring consistency

def normalize_id(text):
    result = ""                     # start from an empty string
    for char in text.lower():       # Convert to lowercase
        if char.isalnum():          # Keep alphanumeric characters
            result += char          # add to result if it's alphanumeric
    return result

class PokemonSlot:
    def __init__(self, species, item=None, ability=None, moves=None, bring_role="unknown"):
        self.species = normalize_id(species)
        self.item = normalize_id(item) if item else None
        self.ability = normalize_id(ability) if ability else None
        self.moves = set(normalize_id(move) for move in moves) if moves else ()
        self.bring_role = bring_role

        if self.species == "":
            raise ValueError("Species cannot be empty")
        if len(self.moves) > 4:
            raise ValueError("A PokemonSlot can have at most 4 moves")
        if len(self.moves) != len(set(self.moves)):
            raise ValueError("Duplicate moves are not allowed in a PokemonSlot")
        if self.bring_role not in ("lead","back","unknown","bench"):
            raise ValueError("bring_role must be 'lead', 'back', 'unknown', or 'bench'")


class TeamRecord:
    def __init__(self, record_id, source, opp_team, observed_order=None, brought_complete=False, date=None, player_team=None):
        self.record_id = record_id
        self.source = source
        self.opp_team = tuple(opp_team)
        opp_species = []
        for slot in self.opp_team:
            opp_species.append(slot.species)
        self.observed_order = tuple(normalize_id(mon) for mon in observed_order) if observed_order else ()
        self.brought_complete = brought_complete
        self.date = date
        self.player_team = tuple(normalize_id(s) for s in player_team) if player_team else None

        if self.record_id == "":
            raise ValueError("record_id cannot be empty")
        if self.source not in ("ots_paste", "bo1_replay", "ots_replay"):
            raise ValueError("source must be 'ots_paste', 'bo1_replay', or 'ots_replay'")
        if len(self.opp_team) != 6 or len(opp_species) != len(set(opp_species)):
            raise ValueError("opp_team must contain exactly 6 PokemonSlot instances")
        if self.brought_complete == True and len(self.observed_order) < 4:
            raise ValueError("brought_complete=True requires at least 4 species in observed_order")
        if len(self.observed_order) > 4 or len(self.observed_order) != len(set(self.observed_order)):
            raise ValueError("observed_order cannot contain duplicate species")
        if self.source == "ots_paste" and (self.brought_complete or len(self.observed_order) > 0):
            raise ValueError("ots_paste cannot have brought_complete=True or an observed_order")
        for mon in self.observed_order:
            if mon not in opp_species:
                raise ValueError(f"{mon} is not in opp_team")
        if self.player_team is not None:
            if len(self.player_team) != 6 or len(self.player_team) != len(set(self.player_team)):
                 raise ValueError("player_team must contain 6 unique species")


class InferenceQuery:
    def __init__(self, opp_team, player_team=None, revealed_order=None, excluded_items_per_slot=None):
        if excluded_items_per_slot is None:
            self.excluded_items_per_slot = [set() for _ in range(6)]
        else:
            cleaned = []
            for bucket in excluded_items_per_slot:
                clean_bucket = set()
                for item in bucket:
                    clean_bucket.add(normalize_id(item))
                cleaned.append(clean_bucket)
            self.excluded_items_per_slot = cleaned

        self.opp_team = tuple(opp_team)
        opp_species = []
        for slot in self.opp_team:
            opp_species.append(slot.species)
        self.player_team = tuple(normalize_id(s) for s in player_team) if player_team else None
        self.revealed_order = tuple(normalize_id(mon) for mon in revealed_order) if revealed_order else ()
        
        if len(self.opp_team) != 6 or len(set(opp_species)) != 6:
            raise ValueError("opp_team must contain exactly 6 unique PokemonSlot instances")
        if self.player_team is not None and (len(self.player_team) != 6 or len(set(self.player_team)) != 6):
            raise ValueError("player_team must contain exactly 6 unique species")
        if len(self.revealed_order) > 4 or len(set(self.revealed_order)) != len(self.revealed_order):
            raise ValueError("revealed_order cannot contain duplicates and must have at most 4 species")
        if excluded_items_per_slot is not None and len(excluded_items_per_slot) != 6:
            raise ValueError("excluded_items_per_slot must have exactly 6 buckets")
        for mon in self.revealed_order:
            if mon not in opp_species:
                raise ValueError(f"{mon} is not in opp_team")
        

if __name__ == "__main__":
    team = [
        PokemonSlot("Rillaboom", item="Assault Vest"),
        PokemonSlot("Sneasler", item="Grassy Seed"),
        PokemonSlot("Incineroar", item="Safety Goggles"),
        PokemonSlot("Froslass", item="Froslassite"),
        PokemonSlot("Heatran", item="Leftovers"),
        PokemonSlot("Archaludon", item="Power Herb"),
    ]

    rec = TeamRecord("test_001", "ots_paste", team)
    print("Created:", rec.record_id, "| mons:", len(rec.opp_team))

    q = InferenceQuery(
        opp_team=team,
        revealed_order=["Rillaboom", "Sneasler"],
        excluded_items_per_slot=[set(), set(), set(), set(), set(), {"Assault Vest"}],
    )
    print("Query leads:", q.revealed_order, "| Slot 6 ruled out:", q.excluded_items_per_slot[5])
