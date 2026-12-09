import time


class Timer:
    
    def __init__(self, limit, clock = time.monotonic):
        """
        Starts a countdown. 
        
        Args: 
            limit(int): 
            clock(callable): function that returns the time in seconds
        
        Returns:
            Nothing
        """
        self.limit = limit
        self.clock = clock
        self.start_time = clock()
        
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