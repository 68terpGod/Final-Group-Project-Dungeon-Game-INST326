def target_difficulty(floor_number, streak, lives, time_left, time_limit):
    """Computes the target difficulty (1-8) from the proposal's rules."""
    target = floor_number * 2
    target += 1 if streak >= 3 else 0
    target += 1 if streak >= 5 else 0
    target -= 1 if lives == 1 else 0
    target -= 1 if time_left < 0.25 * time_limit else 0
    return max(1, min(8, target))