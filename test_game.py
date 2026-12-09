"""Tests for the dungeon, director, timer, loader and game flow."""

import random

import pytest

import director
from data import load_encounters, load_floors
from dungeon import Encounter
from errors import InvalidMoveError
from game import Game
from main import parse_command
from player import Player
from timer import Timer


class FakeClock:
    """A clock the tests can move forward by hand instead of waiting."""

    def __init__(self):
        """Starts the fake clock at 0 seconds.

        Args:
            None.

        Returns:
            None.
        """
        self.now = 0.0

    def __call__(self):
        """Returns the fake current time.

        Args:
            None.

        Returns:
            float: The time in seconds, as set by the test.
        """
        return self.now


def new_game(seed=4, clock=None):
    """Builds a game on floor 1 for a test.

    Args:
        seed (int): Seed for the dice.
        clock (FakeClock or None): Clock for the timer. None makes a new FakeClock.

    Returns:
        Game: A new game with the player in the entrance.
    """
    encounters = load_encounters()
    floors = load_floors(encounters=encounters)
    return Game(Player("F1_R1"), floors, encounters, rng=random.Random(seed),
                clock=clock or FakeClock())


def test_load_floor_one():
    """Test floor.json loads floor 1 with 5 rooms and a 180 s limit.

    Args:
        None.

    Returns:
        None.
    """
    floors = load_floors()
    assert floors[0].number == 1
    assert floors[0].time_limit == 180
    assert len(floors[0].rooms) == 5


def test_move_and_invalid_move():
    """Test moving through an exit works and moving into a wall raises InvalidMoveError.

    Args:
        None.

    Returns:
        None.
    """
    game = new_game()
    game.floor.move(game.player, "east")
    assert game.player.current_room == "F1_R2"
    with pytest.raises(InvalidMoveError):
        game.floor.move(game.player, "north")
    assert game.player.current_room == "F1_R2"


def test_sword_and_fight_rolls():
    """Test a roll above the difficulty wins and a sword adds 1.

    Args:
        None.

    Returns:
        None.
    """
    goblin = Encounter("Goblin", 2, 100, 5, [1], False)
    player = Player("r1")
    assert goblin.resolve_fight(player, roll=3) == "win"
    assert goblin.resolve_fight(player, roll=2) == "lose"
    player.inventory.append("sword")
    assert player.sword
    assert goblin.resolve_fight(player, roll=2) == "win"


def test_boss_cannot_be_snuck_past():
    """Test a boss catches the player even on the highest roll.

    Args:
        None.

    Returns:
        None.
    """
    boss = Encounter("King", 8, 500, 10, [3], True)
    assert boss.resolve_sneak(Player("r1"), roll=11) == "caught"


def test_target_difficulty_rules():
    """Test each director rule, including the limits of 1 and 8.

    Args:
        None.

    Returns:
        None.
    """
    assert director.target_difficulty(1, 0, 3, 180, 180) == 2
    assert director.target_difficulty(2, 5, 3, 150, 150) == 6
    assert director.target_difficulty(1, 0, 1, 10, 180) == 1   # clamped at 1
    assert director.target_difficulty(3, 5, 3, 120, 120) == 8   # clamped at 8


def test_choose_encounter_tie_break_and_reset():
    """Test the closest pick, the reward tie-break, the reset, and that the player is unchanged.

    Args:
        None.

    Returns:
        None.
    """
    encounters = load_encounters()
    player = Player("r1")
    used = set()
    first = director.choose_encounter(1, player, 180, 180, encounters, used)
    assert first.name == "Goblin"                   # difficulty 2 = target
    second = director.choose_encounter(1, player, 180, 180, encounters, used)
    assert second.name == "Drowned Sentry"          # tie with Giant Rat, higher reward wins
    assert player.streak == 0 and player.lives == 3  # player unchanged
    for _ in range(2):
        director.choose_encounter(1, player, 180, 180, encounters, used)
    again = director.choose_encounter(1, player, 180, 180, encounters, used)
    assert again.name == "Goblin"                   # all used -> list reset


def test_timer_with_fake_clock():
    """Test remaining, expired and reset without real waiting.

    Args:
        None.

    Returns:
        None.
    """
    clock = FakeClock()
    timer = Timer(180, clock)
    clock.now = 100
    assert timer.remaining() == 80 and not timer.expired()
    clock.now = 181
    assert timer.expired()
    timer.reset(150)
    assert timer.remaining() == 150


def test_blocked_until_fight_then_points_and_streak():
    """Test a monster blocks movement and a win gives points and a streak.

    Args:
        None.

    Returns:
        None.
    """
    game = new_game(seed=4)
    game.handle_command("east")
    assert game.pending.name == "Goblin"
    assert "blocks your way" in game.handle_command("north")[0]
    game.handle_command("fight")      # seed 4 rolls 4 -> win
    assert game.player.streak == 1 and game.player.score == 100


def test_cannot_descend_without_key():
    """Test the stairs stay locked until the player has the key.

    Args:
        None.

    Returns:
        None.
    """
    game = new_game()
    game.player.current_room = "F1_R5"
    assert "locked" in game.descend()[0]
    game.player.has_key = True
    assert game.floor.can_descend(game.player)


def test_time_out_costs_a_life():
    """Test an expired timer costs one life on the next command.

    Args:
        None.

    Returns:
        None.
    """
    clock = FakeClock()
    game = new_game(clock=clock)
    clock.now = 200
    messages = game.handle_command("look")
    assert "TIME'S UP" in messages[0]
    assert game.player.lives == 2


def test_parse_command():
    """Test typed commands parse into (command, argument) pairs.

    Args:
        None.

    Returns:
        None.
    """
    assert parse_command("go North") == ("north", None)
    assert parse_command("up") == ("north", None)
    assert parse_command("use potion") == ("use", "potion")
    assert parse_command("dance") == ("unknown", None)