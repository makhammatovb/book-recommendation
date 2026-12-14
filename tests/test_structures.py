import random
import unittest

from src.structures import (
    HashTable, HashSet, Queue, Stack, Graph,
    merge_sort, quick_sort, insertion_sort,
    binary_search, lower_bound, prefix_search,
)


class TestHashTable(unittest.TestCase):
    def test_put_get_update_remove(self):
        t = HashTable()
        t.put("B0001", "Dune")
        t.put("B0002", "Emma")
        self.assertEqual(t.get("B0001"), "Dune")
        t.put("B0001", "Dune (updated)")
        self.assertEqual(t.get("B0001"), "Dune (updated)")
        self.assertEqual(len(t), 2)
        self.assertTrue(t.remove("B0002"))
        self.assertFalse(t.remove("B0002"))
        self.assertIsNone(t.get("B0002"))
        self.assertEqual(len(t), 1)

    def test_resize_keeps_everything(self):
        t = HashTable()
        for i in range(1000):
            t.put(f"key{i}", i)
        self.assertEqual(len(t), 1000)
        self.assertLessEqual(t.load_factor, 0.75)
        for i in range(1000):
            self.assertEqual(t.get(f"key{i}"), i)

    def test_matches_python_dict(self):
        rnd = random.Random(1)
        t, d = HashTable(), {}
        for _ in range(3000):
            k = rnd.randint(0, 500)
            if rnd.random() < 0.7:
                t.put(k, k * 2)
                d[k] = k * 2
            else:
                t.remove(k)
                d.pop(k, None)
        self.assertEqual(sorted(t.items()), sorted(d.items()))

    def test_hash_set(self):
        s = HashSet(["a", "b"])
        s.add("a")
        self.assertEqual(len(s), 2)
        self.assertIn("b", s)
        self.assertNotIn("c", s)


class TestQueueStack(unittest.TestCase):
    def test_queue_fifo(self):
        q = Queue()
        for i in range(5):
            q.enqueue(i)
        self.assertEqual([q.dequeue() for _ in range(5)], [0, 1, 2, 3, 4])
        self.assertTrue(q.is_empty())
        with self.assertRaises(IndexError):
            q.dequeue()

    def test_stack_lifo(self):
        s = Stack()
        for i in range(5):
            s.push(i)
        self.assertEqual([s.pop() for _ in range(5)], [4, 3, 2, 1, 0])
        with self.assertRaises(IndexError):
            s.pop()


class TestSorting(unittest.TestCase):
    def setUp(self):
        rnd = random.Random(3)
        self.data = [rnd.randint(0, 100) for _ in range(500)]

    def test_all_sorts_match_sorted(self):
        for fn in (merge_sort, quick_sort, insertion_sort):
            self.assertEqual(fn(self.data), sorted(self.data), fn.__name__)
            self.assertEqual(fn(self.data, reverse=True),
                             sorted(self.data, reverse=True), fn.__name__)

    def test_merge_sort_is_stable(self):
        pairs = [(3, "a"), (1, "b"), (3, "c"), (1, "d")]
        self.assertEqual(merge_sort(pairs, key=lambda p: p[0]),
                         [(1, "b"), (1, "d"), (3, "a"), (3, "c")])
        self.assertEqual(merge_sort(pairs, key=lambda p: p[0], reverse=True),
                         [(3, "a"), (3, "c"), (1, "b"), (1, "d")])

    def test_edge_cases(self):
        for fn in (merge_sort, quick_sort, insertion_sort):
            self.assertEqual(fn([]), [])
            self.assertEqual(fn([7]), [7])

    def test_does_not_modify_input(self):
        original = list(self.data)
        merge_sort(self.data)
        quick_sort(self.data)
        self.assertEqual(self.data, original)


class TestBinarySearch(unittest.TestCase):
    def setUp(self):
        self.titles = sorted(["animal farm", "dune", "emma", "the hobbit",
                              "the martian", "the silent patient"])

    def test_found_and_not_found(self):
        for i, t in enumerate(self.titles):
            self.assertEqual(binary_search(self.titles, t), i)
        self.assertEqual(binary_search(self.titles, "zzz"), -1)
        self.assertEqual(binary_search([], "a"), -1)

    def test_lower_bound(self):
        self.assertEqual(lower_bound(self.titles, "a"), 0)
        self.assertEqual(lower_bound(self.titles, "zzz"), len(self.titles))
        self.assertEqual(lower_bound(self.titles, "emma"), 2)

    def test_prefix_search(self):
        self.assertEqual(prefix_search(self.titles, "the "),
                         ["the hobbit", "the martian", "the silent patient"])
        self.assertEqual(prefix_search(self.titles, "x"), [])


class TestGraph(unittest.TestCase):
    def setUp(self):
        self.g = Graph()
        for u, v in [("A", "B"), ("A", "C"), ("B", "D"), ("B", "E"), ("E", "F")]:
            self.g.add_edge(u, v)
        self.g.add_node("G")

    def test_bfs_order_and_depth(self):
        order = self.g.bfs("A")
        self.assertEqual([n for n, _ in order], ["A", "B", "C", "D", "E", "F"])
        depth = dict(order)
        self.assertEqual(depth["F"], 3)

    def test_bfs_max_depth(self):
        self.assertEqual([n for n, _ in self.g.bfs("A", max_depth=1)], ["A", "B", "C"])

    def test_dfs_goes_deep_first(self):
        order = [n for n, _ in self.g.dfs("A")]
        self.assertEqual(order, ["A", "B", "D", "E", "F", "C"])
        self.assertEqual([n for n, _ in self.g.dfs_recursive("A")], order)

    def test_shortest_path(self):
        self.assertEqual(self.g.shortest_path("C", "F"), ["C", "A", "B", "E", "F"])
        self.assertEqual(self.g.shortest_path("A", "G"), [])

    def test_connected_components(self):
        comps = self.g.connected_components()
        sizes = sorted(len(c) for c in comps)
        self.assertEqual(sizes, [1, 6])

    def test_edge_kinds_filter(self):
        g = Graph()
        g.add_edge("U1", "B1", 5, "read")
        g.add_edge("B1", "B2", 1, "similar")
        self.assertEqual([n for n, _ in g.bfs("U1", kinds=("read",))], ["U1", "B1"])
        self.assertEqual(g.edge_count(), 2)


if __name__ == "__main__":
    unittest.main()
