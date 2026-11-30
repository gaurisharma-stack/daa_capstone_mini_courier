"""Phase 2a - Sorting algorithms used to prioritise parcels.

Merge sort is the algorithm used by the planner: O(n log n) in the best,
average AND worst case, and it is stable (equal keys keep their input order).
Quick sort and insertion sort are implemented only for the Phase 4 comparison.
"""
import random


def merge_sort(items, key=lambda x: x):
    """Stable top-down merge sort. Time O(n log n), extra space O(n)."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    return _merge(left, right, key)


def _merge(left, right, key):
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        # '<=' takes from the left on ties -> stability
        if key(left[i]) <= key(right[j]):
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def quick_sort(items, key=lambda x: x):
    """Randomised quick sort. Average O(n log n), worst O(n^2), not stable."""
    if len(items) <= 1:
        return list(items)
    pivot = key(items[random.randrange(len(items))])
    less = [x for x in items if key(x) < pivot]
    equal = [x for x in items if key(x) == pivot]
    more = [x for x in items if key(x) > pivot]
    return quick_sort(less, key) + equal + quick_sort(more, key)


def insertion_sort(items, key=lambda x: x):
    """Insertion sort. O(n^2) worst/average, O(n) if already sorted. Stable."""
    a = list(items)
    for i in range(1, len(a)):
        cur, j = a[i], i - 1
        while j >= 0 and key(a[j]) > key(cur):
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = cur
    return a
