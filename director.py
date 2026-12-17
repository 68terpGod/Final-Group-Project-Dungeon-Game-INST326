"""Chooses which encounter appears, based on player performance"""
def target_difficulty(floor_number, streak, lives, time_left, time_limit):
    """Computes the target difficulty from the proposal's rules.

    Primary Author: Connor Strafford 
    Claimed Techniques: None
    
    Starts at floor_number * 2, adds 1 for a streak of 3 or more and another 1
    for 5 or more, subtracts 1 at one life left and 1 when under 25% of the
    time is left, then keeps the result between 1 and 8.

    Args:
        floor_number (int): The current floor (1, 2 or 3).
        streak (int): The player's current win streak.
        lives (int): The player's lives left.
        time_left (int): Seconds left on the floor timer.
        time_limit (int): The floor's full time limit in seconds.

    Returns:
        int: The target difficulty, from 1 to 8.
    """
    target = floor_number * 2
    target += 1 if streak >= 3 else 0
    target += 1 if streak >= 5 else 0
    target -= 1 if lives == 1 else 0
    target -= 1 if time_left < 0.25 * time_limit else 0
    return max(1, min(8, target))

def choose_encounter(floor_number, player, time_left, time_limit, encounters, used):
    """Picks the unused, non-boss encounter allowed on this floor whose difficulty
    is closest to the target. Ties: higher reward first, then earlier in the list.
    Does not change the player. Clears `used` if every encounter has been used.

    Primary Author: Connor Stafford 
    Claimed Techniques: 9
            
    Args:
        floor_number: 1, 2 or 3
        player: the Player (only lives and streak are read)
        time_left, time_limit: seconds
        encounters: list of Encounter objects
        used: set of encounter names already used (updated with the pick)

    Returns:
        Encounter, or None if no encounter can appear on this floor
    """
    allowed = [(i, e) for i, e in enumerate(encounters)
               if floor_number in e.floors and not e.is_boss]
    if not allowed:
        return None
    unused = [(i, e) for i, e in allowed if e.name not in used]
    if not unused:
        used.clear()
        unused = allowed

    target = target_difficulty(floor_number, player.streak, player.lives,
                               time_left, time_limit)
    ranked = sorted(unused, key=lambda pair: (abs(pair[1].difficulty - target),
                                              -pair[1].reward, pair[0]))
    choice = ranked[0][1]
    used.add(choice.name)
    return choice