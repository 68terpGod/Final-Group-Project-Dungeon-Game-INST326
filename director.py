def target_difficulty(floor_number, streak, lives, time_left, time_limit):
    """Computes the target difficulty (1-8) from the proposal's rules."""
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