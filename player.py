"""Player state, scoring, streak multipliers, and inventory actions."""

from errors import InvalidItemError

MAX_LIVES = 3
POTION_HEAL_AMOUNT = 1

class Player:
    """Represents the player character in the three-floor dungeon.

    Primary author: Zachary Levin
    Claimed techniques: 1; 14

    Args:
        current_room: Starting room identifier for the player.
        lives: Starting number of lives.
        score: Starting score total.
        streak: Starting consecutive win streak.
        best_streak: Highest win streak achieved.
        inventory: Optional initial list of item names.
        has_key: Whether the player currently holds the floor key.

    Returns:
        None.
    """
    
    def __init__(self,
        current_room,
        lives=MAX_LIVES,
        score=0,
        streak=0,
        best_streak=0,
        inventory=None,
        has_key=False):
        """Initialize the player's starting stats, inventory, and position.

        Primary author: Zachary Levin
        Claimed techniques: none

        Args:
            current_room (str): Room ID where the player begins.
            lives (int): Initial life count (default is 3).
            score (int): Initial score (default is 0).
            streak (int): Initial win streak (default is 0).
            best_streak (int): Initial best streak (default is 0).
            inventory (list[str] or None): Optional starting items.
            has_key (bool): Whether the player starts with a key.

        Returns:
            None.
        """
        self.lives = lives
        self.score = score
        self.streak = streak
        self.best_streak = best_streak
        self.inventory = list(inventory) if inventory is not None else []
        self.current_room = current_room
        self.has_key = has_key
        self.smoke_active = False
        
    @property
    def sword(self):
        """Returns whether the player currently carries a sword
            
        Primary Author: Zachary Levin
        Claimed techniques: 1
        
        Args:
            None.

        Returns:
            bool: True if 'sword' is in inventory, otherwise False.
        """
        return "sword" in self.inventory
    
    def __str__(self):
        """Return a readable summary of the player's current state.
        
        Primary author: Zachary Levin
        Claimed techniques: 14

        Args:
            None.

        Returns:
            str: Formatted string summarizing player state.
        """
        return (
            f"Player(room={self.current_room!r}, lives={self.lives}, "
            f"score={self.score}, streak={self.streak}, has_key={self.has_key})"
        )
        
    def lose_life(self):
        """Lose one life and reset the active streak to zero.

        Primary author: Zachary Levin
        Claimed techniques: none

        Args:
            None.

        Returns:
            int: Updated number of lives remaining.
        """
        if self.lives > 0:
            self.lives -= 1
        self.streak = 0
        return self.lives
    
    def record_win(self):
        """
        Add one to the win streak and update best_streak.
        
        Primary Author: Gianfranco Liendo
        Claimed Techniques: None
                
        Returns: 
            int: the updated version of the streak (self.streak + 1)
        """
        self.streak += 1
        self.best_streak = max(self.streak, self.best_streak)
        return self.streak
    
    def add_points(self, base):
        """Apply the streak multiplier to base points and update total score.

        Primary author: Zachary Levin
        Claimed techniques: none

        Args:
            base (int or float): Base point value before streak multiplier.

        Returns:
            int: Updated total score after adding earned points.
        """
        if self.streak >= 4:
            multiplier = 2.0
        elif self.streak >= 2:
            multiplier = 1.5
        else:
            multiplier = 1.0

        self.score += int(round(base * multiplier))
        return self.score
    
    
    def use_item(self, name):
        """Use an item from inventory if present and apply its effect.

        Primary author: Zachary Levin
        Claimed techniques: 8

        Args:
            name (str): Name of the item the player wants to use.

        Returns:
            str: Message describing the result of using the item.
        """
        target = name.strip().lower()
        found_index = next(
            (i for i, item in enumerate(self.inventory) if item.lower() == target),
            None,
        )
        if found_index is None:
            raise InvalidItemError(f"Item '{name}' is not in inventory.")
        
        item = self.inventory[found_index]
        if item.lower() not in ("potion", "smokebomb"):
            raise InvalidItemError(
                f"The {item} can't be used.It works while you carry it."
            )
        self. inventory.pop(found_index)
        
        item = self.inventory.pop(found_index)
        if item.lower() == "potion":
            if self.lives >= MAX_LIVES:
                self.inventory.append(item)
                raise InvalidItemError("Already at full lives; potion was not used.")
            self.lives = min(MAX_LIVES, self.lives + POTION_HEAL_AMOUNT)
            return f"Used {item}. Lives: {self.lives}/{MAX_LIVES}."
        if item.lower() == "smokebomb":
            if self.smoke_active:
                self.inventory.append(item)
                raise InvalidItemError("A smokebomb is already primed; it was not used.")
            self.smoke_active = True
            return "You prime the smoke bomb. Your next sneak will succeed."
        return f"Used {item}."