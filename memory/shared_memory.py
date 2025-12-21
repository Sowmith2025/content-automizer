# memory/shared_memory.py
# Shared state between agents

class SharedMemory:
    """
    Manages shared state between agents.
    """
    def __init__(self):
        self.data = {}

    def get(self, key):
        return self.data.get(key)

    def set(self, key, value):
        self.data[key] = value
