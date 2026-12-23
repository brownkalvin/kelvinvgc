# pokémon rules, moves, abilities, items in the regulation

import json
from src.belief.schema import normalize_id

def load_json(filepath):
    with open(filepath, "r") as f:
        return json.load(f)

class RegMD:
    def __init__(self,catalog="data/static/champions/mechanics_catalog.json",species="data/static/champions/species.json",items="data/static/champions/items.json",learnsets="data/static/champions/learnsets.json"):
        self.catalog = load_json(catalog)
        self.species = load_json(species)
        self.items = load_json(items)
        self.learnsets = load_json(learnsets)
        self.legal_moves = set(self.catalog["legal_entities"]["moves"])
        self.legal_moves.discard("struggle")
        self.legal_items = set(self.catalog["legal_entities"]["items"])


    def get_abilities(self,species):
        mons = normalize_id(species)
        if mons not in self.species:
            raise ValueError(f"{species} not found in species data")

        abilities = set()
        for ability in self.species[mons]["abilities"].values():
            abilities.add(normalize_id(ability))
        return abilities
    
    def is_mega_stone(self,item):
        item_norm = normalize_id(item)
        if item_norm not in self.items:
            return False
        return bool(self.items[item_norm]["megaStone"])

    def get_learnset(self,species):
        moves = set()
        mons = normalize_id(species)
        if mons not in self.learnsets:
            raise ValueError(f"{species} not found in learnsets data")
        for move in self.learnsets[mons]:
            clean_move = normalize_id(move)
            if clean_move in self.legal_moves:
                moves.add(clean_move)
        return moves

    def get_items(self, species, used_items=None, excluded_items=None):
        mons = normalize_id(species)
        if mons not in self.species:
            raise ValueError(f"{species} not found in species data")
        used_clean = set()
        if used_items is not None:
            for item in used_items:
                used_clean.add(normalize_id(item))
        excluded_clean = set()
        if excluded_items is not None:
            for item in excluded_items:
                excluded_clean.add(normalize_id(item))
        allowed_items = set()
        for item in self.legal_items:
            if item in used_clean:
                continue
            if item in excluded_clean:
                continue
            users = self.items[item]["itemUser"]
            users = self.items[item]["itemUser"]
            if users is not None:
                clean_users = set()
                for user in users:
                    clean_users.add(normalize_id(user))
                if mons not in clean_users:
                    continue
            allowed_items.add(item)
        return allowed_items

if __name__ == "__main__":
    dex = RegMD()
    print("Charizard abilities:", dex.get_abilities("Charizard"))
    print("Gardevoir abilities:", dex.get_abilities("Gardevoir"))
    print("Is Charizardite Y mega stone?", dex.is_mega_stone("Charizardite Y"))
    print("Is Grassy Seed mega stone?", dex.is_mega_stone("Grassy Seed"))

    # Quick peek for our next step (learnsets & legal items)
    print("Sample legal items:", dex.catalog["legal_entities"]["items"][:5])
    print("Sample legal moves:", dex.catalog["legal_entities"]["moves"][:5])
    print("Charizard learnset sample:", list(dex.learnsets["charizard"].items())[:3])

    sneasler_moves = dex.get_learnset("Sneasler")
    print("Sneasler legal move count:", len(sneasler_moves))
    print("Can Sneasler learn Dire Claw?", "direclaw" in sneasler_moves)
    print("Can Sneasler learn Hydro Pump?", "hydropump" in sneasler_moves)
    print("Can Sneasler learn Struggle?", "struggle" in sneasler_moves)
    print("Indeedee-F legal move count:", len(dex.get_learnset("Indeedee-F")))

    # 1. Species-locked Mega Stones
    sneasler_items = dex.get_items("Sneasler")
    charizard_items = dex.get_items("Charizard")
    print("Can Sneasler hold Grassy Seed?", "grassyseed" in sneasler_items)           # True
    print("Can Sneasler hold Charizardite Y?", "charizarditey" in sneasler_items)    # False
    print("Can Charizard hold Charizardite Y?", "charizarditey" in charizard_items)  # True

    # 2. Item Clause (same item banned on two teammates)
    incin_items = dex.get_items("Incineroar", used_items=["Assault Vest"])
    print("Can Incineroar hold Assault Vest if Rillaboom has it?", "assaultvest" in incin_items)  # False

    # 3. Dual-Mega IS legal (different Mega Stone stays allowed!)
    zard_dual_mega = dex.get_items("Charizard", used_items=["Froslassite"])
    print("Can Charizard STILL hold Charizardite Y if Froslass has Froslassite?", "charizarditey" in zard_dual_mega)  # True

    # 4. Excluded items (clicked Protect -> no Assault Vest)
    arch_items = dex.get_items("Archaludon", excluded_items=["Assault Vest"])
    print("Can Archaludon hold Assault Vest after using Protect?", "assaultvest" in arch_items)  # False