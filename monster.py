"""Monster that the player must defeat by typing its text"""

class Monster:
    
    def __init__(self, text, encounter=None):
        if not isinstance(self,str) or not text.strip():
            raise ValueError("Monster text cannot be empty")
        self.text = text.strip
        self.encounter = encounter
        
    @property
    def name(self):
        if self.encounter:
            return self.encounter.name 
        else:
            return self.text
    
    @property
    def difficulty(self):
        if self.encounter:
            return self.encounter.difficulty
        else:
            return None
        
    def is_defeated_by(self, typed, ignore_case=False):
        