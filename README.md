# University Library System (COM5013 CW1)

Library catalogue, loans, returns, reservations and overdue tracking, built on
hand-written data structures (no built-in dict/heapq/bisect used for the core logic).

| Feature | Structure / algorithm | Cost |
|---|---|---|
| Find book/member/loan by ID | Hash table, separate chaining | O(1) average |
| Title-prefix search | Merge-sorted index + binary search | O(log n + k) |
| Sorted catalogue | Merge sort | O(n log n) |
| Overdue loans | Min-heap on due date | O(k log n) |
| Reservations | Linked-list FIFO queue | O(1) |

## Run
    python main.py             # scripted demo
    python benchmark.py        # timings for the report
    python -m unittest discover -v   # 47 tests

## Layout
    library/hash_table.py, sorting.py, min_heap.py, linked_queue.py
    library/library_system.py  (Library class), models.py, exceptions.py
    tests/                     (unit tests incl. empty, zero/None, 1,000,000 values, >64-bit ints)
