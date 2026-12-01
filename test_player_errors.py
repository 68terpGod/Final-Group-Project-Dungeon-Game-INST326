"""Automated tests for Player and custom exceptions."""

import pytest

from errors import InvalidItemError, InvalidMoveError
from player import Player


def test_add_points_multipliers():
    """Test streak multipliers at 0, 2, and 4.

    Args:
        None.

    Returns:
        None.
    """
    player = Player(current_room="r1", streak=0)
    assert player.add_points(100) == 100

    player.streak = 2
    assert player.add_points(100) == 250

    player.streak = 4
    assert player.add_points(100) == 450


def test_lose_life_resets_streak():
    """Test losing a life reduces lives and resets streak without going below 0.

    Args:
        None.

    Returns:
        None.
    """
    player = Player(current_room="r1", lives=1, streak=4, best_streak=4)
    assert player.lose_life() == 0
    assert player.streak == 0
    assert player.best_streak == 4
    assert player.lose_life() == 0


def test_use_item_potion_and_missing():
    """Test using a potion heals up to max lives and missing items raise InvalidItemError.

    Args:
        None.

    Returns:
        None.
    """
    player = Player(current_room="r1", lives=2, inventory=["potion"])
    player.use_item("potion")
    assert player.lives == 3
    assert player.inventory == []

    with pytest.raises(InvalidItemError):
        player.use_item("potion")


def test_invalid_move_error_is_exception():
    """Test InvalidMoveError can be raised and caught as an Exception.

    Args:
        None.

    Returns:
        None.
    """
    with pytest.raises(InvalidMoveError):
        raise InvalidMoveError("No exit north.")