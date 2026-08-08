"""Character models and class-specific combat abilities."""

import random
from pathlib import Path

from game.terminal_art import show_scene
from game.theme import RED, RETRO_BLUE, RETRO_GREEN

IMAGES_DIR = Path(__file__).resolve().parents[1] / "images"


def image_rotation(pattern):
    """Discover active character art by naming prefix."""
    return tuple(
        path.name
        for path in sorted(IMAGES_DIR.glob(pattern))
        if not path.stem.endswith("_deprecated")
    )

# Base Character class
class Character:
    profile_image = "profile_warrior.txt"
    attack_images = image_rotation("attack_warrior_*.txt")

    def __init__(self, name, health, attack_power):
        self.name = name
        self.health = health
        self.attack_power = attack_power
        self.max_health = health 
        self.is_blocking = False 
        self.inventory = []

    def attack(self, opponent): 
        multiplier = random.uniform(0.1, 1.0)  # 10% to 100% damage
        damage = int(self.attack_power * multiplier)
        
        defense_mult = 1
        
        if opponent.is_blocking:
            defense_mult = random.uniform(0.1, 1.0)  # 10% to 100% defense / evasion
            damage = int(damage * defense_mult)  # reduce damage
            opponent.is_blocking = False
        
        opponent.health = max(0, opponent.health - damage)
        if multiplier * defense_mult < 0.25:
            desc = "glancing blow"
        elif multiplier * defense_mult < 0.75:
            desc = "solid hit"
        else:
            desc = "CRITICAL HIT"

        # print(f"\n{separator}\n{self.name} lands a {desc}, dealing {damage} damage!")
        is_wizard = isinstance(self, EvilWizard)
        attack_image = random.choice(self.attack_images)
        show_scene(
            attack_image,
            text=f"{self.name} lands a {desc}, dealing {damage} damage!",
            text_pos=(13, 12),
            text_color=RED if is_wizard else RETRO_GREEN,
            art_color=RED if is_wizard else RETRO_BLUE,
        )
        
        if opponent.health <= 0:
            print(f"{opponent.name} has been defeated!")

        return damage
            
    def heal(self): 
        heal_amount = 25
        previous_health = self.health
        self.health = min(self.max_health, self.health + heal_amount)
        self.healings -= 1
        # print(f"{self.name} heals for {heal_amount}. Current health: {self.health}/{self.max_health}")
               
        show_scene(
            "potion_01.txt",
            text=f"{self.name} heals for {heal_amount}. Current health: {self.health}/{self.max_health}",
            text_pos=(50, 12),
            text_color=RETRO_GREEN
        )

        return self.health - previous_health
        

    def display_stats(self):
        if hasattr(self, "special_attacks") and hasattr(self, "defenses"):
            print(f"{self.name}'s Stats - Health: {self.health}/{self.max_health}, Attack Power: {self.attack_power}, Special Attacks: {self.special_attacks}, Special Defenses: {self.defenses}")
        else:
            print(f"{self.name}'s Stats - Health: {self.health}/{self.max_health}, Attack Power: {self.attack_power}")

# Warrior class (inherits from Character)
class Warrior(Character):
    profile_image = "profile_warrior.txt"
    attack_images = image_rotation("attack_warrior_*.txt")
    special_attack_images = image_rotation("special-attack_warrior_*.txt")

    def __init__(self, name):
        super().__init__(name, health=140, attack_power=25)
        self.special_attacks = 3
        self.defenses = 6
        self.healings = 2
        self.max_health = 140
        
    # Warrior's special attack: Berzerk Blade
    def special_attack(self, opponent):
        damage = int(self.attack_power * 2.5)
        opponent.health = max(0, opponent.health - damage)
        self.special_attacks -= 1
        # print(f"{self.name} attacks {opponent.name} with Berzerk Blade, inflicting extra damage: damage is {self.attack_power * 2.5}!")
        
        show_scene(
            random.choice(self.special_attack_images),
            text=f"{self.name} attacks {opponent.name} with Berzerk Blade, inflicting extra damage: damage is {damage}!",
            text_pos=(30, 28),
            text_color=RETRO_GREEN
        )
        return damage
    
    # Warrior's defensive ability: Golden Shield  
    def defense(self):
        self.is_blocking = True
        self.defenses -= 1
        print(f"{self.name} prepares to block the next attack with Golden Shield!")
        
        show_scene(
            "defense_warrior_01.txt",
            text=f"{self.name} prepares to block the next attack with Golden Shield!",
            text_pos=(30, 28),
            text_color=RETRO_GREEN
        )

