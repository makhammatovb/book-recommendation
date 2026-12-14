import time

from src.structures import HashTable, HashSet, merge_sort

W_CATEGORY = 0.4
W_RATING = 0.3
W_SIMILAR = 0.3
LIKED_RATING = 4
BFS_DEPTH = 3
DFS_DEPTH = 3


class Recommendation:
    def __init__(self, book, score, category_match, rating_part, similar_part,
                 similar_count, sources, reasons):
        self.book = book
        self.score = score
        self.category_match = category_match
        self.rating_part = rating_part
        self.similar_part = similar_part
        self.similar_count = similar_count
        self.sources = sources
        self.reasons = reasons

    def __repr__(self):
        return f"Recommendation({self.book.title!r}, {self.score:.3f})"


class RecommendationResult:
    def __init__(self):
        self.user = None
        self.items = []
        self.read_books = []
        self.similar_users = []
        self.bfs_candidates = 0
        self.dfs_candidates = 0
        self.total_candidates = 0
        self.cold_start = False
        self.elapsed_ms = 0.0
        self.trace = []


class Recommender:
    def __init__(self, library):
        self.library = library

    def recommend(self, user_id, n=10):
        start_time = time.perf_counter()
        lib = self.library
        result = RecommendationResult()
        log = result.trace

        user = lib.get_user(user_id)
        result.user = user
        read = HashSet(user.history.keys())
        favorites = HashSet(user.favorite_categories)
        log.append(f"Step 1  Hash table lookup: {user.user_id} -> {user.name}, "
                   f"{len(read)} books read, favourites = "
                   f"{', '.join(user.favorite_categories) or 'none'}")

        graph = lib.graph()
        log.append(f"Step 2  Graph: {graph.node_count()} nodes, "
                   f"{graph.edge_count()} edges")
        user_node = "U:" + user.user_id

        candidates = HashTable()
        similar_count = HashTable()
        similar_users = []

        levels = graph.bfs_levels(user_node, BFS_DEPTH, kinds=("read",))
        level1 = levels.get(1, [])
        level2 = levels.get(2, [])
        level3 = levels.get(3, [])
        result.read_books = [n[2:] for n in level1]
        similar_users = [n[2:] for n in level2]
        result.similar_users = similar_users
        for u_node in level2:
            for edge in graph.neighbors(u_node, kinds=("read",)):
                book_id = edge.target[2:]
                if book_id in read:
                    continue
                similar_count.put(book_id, similar_count.get(book_id, 0) + 1)
        for node in level3:
            book_id = node[2:]
            if book_id not in read:
                _add_source(candidates, book_id, "BFS")
        result.bfs_candidates = len(candidates)
        log.append(f"Step 3  BFS (depth {BFS_DEPTH}): level 1 = {len(level1)} read books, "
                   f"level 2 = {len(level2)} similar users, "
                   f"level 3 = {result.bfs_candidates} candidate books")

        liked = user.liked_books(LIKED_RATING) or user.history.keys()
        dfs_from = HashTable()
        dfs_new = 0
        for liked_id in liked:
            for node, depth in graph.dfs("B:" + liked_id, DFS_DEPTH, kinds=("similar",)):
                book_id = node[2:]
                if depth == 0 or book_id in read:
                    continue
                if not candidates.contains(book_id):
                    dfs_new += 1
                _add_source(candidates, book_id, "DFS")
                if not dfs_from.contains(book_id):
                    dfs_from.put(book_id, liked_id)
        result.dfs_candidates = dfs_new
        log.append(f"Step 4  DFS (depth {DFS_DEPTH}) from {len(liked)} liked books: "
                   f"{dfs_new} extra candidates")

        if len(candidates) < n:
            result.cold_start = len(read) == 0
            pool = []
            for cat in user.favorite_categories or lib.categories():
                pool.extend(lib.books_in_category(cat))
            if len(pool) < n:
                pool = lib.all_books()
            for book in pool:
                if book.book_id not in read and not candidates.contains(book.book_id):
                    _add_source(candidates, book.book_id, "Popular")
            log.append("        Few candidates -> added books from favourite categories")
        result.total_candidates = len(candidates)

        max_similar = max(similar_count.values(), default=0)
        recs = []
        for book_id, sources in candidates.items():
            book = lib.books.get(book_id)
            if book is None:
                continue
            cat = 1.0 if book.category in favorites else 0.0
            rating_part = book.avg_rating / 5.0
            count = similar_count.get(book_id, 0)
            sim_part = count / max_similar if max_similar else 0.0
            score = W_CATEGORY * cat + W_RATING * rating_part + W_SIMILAR * sim_part
            reasons = []
            if cat:
                reasons.append(f"in your favourite category ({book.category})")
            if count:
                reasons.append(f"read by {count} similar reader{'s' if count > 1 else ''}")
            if dfs_from.contains(book_id):
                src = lib.books.get(dfs_from.get(book_id))
                if src:
                    reasons.append(f'related to "{src.title}"')
            if book.rating_count:
                reasons.append(f"rated {book.avg_rating:.1f}/5 by {book.rating_count}")
            recs.append(Recommendation(book, score, cat, rating_part, sim_part,
                                       count, sources, reasons))
        log.append(f"Step 5  Scored {len(recs)} candidates: "
                   f"{W_CATEGORY}*category + {W_RATING}*rating/5 + "
                   f"{W_SIMILAR}*similar/{max_similar or 1}")

        ranked = merge_sort(recs, key=lambda r: (-round(r.score, 9), r.book.title_key))
        result.items = ranked[:n]
        log.append(f"Step 6  Merge sort by score -> top {len(result.items)} returned")

        result.elapsed_ms = (time.perf_counter() - start_time) * 1000
        return result


def _add_source(table, book_id, source):
    sources = table.get(book_id)
    if sources is None:
        table.put(book_id, [source])
    elif source not in sources:
        sources.append(source)
