"""Hash table using separate chaining (linked list per bucket).

Average case: put/get/remove are O(1). Worst case (all keys collide): O(n).
The table doubles in size when the load factor passes the limit, so the
cost of a resize is spread over many inserts (amortised O(1) per insert).
"""

_MODULUS = (1 << 61) - 1  # a Mersenne prime, keeps hash values bounded
_BASE = 131


class _Node:
    """One entry in a bucket's chain."""

    __slots__ = ("key", "value", "next")

    def __init__(self, key, value, next_node=None):
        self.key = key
        self.value = value
        self.next = next_node


class HashTable:
    """Map from str/int keys to values, using separate chaining."""

    def __init__(self, initial_capacity=8, max_load_factor=0.75):
        if not isinstance(initial_capacity, int) or initial_capacity < 1:
            raise ValueError("initial_capacity must be a positive integer")
        if max_load_factor <= 0:
            raise ValueError("max_load_factor must be positive")
        self._buckets = [None] * initial_capacity
        self._size = 0
        self._max_load_factor = max_load_factor

    # ---- hashing -------------------------------------------------
    @staticmethod
    def _hash(key):
        """Turn a str or int key into a non-negative integer."""
        if key is None:
            raise TypeError("None cannot be used as a key")
        if isinstance(key, int):
            # Python ints are arbitrary size, so values over 64 bits work.
            return abs(key) % _MODULUS
        if isinstance(key, str):
            hash_value = 0
            for character in key:
                hash_value = (hash_value * _BASE + ord(character)) % _MODULUS
            return hash_value
        raise TypeError("keys must be str or int")

    def _index(self, key):
        return self._hash(key) % len(self._buckets)

    # ---- core operations -----------------------------------------
    def put(self, key, value):
        """Insert or update a key."""
        index = self._index(key)
        node = self._buckets[index]
        while node is not None:
            if node.key == key:
                node.value = value
                return
            node = node.next
        self._buckets[index] = _Node(key, value, self._buckets[index])
        self._size += 1
        if self._size / len(self._buckets) > self._max_load_factor:
            self._resize(len(self._buckets) * 2)

    def get(self, key, default=None):
        """Return the value for key, or default if it is missing."""
        node = self._buckets[self._index(key)]
        while node is not None:
            if node.key == key:
                return node.value
            node = node.next
        return default

    def remove(self, key):
        """Delete a key. Returns True if it existed, otherwise False."""
        index = self._index(key)
        node = self._buckets[index]
        previous = None
        while node is not None:
            if node.key == key:
                if previous is None:
                    self._buckets[index] = node.next
                else:
                    previous.next = node.next
                self._size -= 1
                return True
            previous = node
            node = node.next
        return False

    def _resize(self, new_capacity):
        old_buckets = self._buckets
        self._buckets = [None] * new_capacity
        for node in old_buckets:
            while node is not None:
                following = node.next
                index = self._hash(node.key) % new_capacity
                node.next = self._buckets[index]
                self._buckets[index] = node
                node = following

    # ---- helpers -------------------------------------------------
    def __contains__(self, key):
        sentinel = object()
        return self.get(key, sentinel) is not sentinel

    def __getitem__(self, key):
        sentinel = object()
        value = self.get(key, sentinel)
        if value is sentinel:
            raise KeyError(key)
        return value

    def __setitem__(self, key, value):
        self.put(key, value)

    def __len__(self):
        return self._size

    def items(self):
        """Yield (key, value) pairs in no particular order."""
        for node in self._buckets:
            while node is not None:
                yield node.key, node.value
                node = node.next

    def keys(self):
        for key, _ in self.items():
            yield key

    def values(self):
        for _, value in self.items():
            yield value

    @property
    def capacity(self):
        return len(self._buckets)

    @property
    def load_factor(self):
        return self._size / len(self._buckets)

    def longest_chain(self):
        """Length of the longest bucket chain (shows collision quality)."""
        longest = 0
        for node in self._buckets:
            length = 0
            while node is not None:
                length += 1
                node = node.next
            longest = max(longest, length)
        return longest
