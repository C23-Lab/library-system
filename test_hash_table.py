import random
import unittest

from library.hash_table import HashTable


class TestHashTable(unittest.TestCase):
    def test_empty_table(self):
        table = HashTable()
        self.assertEqual(len(table), 0)
        self.assertIsNone(table.get("missing"))
        self.assertFalse(table.remove("missing"))
        self.assertEqual(list(table.items()), [])

    def test_put_get_update_remove(self):
        table = HashTable()
        table.put("a", 1)
        table.put("a", 2)
        self.assertEqual(table.get("a"), 2)
        self.assertEqual(len(table), 1)
        self.assertTrue(table.remove("a"))
        self.assertNotIn("a", table)

    def test_zero_and_falsy_values_are_stored(self):
        table = HashTable()
        table.put(0, 0)
        table.put("zero", 0)
        table.put("empty", "")
        self.assertIn(0, table)
        self.assertEqual(table[0], 0)
        self.assertEqual(table["empty"], "")

    def test_none_key_rejected(self):
        with self.assertRaises(TypeError):
            HashTable().put(None, 1)

    def test_unsupported_key_type_rejected(self):
        with self.assertRaises(TypeError):
            HashTable().put(3.5, 1)

    def test_missing_key_raises_with_brackets(self):
        with self.assertRaises(KeyError):
            HashTable()["nope"]

    def test_keys_larger_than_64_bits(self):
        table = HashTable()
        big = 2 ** 200 + 12345
        table.put(big, "huge")
        table.put(big + 1, "huge+1")
        self.assertEqual(table[big], "huge")
        self.assertEqual(table[big + 1], "huge+1")

    def test_collisions_are_resolved(self):
        table = HashTable(initial_capacity=1, max_load_factor=1000)  # force one bucket
        for i in range(50):
            table.put(i, i * 2)
        self.assertEqual(table.longest_chain(), 50)
        self.assertTrue(all(table[i] == i * 2 for i in range(50)))
        self.assertTrue(table.remove(25))
        self.assertEqual(len(table), 49)

    def test_resize_keeps_all_entries(self):
        table = HashTable(initial_capacity=2)
        for i in range(1000):
            table.put(f"key{i}", i)
        self.assertGreater(table.capacity, 2)
        self.assertLessEqual(table.load_factor, 0.75)
        self.assertTrue(all(table[f"key{i}"] == i for i in range(1000)))

    def test_invalid_constructor_arguments(self):
        with self.assertRaises(ValueError):
            HashTable(initial_capacity=0)
        with self.assertRaises(ValueError):
            HashTable(max_load_factor=0)

    def test_one_million_values(self):
        table = HashTable()
        for i in range(1_000_000):
            table.put(i, i)
        self.assertEqual(len(table), 1_000_000)
        for i in random.sample(range(1_000_000), 1000):
            self.assertEqual(table.get(i), i)


if __name__ == "__main__":
    unittest.main()
