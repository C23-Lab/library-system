"""Empirical timings used as evidence in the report. Run: python benchmark.py"""

import random
import time

from library.hash_table import HashTable
from library.sorting import bubble_sort, insertion_sort, merge_sort


def timed(function, *args):
    start = time.perf_counter()
    function(*args)
    return time.perf_counter() - start


def sorting_benchmark():
    print("Sorting random integers (seconds)")
    print(f"{'n':>8} {'bubble':>10} {'insertion':>10} {'merge':>10}")
    for n in (200, 1000, 3000):
        data = [random.randint(0, 10**9) for _ in range(n)]
        print(f"{n:>8} {timed(bubble_sort, data):>10.4f} "
              f"{timed(insertion_sort, data):>10.4f} {timed(merge_sort, data):>10.4f}")
    data = [random.randint(0, 10**9) for _ in range(200_000)]
    print(f"{200_000:>8} {'-':>10} {'-':>10} {timed(merge_sort, data):>10.4f}")


def lookup_benchmark():
    print("\n1,000 lookups by ISBN (seconds)")
    print(f"{'n books':>8} {'list scan':>10} {'hash table':>10}")
    for n in (1_000, 10_000, 100_000):
        keys = [str(978_000_000_000 + i) for i in range(n)]
        table = HashTable()
        for key in keys:
            table.put(key, key)
        targets = random.sample(keys, 1000)
        scan = timed(lambda: [t in keys for t in targets])
        hashed = timed(lambda: [table.get(t) for t in targets])
        print(f"{n:>8} {scan:>10.4f} {hashed:>10.4f}")


def million_benchmark():
    print("\n1,000,000 values (seconds)")
    data = [random.randint(0, 10**9) for _ in range(1_000_000)]
    print(f"merge sort, 1,000,000 integers: {timed(merge_sort, data):.2f}")
    table = HashTable()

    def fill():
        for value in data:
            table.put(value, value)

    print(f"hash table, 1,000,000 inserts:  {timed(fill):.2f}")


if __name__ == "__main__":
    sorting_benchmark()
    lookup_benchmark()
    million_benchmark()
