import json
import random
import time

from src.structures import merge_sort, quick_sort
from .library import Library
from .models import Book, User
from .recommender import Recommender
from .baseline import ListLibrary

DEFAULT_SIZES = (500, 1000, 2000, 4000)
CATEGORIES = ["Fantasy", "Science Fiction", "Mystery", "Romance", "Classics",
              "Self-Help", "Business", "History", "Science", "Programming"]
WORDS = ["shadow", "river", "code", "empire", "silent", "garden", "storm",
         "secret", "light", "journey", "machine", "winter", "kingdom", "ocean",
         "mind", "fire", "city", "star", "lost", "golden", "night", "data"]


def build_synthetic_library(n_books, seed=42):
    rnd = random.Random(seed)
    lib = Library()
    for i in range(n_books):
        title = " ".join(rnd.choice(WORDS).title() for _ in range(3)) + f" {i}"
        author = f"Author {chr(65 + i % 26)}{i % 97}"
        book = Book(f"B{i + 1:05d}", title, author,
                    CATEGORIES[i % len(CATEGORIES)], rnd.randint(1950, 2024))
        lib._index_book(book)
    book_ids = lib.books.keys()
    n_users = max(10, n_books // 5)
    for j in range(n_users):
        user = User(f"U{j + 1:04d}", f"User {j + 1}", rnd.sample(CATEGORIES, 2))
        for book_id in rnd.sample(book_ids, rnd.randint(8, 16)):
            rating = rnd.randint(1, 5)
            user.history.put(book_id, rating)
            b = lib.books.get(book_id)
            b.rating_total += rating
            b.rating_count += 1
        lib.users.put(user.user_id, user)
    return lib


def _time(fn, repeat=1):
    start = time.perf_counter()
    for _ in range(repeat):
        fn()
    return (time.perf_counter() - start) * 1000.0


def run_benchmark(sizes=DEFAULT_SIZES, lookups=300, rec_users=5, progress=None):
    rows = []
    for n in sizes:
        if progress:
            progress(f"Building dataset with {n} books...")
        lib = build_synthetic_library(n)
        baseline = ListLibrary(lib)
        rnd = random.Random(7)
        ids = [rnd.choice(lib.catalog).book_id for _ in range(lookups)]
        titles = [lib.books.get(i).title for i in ids]
        users = [u.user_id for u in rnd.sample(lib.users.values(), rec_users)]
        rec = Recommender(lib)
        lib.graph()

        if progress:
            progress(f"n={n}: lookups by ID")
        hash_ms = _time(lambda: [lib.books.get(i) for i in ids])
        lin_id_ms = _time(lambda: [baseline.find_by_id(i) for i in ids])

        if progress:
            progress(f"n={n}: title search")
        bin_ms = _time(lambda: [lib.find_exact_title(t) for t in titles])
        lin_title_ms = _time(lambda: [baseline.find_by_title(t) for t in titles])

        if progress:
            progress(f"n={n}: sorting")
        books = lib.all_books()
        merge_ms = _time(lambda: merge_sort(books, key=lambda b: b.title_key))
        quick_ms = _time(lambda: quick_sort(books, key=lambda b: b.title_key))
        ins_ms = _time(lambda: baseline.sort_by_title())

        if progress:
            progress(f"n={n}: recommendations")
        graph_ms = _time(lambda: [rec.recommend(u, 10) for u in users])
        brute_ms = _time(lambda: [baseline.recommend(u, 10) for u in users])

        rows.append({
            "n": n,
            "users": len(lib.users),
            "id_hash_ms": hash_ms, "id_linear_ms": lin_id_ms,
            "title_binary_ms": bin_ms, "title_linear_ms": lin_title_ms,
            "sort_merge_ms": merge_ms, "sort_quick_ms": quick_ms,
            "sort_insertion_ms": ins_ms,
            "rec_graph_ms": graph_ms, "rec_brute_ms": brute_ms,
        })
    return rows


def format_table(rows):
    lines = []
    header = (f"{'n':>6} | {'ID: hash':>9} {'linear':>9} | {'Title: binary':>13} {'linear':>9} | "
              f"{'Sort: merge':>11} {'quick':>8} {'insertion':>10} | "
              f"{'Recommend: graph':>16} {'brute':>9}")
    lines.append(header)
    lines.append("-" * len(header))
    for r in rows:
        lines.append(
            f"{r['n']:>6} | {r['id_hash_ms']:>9.2f} {r['id_linear_ms']:>9.2f} | "
            f"{r['title_binary_ms']:>13.2f} {r['title_linear_ms']:>9.2f} | "
            f"{r['sort_merge_ms']:>11.2f} {r['sort_quick_ms']:>8.2f} {r['sort_insertion_ms']:>10.2f} | "
            f"{r['rec_graph_ms']:>16.2f} {r['rec_brute_ms']:>9.2f}")
    lines.append("(all times in milliseconds; ID/title = 300 lookups, recommend = 5 users)")
    return "\n".join(lines)


if __name__ == "__main__":
    results = run_benchmark(progress=print)
    print()
    print(format_table(results))
    with open("benchmark_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("\nSaved benchmark_results.json")
