"""Command line entry point: parse input and runs the game loop"""
import argparse
import random
import re

from data import load_encounters, load_floors
from game import Game
from player import Player

MOVE_RE = re.compile(r"^(?:go\s+)?(north|south|east|west|n|s|e|w|up|down|left|right)$")
USE_RE = re.compile(r"^use\s+(\w+)$")
ALIASES = {"n": "north", "s": "south", "e": "east", "w": "west",
           "up": "north", "down": "south", "left": "west", "right": "east",
           "i": "inventory", "l": "look", "q": "quit"}
WORDS = {"look", "map", "inventory", "fight", "sneak", "descend", "quit", "help"}


def parse_command(text):
    """Turns typed text into a command and its argument.

    Args:
        text (str): What the player typed.

    Returns:
        tuple[str, str or None]: The command and its argument, such as
        ("north", None) or ("use", "potion"). Unknown input gives ("unknown", None).
    """
    text = text.strip().lower()
    match = MOVE_RE.match(text)
    if match:
        word = match.group(1)
        return ALIASES.get(word, word), None
    match = USE_RE.match(text)
    if match:
        return "use", match.group(1)
    text = ALIASES.get(text, text)
    return (text, None) if text in WORDS else ("unknown", None)


def display_status(game):
    """Prints the status line: floor, time left, lives, streak and score.

    Args:
        game (Game): The game in progress.

    Returns:
        None.
    """
    p = game.player
    print(f"[Floor {game.floor.number} | Time {game.timer.remaining():>3}s | "
          f"Lives {p.lives} | Streak {p.streak} | Score {p.score}]")


def run(seed=None):
    """Runs the input loop until a win, game over or quit.

    Args:
        seed (int or None): Seed for the dice. The same seed gives the same rolls.

    Returns:
        None.
    """
    encounters = load_encounters()
    floors = load_floors(encounters=encounters)
    game = Game(Player(floors[0].start_room), floors, encounters,
                rng=random.Random(seed))
    print("\n".join(game.start()))
    while not game.over:
        display_status(game)
        try:
            text = input("> ")
        except EOFError:
            break
        print("\n".join(game.handle_command(*parse_command(text))))
    print(f"Final score: {game.player.score} | Best streak: {game.player.best_streak}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Dungeon escape game")
    parser.add_argument("--seed", type=int, help="fixed seed for a repeatable demo")
    run(parser.parse_args().seed)