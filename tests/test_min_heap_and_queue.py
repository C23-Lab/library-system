import random
import unittest

from library.linked_queue import LinkedQueue
from library.min_heap import MinHeap


class TestMinHeap(unittest.TestCase):
    def test_empty_heap(self):
        heap = MinHeap()
        self.assertTrue(heap.is_empty())
        with self.assertRaises(IndexError):
            heap.pop()
        with self.assertRaises(IndexError):
            heap.peek()

    def test_pops_in_priority_order(self):
        heap = MinHeap()
        values = [random.randint(0, 100) for _ in range(200)]
        for v in values:
            heap.push(v, v)
        popped = [heap.pop()[0] for _ in range(len(values))]
        self.assertEqual(popped, sorted(values))

    def test_equal_priorities_are_first_in_first_out(self):
        heap = MinHeap()
        for name in "abc":
            heap.push(1, name)
        self.assertEqual([heap.pop()[1] for _ in range(3)], ["a", "b", "c"])

    def test_priorities_larger_than_64_bits(self):
        heap = MinHeap()
        heap.push(2 ** 100, "big")
        heap.push(0, "zero")
        self.assertEqual(heap.pop()[1], "zero")
        self.assertEqual(heap.pop()[1], "big")


class TestLinkedQueue(unittest.TestCase):
    def test_empty_queue(self):
        queue = LinkedQueue()
        self.assertTrue(queue.is_empty())
        with self.assertRaises(IndexError):
            queue.dequeue()
        with self.assertRaises(IndexError):
            queue.peek()

    def test_fifo_order(self):
        queue = LinkedQueue()
        for i in range(5):
            queue.enqueue(i)
        self.assertEqual(queue.peek(), 0)
        self.assertEqual([queue.dequeue() for _ in range(5)], [0, 1, 2, 3, 4])

    def test_reusable_after_emptying(self):
        queue = LinkedQueue()
        queue.enqueue("x")
        queue.dequeue()
        queue.enqueue("y")
        self.assertEqual(queue.to_list(), ["y"])
        self.assertTrue(queue.contains("y"))
        self.assertFalse(queue.contains("x"))


if __name__ == "__main__":
    unittest.main()
