"""
PYTHON FUNDAMENTALS: A GAMER'S GUIDE
====================================

This program demonstrates core Python concepts using a simple RPG character system.
Think of it like a character save file in your favorite RPG!

CONCEPTS COVERED:
- Classes (character blueprints)
- Objects (actual character instances)
- Methods (actions your character can do)
- Functions (utility tools)
- Pickling (saving/loading your game)
"""

import pickle  # This is Python's "save game" module


# =============================================================================
# CLASSES: Think of this as a CHARACTER BLUEPRINT
# =============================================================================
# Just like how all Warriors share common traits (health, attack power),
# a class defines what ALL objects of that type will have.

class RPGCharacter:
    """
    This is our character blueprint. Every character we create will have:
    - A name
    - Health points (HP)
    - Attack power
    - Level
    
    Think of this like the character creation screen in a game!
    """
    
    def __init__(self, name, char_class):
        """
        __init__ is the CONSTRUCTOR - it runs when you create a new character.
        This is like clicking "Create Character" and entering your name.
        
        WHY: We need to set up initial stats when creating a character.
        WHAT: Sets name, class, and starting stats based on class choice.
        """
        self.name = name
        self.char_class = char_class
        self.level = 1
        
        # Different classes start with different stats (like in Dark Souls!)
        if char_class == "Warrior":
            self.hp = 150
            self.attack = 20
        elif char_class == "Mage":
            self.hp = 80
            self.attack = 35
        else:  # Rogue
            self.hp = 100
            self.attack = 25
        
        self.max_hp = self.hp  # Remember max HP for healing
    
    def take_damage(self, damage):
        """
        METHOD: An action the character can perform (like pressing a button).
        
        WHY: Characters need to be able to take damage in combat.
        WHAT: Reduces HP and checks if character is defeated.
        """
        self.hp -= damage
        if self.hp < 0:
            self.hp = 0
        print(f"{self.name} took {damage} damage! HP: {self.hp}/{self.max_hp}")
    
    def heal(self, amount):
        """
        METHOD: Another action - using a health potion!
        
        WHY: Players need to recover health.
        WHAT: Increases HP but can't exceed max HP.
        """
        self.hp += amount
        if self.hp > self.max_hp:
            self.hp = self.max_hp
        print(f"{self.name} healed {amount} HP! HP: {self.hp}/{self.max_hp}")
    
    def level_up(self):
        """
        METHOD: Character progression (like leveling up in an RPG).
        
        WHY: Characters need to grow stronger.
        WHAT: Increases level and boosts stats.
        """
        self.level += 1
        self.max_hp += 20
        self.hp = self.max_hp  # Full heal on level up!
        self.attack += 5
        print(f"🎉 {self.name} leveled up to level {self.level}!")
        print(f"   Stats: HP {self.max_hp}, Attack {self.attack}")
    
    def get_stats(self):
        """
        METHOD: Display character info (like opening the status menu).
        
        WHY: Players need to check their character's current state.
        WHAT: Returns a formatted string with all character info.
        """
        return f"""
╔════════════════════════════════════╗
  {self.name} - Level {self.level} {self.char_class}
╠════════════════════════════════════╣
  HP: {self.hp}/{self.max_hp}
  Attack: {self.attack}
╚════════════════════════════════════╝
"""


# =============================================================================
# FUNCTIONS: Utility tools that work with objects
# =============================================================================
# Functions are like game mechanics that work on characters but aren't
# tied to the character itself (like a combat system or save/load system).

def battle(attacker, defender):
    """
    FUNCTION: A standalone piece of code that performs a specific task.
    
    WHY: We want to simulate combat between two characters.
    WHAT: Takes two character objects and has one attack the other.
    
    Note: Functions can work with objects passed as parameters!
    """
    print(f"\n⚔️  {attacker.name} attacks {defender.name}!")
    defender.take_damage(attacker.attack)
    
    if defender.hp == 0:
        print(f"💀 {defender.name} has been defeated!")
        return True  # Battle over
    return False  # Battle continues


