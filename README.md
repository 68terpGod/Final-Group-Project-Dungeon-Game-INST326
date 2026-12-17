# Dungeon Escape (INST326 - Group 18b)
A text-based, three floor dungeon escape game. You explore rooms on different floors,
searching for a key to reach the stairs before the countdown timer hits zero. Monsters
block your way, so you must fight them or try to sneak past. The final floor ends
with a boss by the name of The Hollow King.

Contribution record: [contributions.csv](contributions.csv)

-Project Summary-
Python and setup: Python 3.8 or newer (we ran it on Python 3.13). The game uses 
only the Python standard library. The only extra package is pytest, needed just 
to run the tests: pip install pytest. No other setup is needed, but floors.json 
and encounters.json must be in the folder you run the game from.

Launch Command:
python main.py

Walkthrough: The 21 commands in Manual test 2 take you through all three floors, 
defeat the boss and reach the winning ending with a score of 2675. In short: 
explore each floor, pick up its key, beat or avoid the monsters, then descend.

-Core Capabilities and How to See Them-
Three floors with rooms, keys, and locked stairs - Pick up the key in the floor 1 
guard room and descend into floor 2

Countdown timer for each floor - The Time value on the status line counts down and
running out loses a life and restarts the timer

Lives, win streak and score multiplier - Lives, Streak, and Score are on the status
line 

Monster encounters - Enter a room with a monster and type fight or sneak

Items - The sword adds plus two to rolls and the potion can be used by typing 
use potion

Final boss - Enter the floor 3 stairs room and fight The Hollow King, who needs
3 wounds and cannot be sneaked past

Adaptive encounter selection - Monsters get harder as your streak grows

Significant Original Algorithm: choose_encounter in director.py 
-The helper first sets a target difficulty: floor number x 2, plus 1 for a streak
of 3 or more, plus another 1 for a streak of 5 or more, minus 1 at one life left, 
minus 1 when under 25% of the floor time is left, kept between 1 and 8. 
-choose_encounter then takes the monsters allowed on the current floor (not bosses), 
removes those already used, and picks the one whose difficulty is closest to the target. 
-Ties go to the higher reward, then to the earlier monster in the list. 
-If every monster has been used, the used list is cleared. It never changes the player.

Algorithm Example: On floor 1 with streak 0, 3 lives and plenty of time, the target 
is 1 x 2 = 2. The floor 1 monsters have difficulty 1 (Giant Rat), 2 (Goblin), 3 (Drowned Sentry) 
and 4 (Cave Troll), so the Goblin appears. After a win, the target is still 2. The Giant Rat 
and Drowned Sentry are each 1 away, so the higher reward wins and the Drowned Sentry (150 vs 50) 
appears. On floor 3 with a streak of 3, the target is 3 x 2 + 1 = 7, so the Ash Wraith (7) appears.

-Files within the repository-
  
main.py: Starts the game, reads the commands typed by the player, and prints the status
line and results

game.py: Game class which runs the rules that connect the player, floors, timer, and
encounters

player.py: Player class that contains lives, score, win streak, inventory, and item use

dungeon.py: Room, Encounter, and Floor classes, including fights, sneaking, movement,
and floor validation

director.py: Picks which monster appears next based on the floor and player performance

timer.py: Timer class which is responsible for the per-floor countdown and low-time
warnings

data.py: Loads floors and encounters from the JSON files.

errors.py: Custom exceptions such as InvalidMoveError, InvalidItemError, and
InvalidFloorError

floors.json: The three floors including the rooms, exits, contents, time limits, 
and boss

encounters.json: The monsters including their difficulty, reward, alertness, and 
the floors they appear on

test_game.py: Automated tests for the dungeo, director, timer, loader, and game flow

test_player_error: Automated tests for Player class and the custom exceptions

contribution.csv: Who wrote which functions

README.md: Provides a synopsis of the game, files in repository, and tests of the game

-How to Run the Game-

From the repository folder, run the following:
python main.py

-How to Play-

Your goal is to get through all three floors alive. On each floor, you must find
the key, find the stairs room, and type descend to advance. On the final floor,
you must defeat the final boss to win.

The status line appears before each prompt and displays the timer, your lives,
streak, and score. 

Commands:

North, South, East, West - Move Through an exit

look - Describe the current room
 
map - Show how many rooms you have explored on the current floor

inventory - Show your items and whether you hold the floor key 

use (item) - Use an item, eg. use potion

fight - Fight the monster blocking your way

sneak - Try to sneak past the monster

descend - Go down the stairs, requires key

help - Lists the commands

quit - Leaves the game

Rooms and Items:

key - Needed to use stairs, picked up automatically, and a new one is needed each
floor

potion - Restores one life and can only be used when you lost a life

sword - Adds two to your fight and boss rolls while you carry it

smokebomb - Use it to prime it and your next sneak is guaranteed to succeed

treasure - Adds fifty points to your score when you enter a room

traps - Hidden and entering a room with one costs you a life

stairs - Lead to the next floor

Monster Actions:

Fight - The game rolls a number from 1 to 10 with a total above the monsters
difficulty winning the duel. You gain points to your score equal to its reward and
multiplied by your streak. A loss costs you a life

Sneak - The game rolls a number from 1 to 11 and if the roll is at least the
monsters level of alertness, you successfully excape. If not, the monster attacks
with an extra level of difficulty

