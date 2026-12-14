def _identity(x):
    return x


def lower_bound(sorted_items, target, key=_identity):
    low, high = 0, len(sorted_items)
    while low < high:
        mid = (low + high) // 2
        if key(sorted_items[mid]) < target:
            low = mid + 1
        else:
            high = mid
    return low


def binary_search(sorted_items, target, key=_identity):
    low, high = 0, len(sorted_items) - 1
    while low <= high:
        mid = (low + high) // 2
        mid_key = key(sorted_items[mid])
        if mid_key == target:
            return mid
        if mid_key < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def binary_search_steps(sorted_items, target, key=_identity):
    steps = []
    low, high = 0, len(sorted_items) - 1
    while low <= high:
        mid = (low + high) // 2
        steps.append((low, mid, high))
        mid_key = key(sorted_items[mid])
        if mid_key == target:
            return mid, steps
        if mid_key < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1, steps


def prefix_search(sorted_items, prefix, key=_identity):
    start = lower_bound(sorted_items, prefix, key)
    results = []
    i = start
    while i < len(sorted_items) and key(sorted_items[i]).startswith(prefix):
        results.append(sorted_items[i])
        i += 1
    return results
