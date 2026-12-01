"""Sorting and searching algorithms written from scratch.

All sort functions return a NEW sorted list and never change the input.
An optional `key` function works like the key argument of sorted().
"""


def _identity(value):
    return value


def bubble_sort(items, key=None):
    """O(n^2) average/worst, O(n) best (already sorted). Stable, in place."""
    key = key or _identity
    data = list(items)
    length = len(data)
    for end in range(length - 1, 0, -1):
        swapped = False
        for j in range(end):
            if key(data[j]) > key(data[j + 1]):
                data[j], data[j + 1] = data[j + 1], data[j]
                swapped = True
        if not swapped:  # early exit gives the O(n) best case
            break
    return data


def insertion_sort(items, key=None):
    """O(n^2) average/worst, O(n) best. Stable, fast for tiny/nearly sorted data."""
    key = key or _identity
    data = list(items)
    for i in range(1, len(data)):
        current = data[i]
        current_key = key(current)
        j = i - 1
        while j >= 0 and key(data[j]) > current_key:
            data[j + 1] = data[j]
            j -= 1
        data[j + 1] = current
    return data


def merge_sort(items, key=None):
    """O(n log n) in best, average and worst case. Stable, O(n) extra space."""
    key = key or _identity
    # Compute each key once ("decorate"), sort the pairs, then strip the keys.
    pairs = [(key(item), item) for item in items]
    return [item for _, item in _merge_sort_pairs(pairs)]


def _merge_sort_pairs(pairs):
    if len(pairs) <= 1:
        return pairs
    middle = len(pairs) // 2
    left = _merge_sort_pairs(pairs[:middle])
    right = _merge_sort_pairs(pairs[middle:])
    return _merge(left, right)


def _merge(left, right):
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        # Only move from `right` when strictly smaller -> keeps the sort stable.
        if right[j][0] < left[i][0]:
            merged.append(right[j])
            j += 1
        else:
            merged.append(left[i])
            i += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def lower_bound(sorted_items, target, key=None):
    """Index of the first element whose key is >= target. O(log n)."""
    key = key or _identity
    low, high = 0, len(sorted_items)
    while low < high:
        middle = (low + high) // 2
        if key(sorted_items[middle]) < target:
            low = middle + 1
        else:
            high = middle
    return low


def binary_search(sorted_items, target, key=None):
    """Index of target in a sorted list, or -1. O(log n) worst, O(1) best."""
    key = key or _identity
    index = lower_bound(sorted_items, target, key)
    if index < len(sorted_items) and key(sorted_items[index]) == target:
        return index
    return -1
