"""Rooms, encounters, and floors that make up the dungeon"""
import random
from collections import deque
from errors import InvalidFloorError, InvalidMoveError

class Room:
    """A single room on a floor, with exits, items, and a possible encounter"""
    def __init__(self, room_id, description, exits, contents, encounter_slot):
        """Initializing the room class
        Primary Author: Gianfranco Liendo
        Claimed Techniques: None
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
        self.contents = list(contents) if contents else []
        self.encounter_slot = encounter_slot
        self.visited = False
    
    def describe(self):
        """Describes the room to the player when they enter it.
        Primary Author: Matthew De Leon
        Claimed Techniques: None
        Returns:
            a string with the description, the visible contents and the exits
        """
        visible = [item for item in self.contents if item != "trap"]
        contents = ", ".join(visible) if visible else "nothing"
        exits = ", ".join(self.exits) if self.exits else "none"
        return f"{self.description}\n  You see: {contents}\n  Exits: {exits}"
    
    def take_contents(self, player):
        """Applies the room's contents to the player and removes picked-up items.
        Primary Author: Matthew De Leon 
        Claimed Techniques: None
        key -> player.has_key, potion/sword -> inventory, treasure -> 50 points,
        trap -> lose a life (a trap only fires once). Stairs stay in the room.

        Args:
            player: the Player who entered the room

        Returns:
            list[str]: one message per thing that happened
        """
        messages = []
        remaining = []
        for item in self.contents:
            if item == "key":
                player.has_key = True
                messages.append("You pick up the floor KEY.")
            elif item in ("potion", "sword", "smokebomb"):
                player.inventory.append(item)
                messages.append(f"You pick up a {item}.")
            elif item == "treasure":
                player.add_points(50)
                messages.append("You find treasure! +50 base points.")
            elif item == "trap":
                player.lose_life()
                messages.append("A TRAP springs! You lose a life.")
            else:
                remaining.append(item)
        self.contents = remaining
        return messages
        
class Encounter:
    """A monster the player can fight or try to sneak past"""
    def __init__(self, name, difficulty, reward, alertness, floors, is_boss):
        """Initializes the encounter class. An instance of this class is a monster that the player could face
        Primary Author: Speedjay Leon
        Claimed Techniques: None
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
        
    def resolve_fight(self, player, roll=None, extra_difficulty=0):
        """Rolls a number from 1-10 and adds 2 if the player has a sword.
        The player wins if the total is greater than the difficulty.
        Primary Author: Matthew De Leon
        Claimed Techniques: None
        Args:
            player: the Player in the dungeon
            roll: optional fixed roll (used by tests and seeded games)
            extra_difficulty: added to difficulty, e.g. +1 after a failed sneak

        Returns:
            A string: "win" or "lose". This method doesn't change the player.
        """
        strength = roll if roll is not None else random.randint(1, 10)
        if player.sword:
            strength += 2
        return "win" if strength > self.difficulty + extra_difficulty else "lose"
        
    def resolve_sneak(self, player, roll=None):
        """Rolls a number 1-11. If the roll is at least the monster's alertness,
        the player sneaks past. Bosses can't be snuck past.
        Primary Author: Speedjay Navarro
        Claimed Techniques: None
        Args:
            player: the Player in the dungeon
            roll: optional fixed roll (used by tests and seeded games)

        Returns:
            A string "escaped" or "caught". If caught, the game starts a fight with +1 difficulty
        """
        if self.is_boss:
            return "caught"
        sneak = roll if roll is not None else random.randint(1, 11)
        return "caught" if self.alertness > sneak else "escaped"

class Floor:
    """One level of the dungeon: Its rooms, time limit and optional boss"""
    def __init__(self, number, name, rooms, start_room, time_limit, boss):
        """Initializes the floor class. The floor class will be used to represent
        one of the three levels integrated into the game.
        Primary Author: Gianfranco Liendo
        Claimed Techniques: None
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
        self.boss_defeated = False
    
    def get_room(self, room_id):
        """returns the room with the inputted ID if it is in self.rooms for this floor
        Primary Author: Connor Stafford
        Claimed Techniques: None
        Args:
            room_id: (str) the ID for the room that the user is searching for
            
        Returns: The key of the room with the matching id, represented by direction (north, south, east, west)
        """
        if room_id not in self.rooms:
            raise KeyError(
                f"Floor {self.number} has no room with the ID '{room_id}'. "
                f"Check the exits in floor.json"
                )
        return self.rooms[room_id]
                
    
    def move(self, player, direction):
        """Checks that the room the player is currently in has an exit in that direction
        Primary Author: Speedjay Navarro
        Claimed Techniques: None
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
                f"You can't go {direction} from here. Exits: {available}."
            )
        new_room = self.get_room(current.exits[direction])
        player.current_room = new_room.room_id
        new_room.visited = True
        return new_room
    
    def can_descend(self, player):
        """Checks if the player is standing in the stairs room with the key to the next floor.
        
        Primary Author: Speedjay Navarro 
        Claimed Techniques: None
        
        Args: 
            Player: instance of the player class
            
        Returns: 
            A boolean that represents if the player is able to move to the next floor
        """
        current = self.get_room(player.current_room)
        if "stairs" not in current.contents:
            return False
        if not player.has_key:
            return False
        if self.boss is not None and not self.boss_defeated:
            return False
        return True  
    
    def rooms_explored(self):
        """Used by the end screen and the map command. Shows the user how many rooms they have visited
        on this floor.
        
        Primary Author: Speedjay Navarro
        Claimed Techniques: None
        
        Returns:
            tuple: represents how many rooms they have visited compared to how many rooms there are. Ex. (5, 8)
        """
        visited = sum( 1 for room in self.rooms.values() if room.visited)
        total = len(self.rooms)
        return (visited, total)

    def validate(self, has_boss=None):
        """Checks that this floor can actually be played and finished.
        Primary Author: Speedjay Navarro
        Claimed Techniques: 2;3;7
        Walks the room exits from the start room, then checks that
        every room can be reached, some room holds a key, the floor can be left
        (stairs, or a boss on the final floor), and any boss is marked is_boss.
        Every problem found is reported together.

        Args:
            has_boss (bool or None): True if floor.json names a boss for this floor.
                None means "go by self.boss".

        Returns:
            None.

        Raises:
            InvalidFloorError: If the floor has any problem. The message lists them all.
        """
        if has_boss is None:
            has_boss = self.boss is not None
        if self.start_room not in self.rooms:
            raise InvalidFloorError(
                f"Floor {self.number}: start room '{self.start_room}' does not exist.")

        reachable = {self.start_room}
        queue = deque([self.start_room])
        while queue:
            for target in self.rooms[queue.popleft()].exits.values():
                if target in self.rooms and target not in reachable:
                    reachable.add(target)
                    queue.append(target)

        problems = []
        unreachable = sorted(set(self.rooms) - reachable)
        if unreachable:
            problems.append(f"cannot reach {', '.join(unreachable)} from {self.start_room}")
        if not any("key" in room.contents for room in self.rooms.values()):
            problems.append("no room contains a key")
        if not has_boss and not any("stairs" in room.contents for room in self.rooms.values()):
            problems.append("no stairs, and no boss to end the floor instead")
        if self.boss is not None and not self.boss.is_boss:
            problems.append(f"'{self.boss.name}' is the floor's boss but is not marked is_boss")

        if problems:
            raise InvalidFloorError(
                f"Floor {self.number} ({self.name}) is not playable: " + "; ".join(problems) + ".")