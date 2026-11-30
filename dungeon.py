import random
import string 

class Room:
    def __init__(self, room_id, description, exits, contents, encounter_slot):
        """Initializing the room class
        Args:
            room_id: the name of the room, represented by an String, unique to each room. Ex. "SL_Pe"
            description: A string designed to describe the room to the player. Ex. "You enter a dark, damp room with eery sounds to the right"
            exits: A dictionary that has the direction of the room as the key and the room number as the item. Ex. {"north": "f1_r2"}
            contents: a list of items that the room has for the player to find. Ex. ['key', 'trap', 'treasure', 'stairs'] or None
            encounter_slot: Boolean which is either true or false depending on the chance a monster appears
            visited: Boolean describing if the room has been entered yet. Default is false
        """
        self.room_id = room_id
        self.description = description
        self.exits = exits
        self.contents = contents
        self.encounter_slot = encounter_slot
        self.visited = False
    
    def describe(self):
        """Decribes the room to the player when they enter it
        
        Returns:
            a String with the decription, any visible contents of the room, and the number of exits and which direction they are in
        """
        description_choices = ["The Drowned Vaults: Flooded halls where something knocks behind a sealed door.", "The Bone Orchard: A cavern of bone trees that whisper your name.", "The Clockwork Undercroft: A brass maze whose walls shift every hour.", "The Hollow Throne: A dwarven hall where every torch bends toward an empty throne.", "The Fungal Deep: Giant glowing mushrooms with spores that cause hallucinations.", "The Frozen Oubliette: An ice prison whose frozen inmates watch you pass.", "The Library of Ash: Burned books guarded by ghostly librarians who demand silence.", "The Sunken Cathedral: A buried temple full of kneeling statues that weren't there before.", "The Gullet: The acid-slick stomach of a sleeping beast.", "The Mirror Labyrinth: Silver halls where reflections sometimes move on their own."]
        description_choice = random.choice(description_choices)
        exits = list(self.exits.keys())
        return f"{description_choice} Contents: {self.contents}, Exits: {exits}."
    
    def take_contents(self):
        pass
        
class Encounter:
    def __init__(self, name, difficulty, reward, alertness, floors, is_boss):
        """Initializes the encounter class. An instance of this class is a monster that the player could face
        
        Args:
            Name: the name of the monster. Ex. "Golbin", "Minotaur"
            Difficulty: An int from 1-8. Higher numbers are harder to beat
            Reward: The points for winning, not including the streak multiplier
            Alertness: a number from 1-10. Higher numbers are harder to sneak past
            floors: a list of floors the monster can appear on. Ex [2, 3]
            is_boss: True only for the boss of the third level.
        """
        self.name = name
        self.difficulty = difficulty
        self.reward = reward
        self.alertness = alertness
        self.floors = floors
        self.is_boss = is_boss
        
    def resolve_fight(self, Player, roll = None):
        """rolls a number from 1-10. Adds 1 if the player has a sword in their inventory
           The player wins if the total is greater than the difficulty. 
           
           Args: the player instance that is in the dungeon
           
           Return: 
                A string: "win" or "lose". This methods doesn't change anything with the player. 
        """
        strength = random.randint(1, 10)
        if Player.sword:
            strength += 1
        if self.difficulty > strength:
            return "win"
        else: return "lose"
        
    def resolve_sneak(self, Player, roll = None):
        """Virtually rolls a number 1-11. If the number rolled is higher than alertness,
        then the player will sneak by the monster and avoid a fight. Bosses can't be snuck 
        past and will return "caught" if the player tries to sneak by
        
        Args:
            Player: an instance of the Player class that the user is controlling
           
        Returns: 
            A string "escaped" or "caught" depending on the success of the roll. 
            If caught, the game starts a fight with +1 difficulty
        """
        sneak = random.randint(1, 11)
        if self.alertness > sneak:
            return "caught"
        else: return "escaped"

class Floor:
    def __init(self, number, name, rooms, start_room, time_limit, boss):
        pass
    
    def get_room(self, room_id):
        pass
    
    def move(self, player, direction):
        pass
    
    def can_descend(self, player):
        pass
    
    def rooms_explored(self):
        pass