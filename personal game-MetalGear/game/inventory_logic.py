class Inventory:
    def __init__(self, cap=8):
        self.cap = cap
        self.items = []

    def add_item(self, name):
        if len(self.items) < self.cap:
            self.items.append(name)
            return True
        return False

    def clear(self):
        self.items = []
