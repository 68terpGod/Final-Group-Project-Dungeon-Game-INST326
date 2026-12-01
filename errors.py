"""Custom exception classes for dungeon gameplay and player actions."""


class InvalidMoveError(Exception):
    """Raised when a player tries to move in an unavailable direction.

    Primary author: Zachary Levin
    Claimed techniques: none

    Args:
        .

    Returns:
        None.
    """


class InvalidItemError(Exception):
    """Raised when an item is missing from inventory or cannot be used.

    Primary author: Zachary Levin
    Claimed techniques: none

    Args:
        

    Returns:
        None.
    """