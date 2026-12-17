"""Game rules: connects the player, floors, timer and encounter director."""

import random
import time

import director
from errors import InvalidItemError, InvalidMoveError
from timer import Timer

BOSS_HEALTH = 3
BOSS_HIT_ROLL = 6
DIRECTIONS = {"north", "south", "east", "west"}


class Game:
    """Runs the rules that connect the player, floors, timer and encounter"""
    def __init__(self, player, floors, encounters, rng=None, clock=time.monotonic):
        """Sets up a new game on floor 1.
        Primary Author: Gianfranco Liendo
        Claimed Techniques: None
        Args:
            player (Player): The player.
            floors (list[Floor]): The floors, from data.load_floors().
            encounters (list[Encounter]): All encounters, from data.load_encounters().
            rng (random.Random or None): Used for every roll. Pass a seeded one
                for a repeatable demo.
            clock (callable): Time function for the Timer. Tests pass a fake clock.

        Returns:
            None.
        """
        self.player = player
        self.floors = floors
        self.encounters = encounters
        self.used_encounters = set()
        self.rng = rng or random.Random()
        self.current_floor = 0
        self.timer = Timer(self.floor.time_limit, clock)
        self.pending = None
        self.boss_health = 0 
        self.over = False
        self.won = False
        self.player.current_room = self.floor.start_room
        self.floor.get_room(self.floor.start_room).visited = True

    @property
    def floor(self):
        """The floor the player is on.
        Primary Author: Gianfranco Liendo
        Claimed Techniques: None
        Args:
            None.

        Returns:
            Floor: The current floor.
        """
        return self.floors[self.current_floor]

    def start(self):
        """Builds the messages shown when a floor starts.
        Primary Author: Matthew De Leon
        Claimed Techniques: None
        Args:
            None.

        Returns:
            list[str]: The floor banner and the start room's description.
        """
        return [f"=== Floor {self.floor.number}: {self.floor.name} "
                f"({self.floor.time_limit}s) ===",
                self.floor.get_room(self.player.current_room).describe()]

    def check_time(self):
        """If the floor timer ran out, takes a life and restarts the timer.
        Primary Author: Speedjay Navarro
        Claimed Techniques: None
        Args:
            None.

        Returns:
            list[str]: A "TIME'S UP" message, or an empty list if time is left.
        """
        if self.timer.expired():
            self.player.lose_life()
            self.timer.reset()
            return ["TIME'S UP! You lose a life and the timer restarts."]
        left = self.timer.warning()
        if left is None:
            return []
        return [f"WARNING: only {left} seconds left on this floor!"]

    def handle_command(self, command, arg=None):
        """Runs one parsed command after checking the timer.

        Args:
            command (str): The command from main.parse_command(), e.g. "north" or "fight".
            arg (str or None): The command's argument, e.g. "potion" for "use".

        Returns:
            list[str]: The messages to print.
        """
        messages = self.check_time()
        if self.player.lives > 0:
            messages += self._dispatch(command, arg)
        if self.player.lives <= 0:
            self.over = True
            messages.append("You have no lives left. GAME OVER.")
        return messages

    def _dispatch(self, command, arg):
        """Runs the method that matches the command.

        Args:
            command (str): The parsed command.
            arg (str or None): The command's argument.

        Returns:
            list[str]: The messages to print.
        """
        if command == "quit":
            self.over = True
            return ["You give up and flee the dungeon."]
        
        if command == "help":
            return ["Commands: north/south/east/west, look, map, inventory, "
                    "use <item>, fight, sneak, descend, quit"]
        
        if command == "look":
            return [self.floor.get_room(self.player.current_room).describe()]
        
        if command == "map":
            visited, total = self.floor.rooms_explored()
            return [f"Floor {self.floor.number}: explored {visited}/{total} rooms."]
        
        if command == "inventory":
            items = ", ".join(self.player.inventory) or "empty"
            key = "yes" if self.player.has_key else "no"
            return [f"Inventory: {items}. Key: {key}."]
        
        if command == "use":
            try:
                return [self.player.use_item(arg or "")]
            except InvalidItemError as error:
                return [str(error)]
            
        if command == "unknown":
            return ["I don't understand that. Type help."]
        
        if command in ("fight", "sneak"):
            if self.pending is None:
                return ["There is nothing here to " + command + "."]
            if command == "fight":
                self.player.smoke_active = False
                return self.fight()
            return self.sneak()
        
        if self.pending is not None:
            return [f"The {self.pending.name} blocks your way! Type fight or sneak."]
        
        if command in DIRECTIONS:
            try:
                room = self.floor.move(self.player, command)
            except InvalidMoveError as error:
                return [str(error)]
            return self.enter_room(room)
        if command == "descend":
            return self.descend()
        return ["I don't understand that. Type help."]

    def enter_room(self, room):
        """Describes the room, applies its contents and may start an encounter.

        Args:
            room (Room): The room the player just entered.

        Returns:
            list[str]: The room description and what happened there.
        """
        messages = [room.describe()]
        messages += room.take_contents(self.player)
        boss = self.floor.boss
        if (boss is not None and not self.floor.boss_defeated
                and "stairs" in room.contents and self.player.lives > 0):
            self.pending = boss
            self.boss_health = BOSS_HEALTH
            messages.append(f"{boss.name} rises to guard the stairs! He must be wounded "
                            f"{BOSS_HEALTH} times to fall, and you cannot sneak past him. "
                            f"Type fight.")
            return messages
        if room.encounter_slot and self.player.lives > 0:
            room.encounter_slot = False
            monster = director.choose_encounter(
                self.floor.number, self.player, self.timer.remaining(),
                self.floor.time_limit, self.encounters, self.used_encounters)
            if monster is not None:
                self.pending = monster
                messages.append(f"A {monster.name} (difficulty {monster.difficulty}, "
                                f"alertness {monster.alertness}, "
                                f"reward {monster.reward}) blocks the way! "
                                f"Type fight or sneak.")
        return messages
    
    def _roll_text(self, roll):
        """Words for a fight roll, showing the sword's bonus if the player has one.

        Args:
            roll (int): The die roll, 1-10, before the sword's bonus.

        Returns:
            str: "You rolled 7", or "You rolled 7 (+2 sword)" with a sword.
        """
        return f"You rolled {roll}" + (" (+2 sword)" if self.player.sword else "")

    def fight(self, extra_difficulty=0):
        """Resolves a fight with the pending monster and updates the player.

        Args:
            extra_difficulty (int): Added to the monster's difficulty
                (1 after a failed sneak).

        Returns:
            list[str]: The result of the fight.
        """
        if self.pending.is_boss:
            return self.boss_round()
        monster, self.pending = self.pending, None
        roll = self.rng.randint(1, 10)
        result = monster.resolve_fight(self.player, roll, extra_difficulty)
        if result == "win":
            self.player.record_win()
            before = self.player.score
            self.player.add_points(monster.reward)
            return [f"{self._roll_text(roll)} and defeated the {monster.name}! "
                    f"+{self.player.score - before} points "
                    f"(streak {self.player.streak})."]
        self.player.lose_life()
        return [f"{self._roll_text(roll)} and lost to the {monster.name}. "
                f"You lose a life and your streak resets."]

    def boss_round(self):
        """Fights one round against the pending boss.
        Primary Author: Speedjay Navarro
        Claimed Techniques: 1;3;11
        Rolls a die from 1-10 and adds 2 if the player has a sword.
        A total of BOSS_HIT_ROLL or more wounds the boss; a lower total costs
        the player a life and resets their streak. The boss falls after
        BOSS_HEALTH wounds, which marks the floor's boss as defeated, awards his
        reward points and unlocks the stairs.

        Args:
            None.

        Returns:
            list[str]: What happened this round: a wound, a lost life, or the
            final blow.
        """

        boss = self.pending
        raw = self.rng.randint(1, 10)
        bonus = 2 if self.player.sword else 0
        rolled = self._roll_text(raw)
        if raw + bonus < BOSS_HIT_ROLL:
            self.player.lose_life()
            needed = f"{self.boss_health} more wound" + ("" if self.boss_health == 1 else "s")
            return [(f"{rolled}. {boss.name} hits you back! You lose a life and your "
                    f"streak resets. ({needed} needed)")]
        self.boss_health -= 1
        if self.boss_health > 0:
            return [(f"{rolled} and wound {boss.name}! "
                    f"{self.boss_health} more to go.")]
        self.pending = None
        self.floor.boss_defeated = True
        self.player.record_win()
        before = self.player.score
        self.player.add_points(boss.reward)
        ending = ("Type descend to leave the dungeon once and for all." if self.player.has_key
                  else "You still need this floor's key.")
        return [(f"{rolled} and land the final blow! {boss.name} falls. "
                f"+{self.player.score - before} points (streak {self.player.streak}). "
                f"The stairs are no longer guarded. {ending}")]
    
    def sneak(self):
        """Tries to sneak past the pending monster; a failed sneak starts a harder fight.

        Args:
            None.

        Returns:
            list[str]: The result of the sneak, plus the fight if caught.
        """
        if self.pending.is_boss:
            return [f"There is no sneaking past {self.pending.name}. Type fight."]
        if self.player.smoke_active:
            self.player.smoke_active = False
            name, self.pending = self.pending.name, None
            return [f"The smoke bomb fills the air and you slip past the {name}. " + "Safe, but no points."]
        roll = self.rng.randint(1, 11)
        if self.pending.resolve_sneak(self.player, roll) == "escaped":
            name, self.pending = self.pending.name, None
            return [f"You rolled {roll} and slipped past the {name}. "
                    f"Safe, but no points."]
        return ([f"You rolled {roll}. The {self.pending.name} spots you! "
                 f"It attacks (+1 difficulty)."] + self.fight(extra_difficulty=1))

    def descend(self):
        """Goes down the stairs if the player is allowed to.

        Args:
            None.

        Returns:
            list[str]: Why the player can't descend, or the next floor's messages.
        """
        room = self.floor.get_room(self.player.current_room)
        if "stairs" not in room.contents:
            return ["There are no stairs here."]
        if not self.floor.can_descend(self.player):
            return ["The stairwell gate is locked. You need this floor's key."]
        return self.next_floor()

    def next_floor(self):
        """Moves to the next floor and restarts the timer, or wins the game.

        Args:
            None.

        Returns:
            list[str]: The next floor's opening messages, or the win message.
        """
        if self.current_floor + 1 >= len(self.floors):
            self.won = True
            self.over = True
            return [f"Floor {self.floor.number} cleared! That was the last floor loaded, so you escape the dungeon."]
        self.current_floor += 1
        self.player.has_key = False
        self.player.current_room = self.floor.start_room
        self.floor.get_room(self.floor.start_room).visited = True
        self.timer.reset(self.floor.time_limit)
        return self.start()