# Mage class (inherits from Character)
class Mage(Character):
    profile_image = "profile_mage.txt"
    attack_images = image_rotation("attack_mage_*.txt")
    special_attack_images = image_rotation("special-attack_mage_*.txt")

    def __init__(self, name):
        super().__init__(name, health=100, attack_power=35)
        self.special_attacks = 4
        self.defenses = 4
        self.healings = 3
        self.max_health = 100
        
    # Mage's special attack: Staff Quake
    def special_attack(self, opponent):
        damage = int(self.attack_power * 1.5)
        opponent.health = max(0, opponent.health - damage)
        self.special_attacks -= 1
        show_scene(
            random.choice(self.special_attack_images),
            text=f"{self.name} attacks {opponent.name} with Staff Quake, inflicting extra damage: damage is {damage}!",
            text_pos=(30, 8),
            text_color=RETRO_GREEN
        )
        return damage
    
    # Mage's defensive ability: Teleport  
    def defense(self):
        self.is_blocking = True
        self.defenses -= 1
        print(f"{self.name} Teleports to evade the next attack!")
        
        show_scene(
            "defense_mage_01.txt",
            text=f"{self.name} Teleports to evade the next attack!",
            text_pos=(22, 8),
            text_color=RETRO_GREEN
        )

# EvilWizard class (inherits from Character)
class EvilWizard(Character):
    profile_image = "profile_wizard.txt"
    attack_images = image_rotation("attack_wizard_*.txt")

    def __init__(self, name):
        super().__init__(name, health=150, attack_power=15)
        self.max_health = 150

    def regenerate(self):
            self.health = min(self.max_health, self.health + 5)
            show_scene(
                "evil-castle_01.txt",
                text=f"{self.name} regenerates 5 health! Current health: {self.health}",
                text_pos=(40, 18),
                text_color=RED,
                art_color=RED,
            )
            # print(f"{self.name} regenerates 5 health! Current health: {self.health}")

# Archer class (inherits from Character)
class Archer(Character):
    profile_image = "profile_archer.txt"
    attack_images = image_rotation("attack_archer_*.txt")
    special_attack_images = image_rotation("special-attack_archer_*.txt")

    def __init__(self, name):
        super().__init__(name, health=100, attack_power=20)
        self.special_attacks = 5
        self.defenses = 5
        self.healings = 4
        self.max_health = 100
        
    # Archer's special attack: Quick Shot
    def special_attack(self, opponent):
        damage = self.attack_power * 2
        opponent.health = max(0, opponent.health - damage)
        self.special_attacks -= 1
        # print(f"{self.name} attacks {opponent.name} with a Quick Shot, inflicting double damage: damage is {self.attack_power * 2}!")
        
        show_scene(
            random.choice(self.special_attack_images),
            text=f"{self.name} attacks {opponent.name} with a Quick Shot, inflicting double damage: damage is {damage}!",
            text_pos=(22, 8),
            text_color=RETRO_GREEN
        )
        return damage
    
    # Archer's defensive ability: Evade    
    def defense(self):  
        self.is_blocking = True
        self.defenses -= 1
        print(f"{self.name} evades the next attack!")
        
        show_scene(
            "defense_archer_01.txt",
            text=f"{self.name} evades the next attack!",
            text_pos=(22, 8),
            text_color=RETRO_GREEN
        )

# Paladin class (inherits from Character)
class Paladin(Character):
    profile_image = "profile_paladin.txt"
    attack_images = image_rotation("attack_paladin_*.txt")
    special_attack_images = image_rotation("special-attack_paladin_*.txt")

    def __init__(self, name):
        super().__init__(name, health=100, attack_power=20)
        self.special_attacks = 5
        self.defenses = 5
        self.healings = 5
        self.max_health = 100
        
    # Paladin's special attack: Holy Strike
    def special_attack(self, opponent):
        damage = self.attack_power * 2
        opponent.health = max(0, opponent.health - damage)
        self.special_attacks -= 1
        # print(f"{self.name} attacks {opponent.name} with a Holy Strike, inflicting extra damage: damage is {self.attack_power * 2}!")
        
        show_scene(
            random.choice(self.special_attack_images),
            text=f"{self.name} attacks {opponent.name} with a Holy Strike, inflicting extra damage: damage is {damage}!",
            text_pos=(41, 8),
            text_color=RETRO_GREEN
        )
        return damage
    
    # Paladin's defensive ability: Divine Shield
    def defense(self):
        self.is_blocking = True
        self.defenses -= 1
        # print(f"{self.name} prepares to block the next attack with Divine Shield!")
        
        show_scene(
            "defense_paladin_01.txt",
            text=f"{self.name} prepares to block the next attack with Divine Shield!",
            text_pos=(32, 8),
            text_color=RETRO_GREEN
        )
