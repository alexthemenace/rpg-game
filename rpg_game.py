#!/usr/bin/env python3
"""
Zombie & Alien Invasion RPG
A text-based RPG where you fight zombies, aliens, and weird creatures!
"""

import random
import sys
from typing import Dict, List, Optional


class Item:
    """Represents an item that can be used in the game."""
    
    def __init__(self, name: str, item_type: str, value: int, description: str):
        self.name = name
        self.item_type = item_type
        self.value = value
        self.description = description
    
    def __str__(self):
        return f"{self.name} ({self.item_type}, +{self.value})"


class Character:
    """Base character class for both player and enemies."""
    
    def __init__(self, name: str, max_hp: int, attack: int, defense: int):
        self.name = name
        self.max_hp = max_hp
        self.hp = max_hp
        self.attack = attack
        self.defense = defense
        self.is_alive = True
    
    def take_damage(self, damage: int) -> int:
        """Apply damage to character and return actual damage taken."""
        actual_damage = max(0, damage - self.defense)
        self.hp -= actual_damage
        if self.hp <= 0:
            self.hp = 0
            self.is_alive = False
        return actual_damage
    
    def heal(self, amount: int):
        """Heal the character."""
        self.hp = min(self.hp + amount, self.max_hp)
    
    def attack_target(self, target: 'Character') -> int:
        """Attack another character and return damage dealt."""
        base_damage = self.attack + random.randint(-2, 3)
        return target.take_damage(base_damage)


class Player(Character):
    """Player character with inventory and experience."""
    
    def __init__(self, name: str):
        super().__init__(name, max_hp=100, attack=10, defense=5)
        self.inventory: List[Item] = []
        self.gold = 50
        self.experience = 0
        self.level = 1
        self.max_inventory_size = 10
    
    def add_item(self, item: Item) -> bool:
        """Add item to inventory if there's space."""
        if len(self.inventory) < self.max_inventory_size:
            self.inventory.append(item)
            return True
        return False
    
    def use_item(self, item_index: int) -> bool:
        """Use an item from inventory."""
        if 0 <= item_index < len(self.inventory):
            item = self.inventory[item_index]
            if item.item_type == "health":
                self.heal(item.value)
                print(f"You used {item.name} and restored {item.value} HP!")
                self.inventory.pop(item_index)
                return True
            elif item.item_type == "weapon":
                self.attack += item.value
                print(f"You equipped {item.name}! Attack increased by {item.value}!")
                self.inventory.pop(item_index)
                return True
            elif item.item_type == "armor":
                self.defense += item.value
                print(f"You equipped {item.name}! Defense increased by {item.value}!")
                self.inventory.pop(item_index)
                return True
        return False
    
    def gain_experience(self, exp: int):
        """Gain experience and level up if needed."""
        self.experience += exp
        exp_needed = self.level * 50
        if self.experience >= exp_needed:
            self.level_up()
    
    def level_up(self):
        """Level up the player."""
        self.level += 1
        self.max_hp += 20
        self.hp = self.max_hp
        self.attack += 3
        self.defense += 2
        print(f"\n🎉 LEVEL UP! You are now level {self.level}!")
        print(f"HP: {self.max_hp} | Attack: {self.attack} | Defense: {self.defense}")
    
    def show_stats(self):
        """Display player statistics."""
        print(f"\n{'='*50}")
        print(f"Player: {self.name} | Level: {self.level}")
        print(f"HP: {self.hp}/{self.max_hp} | Attack: {self.attack} | Defense: {self.defense}")
        print(f"Gold: {self.gold} | Experience: {self.experience}/{self.level * 50}")
        print(f"{'='*50}\n")
    
    def show_inventory(self):
        """Display inventory contents."""
        print("\n--- Inventory ---")
        if not self.inventory:
            print("Your inventory is empty.")
        else:
            for i, item in enumerate(self.inventory):
                print(f"{i+1}. {item} - {item.description}")
        print(f"Gold: {self.gold}")


