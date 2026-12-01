

class Player:
    def __init__(self, lives, score, streak, best_streak, inventory, 
                 current_room, has_key):
        self.lives = lives
        self.score = score
        self.streak = streak
        self.best_streak = best_streak
        self.inventory = inventory
        self.current_room = current_room
        self.has_key = has_key
        
    def lose_life(self):
        pass

    def add_points(self, base):
        pass

    def use_item(self, name):
        pass