def save_character(character, filename):
    """
    FUNCTION: Save character to a file using PICKLING.
    
    WHY: We need to save our progress so we don't lose our character!
    WHAT: Converts the character object into a file (like saving your game).
    
    PICKLING: Python's way of turning objects into files and back again.
    Think of it as taking a photo of your character's exact state and
    storing it on your hard drive. Later, you can load that photo and
    restore your character exactly as they were!
    """
    with open(filename, 'wb') as file:  # 'wb' = write binary mode
        pickle.dump(character, file)  # "Pickle" the object into the file
    print(f"💾 Character saved to {filename}")


def load_character(filename):
    """
    FUNCTION: Load character from a file using UNPICKLING.
    
    WHY: We want to continue playing with our saved character.
    WHAT: Reads the file and recreates the character object.
    
    This is like loading your saved game - you get your character back
    exactly as they were when you saved!
    """
    with open(filename, 'rb') as file:  # 'rb' = read binary mode
        character = pickle.load(file)  # "Unpickle" the object from the file
    print(f"📂 Character loaded from {filename}")
    return character


# =============================================================================
# MAIN PROGRAM: Let's put it all together!
# =============================================================================

def main():
    """
    The main function is like the game's main loop - it orchestrates everything.
    """
    print("=" * 50)
    print("WELCOME TO THE PYTHON RPG TUTORIAL")
    print("=" * 50)
    
    # -------------------------------------------------------------------------
    # CREATING OBJECTS: Making actual characters from our blueprint
    # -------------------------------------------------------------------------
    # The class is the blueprint, these are the actual characters (objects)!
    
    print("\n📋 Creating characters...")
    hero = RPGCharacter("Aragorn", "Warrior")
    enemy = RPGCharacter("Goblin", "Rogue")
    
    # Each object has its own independent data
    print(hero.get_stats())
    print(enemy.get_stats())
    
    # -------------------------------------------------------------------------
    # USING METHODS: Characters doing actions
    # -------------------------------------------------------------------------
    
    print("\n🎮 Starting battle sequence...")
    
    # Round 1: Hero attacks
    battle(hero, enemy)
    
    # Round 2: Enemy attacks back
    battle(enemy, hero)
    
    # Hero uses a health potion
    print("\n🧪 Hero uses health potion...")
    hero.heal(30)
    
    # Round 3: Hero attacks again
    battle(hero, enemy)
    
    # Hero wins and levels up!
    print("\n⭐ Victory!")
    hero.level_up()
    print(hero.get_stats())
    
    # -------------------------------------------------------------------------
    # PICKLING: Saving and loading (like a save file system)
    # -------------------------------------------------------------------------
    
    print("\n💾 SAVE SYSTEM DEMO")
    print("-" * 50)
    
    # Save our hero to a file
    save_character(hero, "hero_save.pkl")
    
    # Simulate closing the game...
    print("\n👋 [Simulating game exit...]")
    print("   Hero object will be deleted from memory...")
    original_hero = hero  # Keep reference for comparison
    del hero  # Remove hero from memory (like closing the game)
    
    # Now load the hero back!
    print("\n🎮 [Simulating game restart...]")
    hero = load_character("hero_save.pkl")
    
    # Verify the loaded character is exactly the same!
    print("\n✅ Verification:")
    print(f"   Loaded character has same stats? {hero.level == original_hero.level}")
    print(hero.get_stats())
    
    # -------------------------------------------------------------------------
    # KEY TAKEAWAYS
    # -------------------------------------------------------------------------
    
    print("\n" + "=" * 50)
    print("KEY CONCEPTS SUMMARY")
    print("=" * 50)
    print("""
📚 WHAT YOU LEARNED:

1. CLASSES = Blueprints (like character templates)
   - Define what properties and actions all objects will have

2. OBJECTS = Actual instances (like specific characters)
   - Created from classes
   - Each has its own independent data

3. METHODS = Actions objects can perform (like character abilities)
   - Functions that belong to a class
   - Use 'self' to access the object's own data

4. FUNCTIONS = Standalone utilities (like game mechanics)
   - Can work with objects as parameters
   - Don't belong to any specific class

5. PICKLING = Saving/Loading objects (like save files)
   - pickle.dump() = save object to file
   - pickle.load() = load object from file
   - Preserves the exact state of the object

Think of it this way:
- Class = Character creation screen
- Object = Your actual character
- Methods = Abilities your character can use
- Functions = Game mechanics that work with characters
- Pickling = Save/Load system
""")


# This runs the program when you execute the file
if __name__ == "__main__":
    main()