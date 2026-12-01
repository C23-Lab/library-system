import random
import unittest

from library.sorting import (binary_search, bubble_sort, insertion_sort,
                             lower_bound, merge_sort)

ALGORITHMS = (bubble_sort, insertion_sort, merge_sort)


class TestSorting(unittest.TestCase):
    def test_empty_and_single(self):
        for sort in ALGORITHMS:
            self.assertEqual(sort([]), [])
            self.assertEqual(sort([7]), [7])

    def test_all_zero_values(self):
        for sort in ALGORITHMS:
            self.assertEqual(sort([0] * 20), [0] * 20)

    def test_sorted_reversed_and_duplicates(self):
        for sort in ALGORITHMS:
            self.assertEqual(sort([1, 2, 3]), [1, 2, 3])
            self.assertEqual(sort([3, 2, 1]), [1, 2, 3])
            self.assertEqual(sort([2, 1, 2, 1]), [1, 1, 2, 2])

    def test_does_not_modify_input(self):
        original = [3, 1, 2]
        for sort in ALGORITHMS:
            sort(original)
        self.assertEqual(original, [3, 1, 2])

    def test_values_larger_than_64_bits(self):
        data = [2 ** 100, -(2 ** 90), 0, 2 ** 64, 2 ** 64 - 1]
        for sort in ALGORITHMS:
            self.assertEqual(sort(data), sorted(data))

    def test_matches_python_sorted_on_random_data(self):
        data = [random.randint(-1000, 1000) for _ in range(500)]
        for sort in ALGORITHMS:
            self.assertEqual(sort(data), sorted(data))

    def test_key_function_and_stability(self):
        data = [("b", 1), ("a", 1), ("c", 0)]
        for sort in ALGORITHMS:
            self.assertEqual(sort(data, key=lambda p: p[1]),
                             [("c", 0), ("b", 1), ("a", 1)])

    def test_merge_sort_one_million_values(self):
        data = [random.randint(0, 10 ** 9) for _ in range(1_000_000)]
        result = merge_sort(data)
        self.assertEqual(result[0], min(data))
        self.assertEqual(result[-1], max(data))
        self.assertTrue(all(result[i] <= result[i + 1] for i in range(0, 999_999, 997)))

    def test_binary_search(self):
        data = [1, 3, 5, 7, 9]
        self.assertEqual(binary_search(data, 7), 3)
        self.assertEqual(binary_search(data, 1), 0)
        self.assertEqual(binary_search(data, 9), 4)
        self.assertEqual(binary_search(data, 4), -1)
        self.assertEqual(binary_search([], 4), -1)

    def test_lower_bound(self):
        self.assertEqual(lower_bound([1, 3, 5], 4), 2)
        self.assertEqual(lower_bound([1, 3, 5], 0), 0)
        self.assertEqual(lower_bound([1, 3, 5], 9), 3)


if __name__ == "__main__":
    unittest.main()
