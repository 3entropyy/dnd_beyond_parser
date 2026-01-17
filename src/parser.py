import fitz
import re
from typing import List, Dict
from .models import CharacterSheet, Stats, Weapon

class DndPdfParser:
    def __init__(self, filepath: str):
        self.doc = fitz.open(filepath)
        self.forms = self._extract_forms()

    def _extract_forms(self):
        data = {}
        for page in self.doc:
            for widget in page.widgets():
                if widget.field_name:
                    data[widget.field_name] = widget.field_value
        return data

    def _get_val(self, keys: List[str], default=None):
        for k in keys:
            if k in self.forms:
                val = self.forms[k]
                if val and str(val).strip():
                    return val
        return default

    def _to_int(self, val, default=0):
        try:
            return int(str(val).replace('+', ''))
        except (ValueError, TypeError):
            return default

    def _clean_class(self, raw_val):
        if not raw_val or raw_val == "Commoner":
            return "Unknown Class", 1
        match = re.match(r"(.+?)\s*(\d+)$", str(raw_val).strip())
        if match:
            return match.group(1).strip(), int(match.group(2))
        return raw_val, 1

    def _extract_skills(self) -> Dict[str, int]:
        skill_map = {
            "Acrobatics": ["Acrobatics"],
            "Animal Handling": ["Animal", "AnimalHandling"],
            "Arcana": ["Arcana"],
            "Athletics": ["Athletics"],
            "Deception": ["Deception"],
            "History": ["History"],
            "Insight": ["Insight"],
            "Intimidation": ["Intimidation"],
            "Investigation": ["Investigation"],
            "Medicine": ["Medicine"],
            "Nature": ["Nature"],
            "Perception": ["Perception"],
            "Performance": ["Performance"],
            "Persuasion": ["Persuasion"],
            "Religion": ["Religion"],
            "Sleight of Hand": ["SleightofHand", "Sleight of Hand"],
            "Stealth": ["Stealth", "Stealth "],
            "Survival": ["Survival"]
        }
        return {k: self._to_int(self._get_val(v, 0)) for k, v in skill_map.items()}

    def _extract_saves(self) -> Dict[str, int]:
        save_map = {
            "Strength": ["ST Strength"],
            "Dexterity": ["ST Dexterity"],
            "Constitution": ["ST Constitution"],
            "Intelligence": ["ST Intelligence"],
            "Wisdom": ["ST Wisdom"],
            "Charisma": ["ST Charisma"]
        }
        return {k: self._to_int(self._get_val(v, 0)) for k, v in save_map.items()}

    def _extract_weapons(self) -> List[Weapon]:
        weapons = []
        for i in range(0, 6):
            suffix = "" if i == 0 else f" {i+1}"
            suffix_stat = "1" if i == 0 else f"{i+1}" 
            
            name_key = f"Wpn Name{suffix}"
            if i == 0: name_key = "Wpn Name"
            
            name = self.forms.get(name_key)
            if name:
                weapons.append(Weapon(
                    name=name,
                    hit_bonus=str(self.forms.get(f"Wpn{suffix_stat} AtkBonus", "")),
                    damage=str(self.forms.get(f"Wpn{suffix_stat} Damage", "")),
                    notes=str(self.forms.get(f"Wpn Notes {suffix_stat}", ""))
                ))
        return weapons

    def _extract_inventory(self) -> List[str]:
        items = []
        for i in range(25):
            item = self.forms.get(f"Eq Name{i}")
            qty = self.forms.get(f"Eq Qty{i}", "1")
            if item:
                items.append(f"{item} (x{qty})")
        return items

    def parse(self) -> CharacterSheet:
        c_raw = self._get_val(["CLASS  LEVEL", "ClassLevel", "Class and Level"], "Commoner")
        c_name, c_level = self._clean_class(c_raw)
        
        bio_fields = [
            f"Race: {self._get_val(['RACE', 'Race'], '')}",
            f"Background: {self._get_val(['BACKGROUND', 'Background'], '')}",
            f"\n--- Features & Traits ---\n{self._get_val(['FeaturesTraits1'], '')} {self._get_val(['FeaturesTraits2'], '')}",
            f"\n--- Backstory ---\n{self._get_val(['Backstory', 'CHARACTER BACKSTORY'], '')}",
            f"\n--- Personality ---\n{self._get_val(['PersonalityTraits'], '')}",
            f"Ideals: {self._get_val(['Ideals'], '')}",
            f"Bonds: {self._get_val(['Bonds'], '')}",
            f"Flaws: {self._get_val(['Flaws'], '')}",
        ]
        
        return CharacterSheet(
            name=self._get_val(["CharacterName", "Character Name"], "Unknown"),
            level=c_level,
            class_name=c_name,
            race=self._get_val(["RACE", "Race"], "Unknown"),
            background=self._get_val(["BACKGROUND", "Background"], "Unknown"),
            alignment=self._get_val(["ALIGNMENT", "Alignment"], "Unknown"),
            
            hp_max=self._to_int(self._get_val(["MaxHP", "HPMax", "HPM"], 10)),
            armor_class=self._to_int(self._get_val(["AC", "Armor Class"], 10)),
            speed=self._get_val(["Speed", "SPEED"], "30 ft"),
            initiative=str(self._get_val(["Init", "INITIATIVE"], "+0")),
            proficiency_bonus=str(self._get_val(["ProfBonus", "PROFICIENCY BONUS"], "+2")),
            
            stats=Stats(
                strength=self._to_int(self._get_val(["STR", "Strength"], 10)),
                dexterity=self._to_int(self._get_val(["DEX", "Dexterity"], 10)),
                constitution=self._to_int(self._get_val(["CON", "Constitution"], 10)),
                intelligence=self._to_int(self._get_val(["INT", "Intelligence"], 10)),
                wisdom=self._to_int(self._get_val(["WIS", "Wisdom"], 10)),
                charisma=self._to_int(self._get_val(["CHA", "Charisma"], 10)),
            ),
            
            saving_throws=self._extract_saves(),
            skills=self._extract_skills(),
            
            senses={
                "passive_perception": self._to_int(self._get_val(["Passive1"], 10)),
                "passive_insight": self._to_int(self._get_val(["Passive2"], 10)),
                "passive_investigation": self._to_int(self._get_val(["Passive3"], 10)),
            },
            
            attacks=self._extract_weapons(),
            equipment=self._extract_inventory(),
            
            raw_bio="\n".join([b for b in bio_fields if b])
        )

    def close(self):
        self.doc.close()