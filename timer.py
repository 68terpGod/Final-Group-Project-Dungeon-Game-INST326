import time

WARNING_LEVELS = (30, 10)

class Timer:
    
    def __init__(self, limit, clock = time.monotonic, warn_at = WARNING_LEVELS):
        """
        Starts a countdown. 
        
        Args: 
            limit(int): 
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
        
        Args:
            None
        
        Returns: 
            int: a positive int representing time left
        """
        return max(0, int(self.limit - (self.clock() - self.start_time)))
    
    def expired(self):
        """
        checks if the time is up
        
        Args: 
            None
            
        Returns:
            bool: True if no time is left, false otherwise
        """
        return self.remaining() == 0

    def reset(self, seconds = None):
        """
        restarts the countdown, optionally has a new time limit for new floors
        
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
        remaining = self.remaining()
        self.warned = {level for level in self.warn_at if remaining <= level}

    def warning(self):
        remaining = self.remaining()
        crossed = [level for level in self.warn_at
                   if remaining <= level and level not in self.warned]
        if not crossed:
            return None
        self.warned.update(crossed)
        return remaining

    def set_remaining(self, seconds):
        if not 0 <= seconds <= self.limit:
            raise ValueError(f"seconds must be between 0 and {self.limit}")
        self.start_time = self.clock() - (self.limit - seconds)
        self._mark_passed_levels()