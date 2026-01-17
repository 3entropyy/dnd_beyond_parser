from pydantic import BaseModel
from typing import List, Optional, Dict

class Stats(BaseModel):
    strength: int
    dexterity: int
    constitution: int
    intelligence: int
    wisdom: int
    charisma: int

class Weapon(BaseModel):
    name: str
    hit_bonus: str
    damage: str
    notes: str

class CharacterSheet(BaseModel):
    name: str
    level: int
    class_name: str
    race: str
    background: str
    alignment: str
    
    hp_max: int
    armor_class: int
    speed: str
    initiative: str
    proficiency_bonus: str
    
    stats: Stats
    saving_throws: Dict[str, int]
    skills: Dict[str, int]
    senses: Dict[str, int]
    
    attacks: List[Weapon]
    equipment: List[str]
    
    raw_bio: str