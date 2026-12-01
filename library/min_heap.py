"""Array-based binary min-heap (priority queue).

push and pop are O(log n); peek is O(1). Used to find the loans with the
earliest due date without scanning every loan.
"""


class MinHeap:
    def __init__(self):
        self._data = []
        self._counter = 0  # tie-breaker so equal priorities pop in FIFO order

    def __len__(self):
        return len(self._data)

    def is_empty(self):
        return not self._data

    def push(self, priority, item):
        self._data.append((priority, self._counter, item))
        self._counter += 1
        self._sift_up(len(self._data) - 1)

    def peek(self):
        """Return (priority, item) of the smallest entry without removing it."""
        if not self._data:
            raise IndexError("peek from an empty heap")
        priority, _, item = self._data[0]
        return priority, item

    def pop(self):
        """Remove and return (priority, item) of the smallest entry."""
        if not self._data:
            raise IndexError("pop from an empty heap")
        top = self._data[0]
        last = self._data.pop()
        if self._data:
            self._data[0] = last
            self._sift_down(0)
        return top[0], top[2]

    def _sift_up(self, index):
        while index > 0:
            parent = (index - 1) // 2
            if self._data[index][:2] < self._data[parent][:2]:
                self._data[index], self._data[parent] = self._data[parent], self._data[index]
                index = parent
            else:
                break

    def _sift_down(self, index):
        size = len(self._data)
        while True:
            smallest = index
            for child in (2 * index + 1, 2 * index + 2):
                if child < size and self._data[child][:2] < self._data[smallest][:2]:
                    smallest = child
            if smallest == index:
                break
            self._data[index], self._data[smallest] = self._data[smallest], self._data[index]
            index = smallest
