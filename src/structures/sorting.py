def _identity(x):
    return x


def merge_sort(items, key=_identity, reverse=False):
    items = list(items)
    if len(items) <= 1:
        return items
    keyed = [(key(item), i, item) for i, item in enumerate(items)]
    sorted_keyed = _merge_sort_rec(keyed, reverse)
    return [item for _, _, item in sorted_keyed]


def _merge_sort_rec(arr, reverse):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = _merge_sort_rec(arr[:mid], reverse)
    right = _merge_sort_rec(arr[mid:], reverse)
    return _merge(left, right, reverse)


def _merge(left, right, reverse):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        lk, rk = left[i][0], right[j][0]
        take_left = (lk >= rk) if reverse else (lk <= rk)
        if reverse and lk == rk:
            take_left = True
        if take_left:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    while i < len(left):
        result.append(left[i])
        i += 1
    while j < len(right):
        result.append(right[j])
        j += 1
    return result


def quick_sort(items, key=_identity, reverse=False):
    arr = [(key(item), i, item) for i, item in enumerate(items)]
    _quick_sort_iter(arr)
    result = [item for _, _, item in arr]
    if reverse:
        result = _stable_reverse(result, key)
    return result


def _quick_sort_iter(arr):
    ranges = [(0, len(arr) - 1)]
    while ranges:
        low, high = ranges.pop()
        if low >= high:
            continue
        if high - low < 16:
            _insertion_range(arr, low, high)
            continue
        p = _partition(arr, low, high)
        ranges.append((low, p - 1))
        ranges.append((p + 1, high))


def _partition(arr, low, high):
    mid = (low + high) // 2
    if arr[mid][:2] < arr[low][:2]:
        arr[low], arr[mid] = arr[mid], arr[low]
    if arr[high][:2] < arr[low][:2]:
        arr[low], arr[high] = arr[high], arr[low]
    if arr[mid][:2] < arr[high][:2]:
        arr[mid], arr[high] = arr[high], arr[mid]
    pivot = arr[high][:2]
    i = low - 1
    for j in range(low, high):
        if arr[j][:2] <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1


def _insertion_range(arr, low, high):
    for i in range(low + 1, high + 1):
        current = arr[i]
        j = i - 1
        while j >= low and arr[j][:2] > current[:2]:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = current


def _stable_reverse(sorted_items, key):
    groups = []
    for item in sorted_items:
        if groups and key(groups[-1][0]) == key(item):
            groups[-1].append(item)
        else:
            groups.append([item])
    result = []
    for g in reversed(groups):
        result.extend(g)
    return result


def insertion_sort(items, key=_identity, reverse=False):
    arr = list(items)
    for i in range(1, len(arr)):
        current = arr[i]
        ck = key(current)
        j = i - 1
        if reverse:
            while j >= 0 and key(arr[j]) < ck:
                arr[j + 1] = arr[j]
                j -= 1
        else:
            while j >= 0 and key(arr[j]) > ck:
                arr[j + 1] = arr[j]
                j -= 1
        arr[j + 1] = current
    return arr
