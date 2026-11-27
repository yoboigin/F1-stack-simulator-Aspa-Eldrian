class Queue:
    """A first-in, first-out collection; index zero is the front."""

    def __init__(self, items=None):
        self.items = list(items) if items is not None else []

    def enqueue(self, value):
        self.items.append(value)

    def dequeue(self):
        return self.items.pop(0) if not self.is_empty() else None

    def peek(self):
        return self.items[0] if not self.is_empty() else None

    def is_empty(self):
        return not self.items

    def size(self):
        return len(self.items)

    def clear(self):
        self.items.clear()
