class HashTable:
    _MAX_LOAD_FACTOR = 0.75
    _INITIAL_CAPACITY = 16

    def __init__(self, capacity=None):
        self._capacity = max(4, capacity or self._INITIAL_CAPACITY)
        self._buckets = [[] for _ in range(self._capacity)]
        self._size = 0

    @staticmethod
    def _hash(key):
        if isinstance(key, str):
            h = 0
            for ch in key:
                h = (h * 31 + ord(ch)) & 0xFFFFFFFF
            return h
        if isinstance(key, bool):
            return int(key)
        if isinstance(key, int):
            return key & 0xFFFFFFFF
        return hash(key) & 0xFFFFFFFF

    def _index(self, key):
        return self._hash(key) % self._capacity

    def _resize(self, new_capacity):
        old_buckets = self._buckets
        self._capacity = new_capacity
        self._buckets = [[] for _ in range(new_capacity)]
        self._size = 0
        for bucket in old_buckets:
            for key, value in bucket:
                self.put(key, value)

    def put(self, key, value):
        bucket = self._buckets[self._index(key)]
        for pair in bucket:
            if pair[0] == key:
                pair[1] = value
                return
        bucket.append([key, value])
        self._size += 1
        if self._size / self._capacity > self._MAX_LOAD_FACTOR:
            self._resize(self._capacity * 2)

    def get(self, key, default=None):
        bucket = self._buckets[self._index(key)]
        for k, v in bucket:
            if k == key:
                return v
        return default

    def remove(self, key):
        bucket = self._buckets[self._index(key)]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket.pop(i)
                self._size -= 1
                return True
        return False

    def contains(self, key):
        bucket = self._buckets[self._index(key)]
        for k, _ in bucket:
            if k == key:
                return True
        return False

    def keys(self):
        return [k for bucket in self._buckets for k, _ in bucket]

    def values(self):
        return [v for bucket in self._buckets for _, v in bucket]

    def items(self):
        return [(k, v) for bucket in self._buckets for k, v in bucket]

    def clear(self):
        self._capacity = self._INITIAL_CAPACITY
        self._buckets = [[] for _ in range(self._capacity)]
        self._size = 0

    @property
    def capacity(self):
        return self._capacity

    @property
    def load_factor(self):
        return self._size / self._capacity

    def longest_chain(self):
        return max((len(b) for b in self._buckets), default=0)

    def __len__(self):
        return self._size

    def __contains__(self, key):
        return self.contains(key)

    def __getitem__(self, key):
        bucket = self._buckets[self._index(key)]
        for k, v in bucket:
            if k == key:
                return v
        raise KeyError(key)

    def __setitem__(self, key, value):
        self.put(key, value)

    def __delitem__(self, key):
        if not self.remove(key):
            raise KeyError(key)

    def __iter__(self):
        return iter(self.keys())

    def __repr__(self):
        return f"HashTable(size={self._size}, capacity={self._capacity})"


class HashSet:

    def __init__(self, items=None):
        self._table = HashTable()
        for item in items or []:
            self.add(item)

    def add(self, item):
        self._table.put(item, True)

    def remove(self, item):
        return self._table.remove(item)

    def __contains__(self, item):
        return self._table.contains(item)

    def __len__(self):
        return len(self._table)

    def __iter__(self):
        return iter(self._table.keys())

    def to_list(self):
        return self._table.keys()
