"""FIFO queue built on a singly linked list with head and tail pointers.

enqueue and dequeue are both O(1). Used for book reservation waiting lists.
"""


class _Node:
    __slots__ = ("value", "next")

    def __init__(self, value):
        self.value = value
        self.next = None


class LinkedQueue:
    def __init__(self):
        self._head = None
        self._tail = None
        self._size = 0

    def __len__(self):
        return self._size

    def is_empty(self):
        return self._size == 0

    def enqueue(self, value):
        node = _Node(value)
        if self._tail is None:
            self._head = self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def dequeue(self):
        if self._head is None:
            raise IndexError("dequeue from an empty queue")
        node = self._head
        self._head = node.next
        if self._head is None:
            self._tail = None
        self._size -= 1
        return node.value

    def peek(self):
        if self._head is None:
            raise IndexError("peek from an empty queue")
        return self._head.value

    def contains(self, value):
        """O(n) membership check (queues are short in practice)."""
        node = self._head
        while node is not None:
            if node.value == value:
                return True
            node = node.next
        return False

    def to_list(self):
        result = []
        node = self._head
        while node is not None:
            result.append(node.value)
            node = node.next
        return result
