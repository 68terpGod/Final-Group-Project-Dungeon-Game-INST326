"""A countdown timer with one time low-time warnings"""
import time

WARNING_LEVELS = (30, 10)

class Timer:
    """A countdown clock that can warn once at each low-time threshold"""
    def __init__(self, limit, clock = time.monotonic, warn_at = WARNING_LEVELS):
        """
        Starts a countdown. 
        
        Primary Author: Gianfranco Liendo
        Claimed techniques: 2
        
        Args: 
            limit(int): Seconds the countdown starts with 
            clock(callable): function that returns the time in seconds
            warn_at(tuple of int): seconds left at which warning() reports once
        
        Returns:
            Nothing
        """
        self.limit = limit
        self.warn_at = tuple(warn_at)
        self.clock = clock
        self.start_time = clock()
        self._mark_passed_levels()
        
    def remaining(self):
        """
        returns the seconds left on the countdown
        
        Primary Author: Gianfranco Liendo
        Claimed Techniques: None
        
        Args:
            None
        
        Returns: 
            int: a positive int representing time left
        """
        return max(0, int(self.limit - (self.clock() - self.start_time)))
    
    def expired(self):
        """
        checks if the time is up
        
        Primary Author: Gianfranco Liendo
        Claimed Techniques: None
        
        Args: 
            None
            
        Returns:
            bool: True if no time is left, false otherwise
        """
        return self.remaining() == 0

    def reset(self, seconds = None):
        """
        restarts the countdown, optionally has a new time limit for new floors
        
        Primary Author: Gianfranco Liendo
        Claimed Techniques: None
        
        Args: 
            seconds (int or None): New time limit in seconds
            
        Returns: 
            None
        """
        if seconds is not None:
            self.limit = seconds
        self.start_time = self.clock()
        self._mark_passed_levels()
        
    def _mark_passed_levels(self):
        """
        Records warning thresholds that have already been reached
        
        Primary Author: Gianfranco Liendo
        Claimed Techniques: None
                
        Side Effects:
            Stores every treshold at or above the remaining time in self.warned
        """
        
        remaining = self.remaining()
        self.warned = {level for level in self.warn_at if remaining <= level}

    def warning(self):
        """
        Checks whether a new warning threshold has been crossed

        Primary Author: Gianfranco Liendo
        Claimed Techniques: None
        
        Returns:
            remaining (float): Remaining time in seconds if at least one new
            threshold has been crossed
        """
        
        remaining = self.remaining()
        crossed = [level for level in self.warn_at
                   if remaining <= level and level not in self.warned]
        if not crossed:
            return None
        self.warned.update(crossed)
        return remaining

    def set_remaining(self, seconds):
        """
        Set the timer so that a given number of seconds are left
        
        Primary Author: Speedjay Navarro
        Claimed Techniques: None
        
        Args:
            seconds (float): Time remaining in seconds between 0 and self.limit
            inclusive
            
        Raises:
            ValueError: Raised if seconds is less than 0 or greater than
            self.limit
        """
        
        if not 0 <= seconds <= self.limit:
            raise ValueError(f"seconds must be between 0 and {self.limit}")
        self.start_time = self.clock() - (self.limit - seconds)
        self._mark_passed_levels()