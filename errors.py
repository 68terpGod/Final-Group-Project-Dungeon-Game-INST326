
class InvalidMoveError(Exception):
    """Raised when a player tries to move in an unavailable direction.

    Primary author: Zachary Levin
    Claimed techniques: none

    Args:
        message (str): Explains why the move failed, e.g. "You can't go north from here. Exits: east."

    Returns:
        None.
    """


class InvalidItemError(Exception):
    """Raised when an item is missing from inventory or cannot be used.

    Primary author: Zachary Levin
    Claimed techniques: none

    Args:
        message (str): Explains what went wrong, e.g. "Item 'potion' is not in inventory."
    
    Returns:
        None.
    """

class InvalidFloorError(Exception):
    """Raised when a floor in floor.json is unplayable (unreachable rooms, no key, no way to finish).

    Primary Author: Matthew De Leon
    Claimed Techniques: None
    
    Args:
        message (str): Lists everything wrong with the floor.

    Returns:
        None.
    """