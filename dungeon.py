import random
import string 
from errors import InvalidMoveErrors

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
        """Initializes the floor class. The floor class will be used to represent
        one of the three levels integrated into the game.
        
        Args:
            number: int representing which floor this instance represents (1, 2, 3)
            name: (str) name of the floor, such as "The Drowned Vaults"
            rooms: a dictionary of the (room direction: room id)
            start_room: (str) the ID of the room in which the player arrives
            time_limit: (int) time limit for the floor (180, 150, 120)
            boss: (Bool) An encounter only found on floor 3
        """
        self.number = number
        self.name = name
        self.rooms = rooms
        self.start_room = start_room
        self.time_limit = time_limit
        self.boss = boss
    
    def get_room(self, room_id):
        """returns the room with the inputted ID if it is in self.rooms for this floor
        
        Args:
            room_id: (str) the ID for the room that the user is searching for
            
        Returns: The key of the room with the matching id, represented by direction (north, south, east, west)
        """
        if room_id not in self.rooms:
            raise KeyError(
                f"Floor {self.number} has no room with the ID '{room_id}'. "
                f"Check the exits in floors.json"
                )
        return self.rooms[room_id]
                
    
    def move(self, player, direction):
        """Checks that the room the player is currently in has an exit in that direction
        
        Args: 
            player: instance of the player class that the user is playing on.
            direction: (str) The direction the user wants to move (north, south, east, west)
        
        Returns: 
            Room: the room that the player moved into
            
        Raises:
            InvalidMoveError: An error still to be coded in error.py. Raises if the current room has 
            no exit in that direction. The player's position will not change.
        """
        direction = direction.strip().lower()
        current = self.get_room(player.current_room)
        if direction not in current.exits:
            available = ", ".join(current.exits) or "none"
            raise InvalidMoveError(
                f"You cann't go {direction} from here. Exits: {available}."
            )
        new_room = self.get_room(current.exits[direction])
        player.current_room = new_room.room_id
        new_room.visited = True
        return new_room
    
    def can_descend(self, player):
        """Checks if the player is standing in the stairs room with the key to the next floor.
        
        Args: 
            Player: instance of the player class
            
        Returns: 
            A boolean that represents if the player is able to move to the next floor
        """
        current = self.get_room(player.current_room)
        if current.contents != "stairs":
            return False
        if not player.has_key:
            return False
        if self.boss is not None and not self.boss_defeated:
            return False
        return True  
    
    def rooms_explored(self):
        """Used by the end screen and the map command. Shows the user how many rooms they have visited
        on this floor.
        
        Returns:
            tuple: represents how many rooms they have visited compared to how many rooms there are. Ex. (5, 8)
        """
        visited = sum( 1 for room in self.rooms.values() if room.visited)
        total = len(self.rooms)
        return (visited, total)