class Enemy(Character):
    """Enemy character with rewards."""
    
    def __init__(self, name: str, max_hp: int, attack: int, defense: int, 
                 exp_reward: int, gold_reward: int, description: str):
        super().__init__(name, max_hp, attack, defense)
        self.exp_reward = exp_reward
        self.gold_reward = gold_reward
        self.description = description


class Room:
    """Represents a location in the game."""
    
    def __init__(self, name: str, description: str, enemy: Optional[Enemy] = None, 
                 items: Optional[List[Item]] = None):
        self.name = name
        self.description = description
        self.enemy = enemy
        self.items = items or []
        self.visited = False
        self.cleared = False


class Game:
    """Main game controller."""
    
    def __init__(self):
        self.player: Optional[Player] = None
        self.current_room: Optional[Room] = None
        self.rooms: List[Room] = []
        self.game_running = True
        self.rooms_cleared = 0
        
    def create_enemies(self) -> Dict[str, Enemy]:
        """Create the enemy templates."""
        return {
            "zombie": Enemy(
                "Zombie", max_hp=30, attack=8, defense=2,
                exp_reward=20, gold_reward=10,
                description="A shambling undead creature with rotting flesh"
            ),
            "fast_zombie": Enemy(
                "Fast Zombie", max_hp=25, attack=12, defense=1,
                exp_reward=25, gold_reward=15,
                description="A sprinting zombie that moves with terrifying speed"
            ),
            "alien_scout": Enemy(
                "Alien Scout", max_hp=35, attack=10, defense=3,
                exp_reward=30, gold_reward=20,
                description="A small gray alien with large eyes and advanced technology"
            ),
            "alien_warrior": Enemy(
                "Alien Warrior", max_hp=50, attack=15, defense=5,
                exp_reward=40, gold_reward=30,
                description="A tall, armored alien wielding energy weapons"
            ),
            "blob_creature": Enemy(
                "Blob Creature", max_hp=40, attack=6, defense=8,
                exp_reward=25, gold_reward=15,
                description="A gelatinous mass that absorbs damage easily"
            ),
            "mutant_spider": Enemy(
                "Mutant Spider", max_hp=35, attack=13, defense=2,
                exp_reward=30, gold_reward=20,
                description="A giant spider mutated by radiation"
            ),
            "shadow_wraith": Enemy(
                "Shadow Wraith", max_hp=45, attack=14, defense=4,
                exp_reward=35, gold_reward=25,
                description="A dark entity that phases in and out of reality"
            ),
            "tentacle_horror": Enemy(
                "Tentacle Horror", max_hp=60, attack=16, defense=6,
                exp_reward=50, gold_reward=40,
                description="An otherworldly creature with writhing tentacles"
            ),
        }
    
    def create_items(self) -> List[Item]:
        """Create available items."""
        return [
            Item("Health Potion", "health", 30, "Restores 30 HP"),
            Item("Large Health Potion", "health", 50, "Restores 50 HP"),
            Item("Plasma Rifle", "weapon", 5, "An alien weapon that increases attack"),
            Item("Steel Sword", "weapon", 3, "A sharp blade for close combat"),
            Item("Kevlar Vest", "armor", 3, "Protective armor that increases defense"),
            Item("Alien Shield", "armor", 5, "Advanced alien technology for defense"),
        ]
    
    def copy_enemy(self, template: Enemy) -> Enemy:
        """Create a fresh copy of an enemy from a template."""
        return Enemy(
            name=template.name,
            max_hp=template.max_hp,
            attack=template.attack,
            defense=template.defense,
            exp_reward=template.exp_reward,
            gold_reward=template.gold_reward,
            description=template.description
        )
    
    def create_rooms(self):
        """Create the game rooms with enemies and items."""
        enemy_templates = self.create_enemies()
        available_items = self.create_items()
        
        self.rooms = [
            Room(
                "Abandoned Warehouse",
                "You enter a dark warehouse. Shelves are knocked over, and supplies are scattered everywhere.",
                enemy=self.copy_enemy(enemy_templates["zombie"]),
                items=[available_items[0]]
            ),
            Room(
                "City Streets",
                "The streets are eerily quiet. Abandoned cars line the road.",
                enemy=self.copy_enemy(enemy_templates["fast_zombie"]),
                items=[available_items[3]]
            ),
            Room(
                "Crashed UFO Site",
                "You find a crashed alien spacecraft. Strange symbols glow on its hull.",
                enemy=self.copy_enemy(enemy_templates["alien_scout"]),
                items=[available_items[2]]
            ),
            Room(
                "Underground Laboratory",
                "A secret lab with strange experiments. Something is moving in the shadows.",
                enemy=self.copy_enemy(enemy_templates["blob_creature"]),
                items=[available_items[1]]
            ),
            Room(
                "Contaminated Zone",
                "The area is covered in a strange mist. You hear clicking sounds.",
                enemy=self.copy_enemy(enemy_templates["mutant_spider"]),
                items=[available_items[4]]
            ),
            Room(
                "Dark Alley",
                "A narrow alley where shadows seem to move on their own.",
                enemy=self.copy_enemy(enemy_templates["shadow_wraith"]),
                items=[available_items[0]]
            ),
            Room(
                "Alien Command Post",
                "A fortified alien base with advanced technology.",
                enemy=self.copy_enemy(enemy_templates["alien_warrior"]),
                items=[available_items[5]]
            ),
            Room(
                "Dimensional Rift",
                "Reality itself seems to tear apart here. Something massive lurks within.",
                enemy=self.copy_enemy(enemy_templates["tentacle_horror"]),
                items=[available_items[1], available_items[2]]
            ),
        ]
    
    def start_game(self):
        """Initialize and start the game."""
        print("=" * 60)
        print("🧟 ZOMBIE & ALIEN INVASION RPG 👽")
        print("=" * 60)
        print("\nThe world has been overrun by zombies, aliens, and strange creatures!")
        print("You are humanity's last hope. Fight your way through dangerous locations")
        print("and survive against the otherworldly horrors!\n")
        
        name = input("Enter your character's name: ").strip()
        if not name:
            name = "Survivor"
        
        self.player = Player(name)
        self.create_rooms()
        
        print(f"\nWelcome, {self.player.name}! Your journey begins now...")
        self.player.show_stats()
        
        self.main_menu()
    
    def main_menu(self):
        """Display main menu and handle choices."""
        while self.game_running and self.player.is_alive:
            print("\n--- Main Menu ---")
            print("1. Explore new area")
            print("2. View stats")
            print("3. Check inventory")
            print("4. Rest (restore HP)")
            print("5. Quit game")
            
            choice = input("\nWhat would you like to do? ").strip()
            
            if choice == "1":
                self.explore()
            elif choice == "2":
                self.player.show_stats()
            elif choice == "3":
                self.show_and_use_inventory()
            elif choice == "4":
                self.rest()
            elif choice == "5":
                self.quit_game()
            else:
                print("Invalid choice. Please try again.")
    
    def explore(self):
        """Explore a new room."""
        available_rooms = [r for r in self.rooms if not r.cleared]
        
        if not available_rooms:
            self.victory()
            return
        
        self.current_room = random.choice(available_rooms)
        room = self.current_room
        
        print(f"\n{'='*60}")
        print(f"📍 {room.name}")
        print(f"{'='*60}")
        print(room.description)
        
        if room.enemy and room.enemy.is_alive:
            print(f"\n⚠️  A {room.enemy.name} appears!")
            print(f"   {room.enemy.description}")
            self.combat(room.enemy)
            
            if self.player.is_alive and not room.enemy.is_alive:
                room.cleared = True
                self.rooms_cleared += 1
                self.collect_room_items(room)
        
        if not self.player.is_alive:
            self.game_over()
    
    def combat(self, enemy: Enemy):
        """Handle combat with an enemy."""
        print(f"\n⚔️  Combat Started!")
        
        while enemy.is_alive and self.player.is_alive:
            print(f"\n{self.player.name}: {self.player.hp}/{self.player.max_hp} HP")
            print(f"{enemy.name}: {enemy.hp}/{enemy.max_hp} HP")
            print("\n1. Attack")
            print("2. Use item")
            print("3. Try to flee")
            
            choice = input("\nWhat will you do? ").strip()
            
            if choice == "1":
                # Player attacks
                damage = self.player.attack_target(enemy)
                print(f"\n💥 You attack {enemy.name} for {damage} damage!")
                
                if not enemy.is_alive:
                    print(f"\n✅ You defeated the {enemy.name}!")
                    self.player.gold += enemy.gold_reward
                    self.player.gain_experience(enemy.exp_reward)
                    print(f"Gained {enemy.exp_reward} EXP and {enemy.gold_reward} gold!")
                    break
                
                # Enemy attacks back
                damage = enemy.attack_target(self.player)
                print(f"💢 {enemy.name} attacks you for {damage} damage!")
                
            elif choice == "2":
                self.player.show_inventory()
                if self.player.inventory:
                    item_choice = input("\nEnter item number to use (or 0 to cancel): ").strip()
                    try:
                        item_idx = int(item_choice) - 1
                        if item_idx >= 0:
                            if self.player.use_item(item_idx):
                                # Enemy still gets to attack
                                damage = enemy.attack_target(self.player)
                                print(f"💢 {enemy.name} attacks you for {damage} damage!")
                    except (ValueError, IndexError):
                        print("Invalid item choice.")
                        
            elif choice == "3":
                if random.random() < 0.4:  # 40% chance to flee
                    print("\n🏃 You successfully fled from combat!")
                    return
                else:
                    print("\n❌ You failed to escape!")
                    damage = enemy.attack_target(self.player)
                    print(f"💢 {enemy.name} attacks you for {damage} damage!")
            else:
                print("Invalid choice!")
    
    def collect_room_items(self, room: Room):
        """Collect items from a cleared room."""
        if room.items:
            print(f"\n🎁 You found items in the room:")
            for item in room.items:
                print(f"   - {item}")
                if self.player.add_item(item):
                    print(f"     Added to inventory!")
                else:
                    print(f"     Inventory full! Item left behind.")
    
    def show_and_use_inventory(self):
        """Show inventory and allow using items."""
        self.player.show_inventory()
        if self.player.inventory:
            use = input("\nUse an item? (Enter number or 0 to cancel): ").strip()
            try:
                item_idx = int(use) - 1
                if item_idx >= 0:
                    self.player.use_item(item_idx)
            except (ValueError, IndexError):
                pass
    
    def rest(self):
        """Rest to restore HP."""
        heal_amount = self.player.max_hp // 3
        self.player.heal(heal_amount)
        print(f"\n💤 You rest and recover {heal_amount} HP.")
        print(f"Current HP: {self.player.hp}/{self.player.max_hp}")
    
    def victory(self):
        """Player has cleared all rooms."""
        print("\n" + "=" * 60)
        print("🎉 VICTORY! 🎉")
        print("=" * 60)
        print(f"\nCongratulations, {self.player.name}!")
        print("You have defeated all the enemies and saved humanity!")
        print(f"\nFinal Stats:")
        print(f"Level: {self.player.level}")
        print(f"Rooms Cleared: {self.rooms_cleared}")
        print(f"Gold Collected: {self.player.gold}")
        print("\nThank you for playing!")
        self.game_running = False
    
    def game_over(self):
        """Player has died."""
        print("\n" + "=" * 60)
        print("💀 GAME OVER 💀")
        print("=" * 60)
        print(f"\n{self.player.name} has fallen in battle...")
        print(f"You cleared {self.rooms_cleared} rooms before your defeat.")
        print("\nTry again to save humanity!")
        self.game_running = False
    
    def quit_game(self):
        """Quit the game."""
        print("\nThanks for playing! Goodbye!")
        self.game_running = False


def main():
    """Main entry point."""
    game = Game()
    game.start_game()


if __name__ == "__main__":
    main()