Boss - Guards the third floor stairs and cannot be snuck past. Each fight round
that rolls a 6 or higher wounds him and he will fall after 3 wounds. A lower roll
costs a life. 

-Automated Tests-
Setup: pip install pytest, then run pytest from the repository folder.

test_load_floor one - floors.json loads floor 1 with 5 rooms and a 180 s limit

test_move_and_invalid_move - Moving through an exit works; moving into a wall raises 
InvalidMoveError and leaves the player where they were

test_sword_and_fight_rolls - A roll above the difficulty wins, and a sword adds to 
the roll.

test_boss_cannot_be_snuck_past - A boss catches the player even on the highest roll.

test_target_difficulty_rules - Each director rule, including the limits of 1 and 8.

test_choose_encounter_tie_break_and_reset - Closest-difficulty pick, reward tie-break, 
reset when all are used, player unchanged.

test_timer_with_fake_clock - remaining, expired and reset using a fake clock.

test_blocked_until_fight_then_points_and_streak - A monster blocks movement; winning 
gives points and a streak.

test_cannot_descend_without_key - The stairs stay locked until the player has a key

test_time_out_costs_a_life - An expired timer costs a life

test_parse_command - Typed text becomes the right command and argument

test_add_points_multipliers - Streak multipliers at streaks of zero, two, and four

test_lose_life_resets_steak - Losing a life resets the streak and lives do not go
below zero

test_use_item_potion_and_missing - A potion heals up to the maximum and a missing
item raises InvalidItemError

test_invalid_move_error_is_exception - InvalidMoveError can be raised and caught

-Manual Test 1: Invalid Input and Recovery-

Step 1 - Input: "Breakdance" - Result: "I don't understand that. Type help."

Step 2 - Input: "west" - Result: "You can't go west from here. Exits: east, north."
You then stay in the entrance hall

Step 3 - Input: "east" - Result: You enter the flooded corridor and a Goblin blocks
the way

Step 4 - Input: "fight" - Result: "You rolled 4 and defeated the Goblin! +100 points
 (streak 1)."

The first two steps show invalid inputs that change nothing. The remaining steps
show the game continuing normally

-Manual Test 2: Complete Gameplay Cycle-

Step 1 - Input:"east" - Result:"Flooded corridor. A Goblin blocks the way."
Step 2 - Input:"fight" - Result:"Rolled 8, defeated the Goblin. +100 points (streak 1)."
Step 3 - Input:"east" - Result:"Guard room. Pick up the floor KEY. A Drowned Sentry blocks the way."
Step 4 - Input:"fight" - Result:"Rolled 9, defeated the Drowned Sentry. +225 points (streak 2)."
Step 5 - Input:"north" - Result:"Stairwell. Pick up a smokebomb."
Step 6 - Input:"descend" - Result:"Floor 2 begins (140 s)."
Step 7 - Input:"south" - Result:"Burial chamber. Pick up a potion and a sword."
Step 8 - Input:"east" - Result:"Crypt entrance. Pick up the floor KEY. A Cave Troll blocks the way."
Step 9 - Input:"fight" - Result:"Rolled 8 (+2 sword), defeated the Cave Troll. +300 points (streak 3)."
Step 10 - Input:"north" - Result:"Stairs room. Treasure, +50 base points (score 700)."
Step 11 - Input:"descend" - Result:"Floor 3 begins (120 s)."
Step 12	- Input:"east" - Result:"Candle room. Treasure. An Ash Wraith blocks the way."
Step 13 - Input:"fight" - Result:"Rolled 8 (+2 sword), defeated the Ash Wraith. +700 points (streak 4)."
Step 14 - Input:"east" - Result:"Convergence room. Treasure and the floor KEY. A Minotaur blocks the way.
Step 15 - Input:"fight" - Result:"Rolled 9 (+2 sword), defeated the Minotaur. +600 points (streak 5)."
Step 16	- Input:"north" - Result:"The Hollow King rises to guard the stairs."
Step 17	- Input:"fight" - Result:"Rolled 10 (+2 sword), wound the boss. 2 more to go."
Step 18	- Input:"fight" - Result:"Rolled 4 (+2 sword), wound the boss. 1 more to go."
Step 19	- Input:"fight" - Result:"Rolled 3 (+2 sword). The boss hits back: lose a life, streak resets (lives 2)."
Step 20	- Input:"fight" - Result:"Rolled 9 (+2 sword), final blow. +500 points (streak 1). Score 2675."
Step 21	- Input:"descend" - Result:"Floor 3 cleared. You escape the dungeon (win)."

Final line: "Final score: 2675 | Best streak: 5."

-Known failures and limitations-

Known failures: none. All 15 automated tests pass when run with pytest.

Not covered by automated tests (checked only by playing the game): sneaking, the smoke bomb, 
the boss fight, moving to the next floor and winning, traps and treasure, the low-time warnings, 
Timer.set_remaining, and the error cases in Floor.validate and load_floors.

The timer only updates when you enter a command, so it does not count down while the game 
waits for input.

Several tests use fixed dice rolls (seed 4) and the data in floors.json and encounters.json. 
Changing those files can break them.

-Annotated Bibliography-
Python Software Foundation. The Python Standard Library: argparse, json, re, random, time, collections. 
https://docs.python.org/3/library/. Used for: Loading the floors and encounters
from JSON files with the json module and building the countdown timer with time.monotonic