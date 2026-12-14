from .hash_table import HashTable, HashSet
from .linear import Queue, Stack


class Edge:
    __slots__ = ("target", "weight", "kind")

    def __init__(self, target, weight=1.0, kind=""):
        self.target = target
        self.weight = weight
        self.kind = kind

    def __repr__(self):
        return f"Edge({self.target}, w={self.weight}, {self.kind})"


class Graph:
    def __init__(self):
        self._adj = HashTable()
        self._edge_count = 0

    def add_node(self, node):
        if not self._adj.contains(node):
            self._adj.put(node, [])

    def has_node(self, node):
        return self._adj.contains(node)

    def add_edge(self, u, v, weight=1.0, kind=""):
        self.add_node(u)
        self.add_node(v)
        for e in self._adj.get(u):
            if e.target == v and e.kind == kind:
                e.weight = weight
                for e2 in self._adj.get(v):
                    if e2.target == u and e2.kind == kind:
                        e2.weight = weight
                return
        self._adj.get(u).append(Edge(v, weight, kind))
        self._adj.get(v).append(Edge(u, weight, kind))
        self._edge_count += 1

    def remove_node(self, node):
        if not self._adj.contains(node):
            return
        for e in self._adj.get(node):
            neighbours = self._adj.get(e.target)
            self._adj.put(e.target, [x for x in neighbours if x.target != node])
            self._edge_count -= 1
        self._adj.remove(node)

    def neighbors(self, node, kinds=None):
        edges = self._adj.get(node, [])
        if kinds is None:
            return list(edges)
        return [e for e in edges if e.kind in kinds]

    def nodes(self):
        return self._adj.keys()

    def node_count(self):
        return len(self._adj)

    def edge_count(self):
        return self._edge_count

    def degree(self, node):
        return len(self._adj.get(node, []))

    def bfs(self, start, max_depth=None, kinds=None):
        if not self.has_node(start):
            return []
        visited = HashSet([start])
        order = []
        queue = Queue()
        queue.enqueue((start, 0))
        while not queue.is_empty():
            node, depth = queue.dequeue()
            order.append((node, depth))
            if max_depth is not None and depth >= max_depth:
                continue
            for edge in self.neighbors(node, kinds):
                if edge.target not in visited:
                    visited.add(edge.target)
                    queue.enqueue((edge.target, depth + 1))
        return order

    def bfs_levels(self, start, max_depth=None, kinds=None):
        levels = HashTable()
        for node, depth in self.bfs(start, max_depth, kinds):
            if depth not in levels:
                levels.put(depth, [])
            levels.get(depth).append(node)
        return levels

    def shortest_path(self, start, goal, kinds=None):
        if not (self.has_node(start) and self.has_node(goal)):
            return []
        parent = HashTable()
        parent.put(start, None)
        queue = Queue()
        queue.enqueue(start)
        while not queue.is_empty():
            node = queue.dequeue()
            if node == goal:
                break
            for edge in self.neighbors(node, kinds):
                if edge.target not in parent:
                    parent.put(edge.target, node)
                    queue.enqueue(edge.target)
        if goal not in parent:
            return []
        path = []
        cur = goal
        while cur is not None:
            path.append(cur)
            cur = parent.get(cur)
        path.reverse()
        return path

    def dfs(self, start, max_depth=None, kinds=None):
        if not self.has_node(start):
            return []
        visited = HashSet()
        order = []
        stack = Stack()
        stack.push((start, 0))
        while not stack.is_empty():
            node, depth = stack.pop()
            if node in visited:
                continue
            visited.add(node)
            order.append((node, depth))
            if max_depth is not None and depth >= max_depth:
                continue
            neighbours = self.neighbors(node, kinds)
            for i in range(len(neighbours) - 1, -1, -1):
                target = neighbours[i].target
                if target not in visited:
                    stack.push((target, depth + 1))
        return order

    def dfs_recursive(self, start, max_depth=None, kinds=None):
        visited = HashSet()
        order = []

        def visit(node, depth):
            visited.add(node)
            order.append((node, depth))
            if max_depth is not None and depth >= max_depth:
                return
            for edge in self.neighbors(node, kinds):
                if edge.target not in visited:
                    visit(edge.target, depth + 1)

        if self.has_node(start):
            visit(start, 0)
        return order

    def connected_components(self, kinds=None, node_filter=None):
        visited = HashSet()
        components = []
        for node in self.nodes():
            if node_filter and not node_filter(node):
                continue
            if node in visited:
                continue
            component = []
            for n, _ in self.dfs(node, kinds=kinds):
                if n not in visited:
                    visited.add(n)
                    if not node_filter or node_filter(n):
                        component.append(n)
            components.append(component)
        return components
