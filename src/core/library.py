import json
import os

from src.structures import (
    HashTable, Graph, merge_sort, quick_sort,
    binary_search, lower_bound, prefix_search,
)
from .models import Book, User
from . import validation as v


class Library:
    def __init__(self, data_dir=None):
        self.data_dir = data_dir
        self.books = HashTable()
        self.users = HashTable()
        self.category_index = HashTable()
        self.author_index = HashTable()
        self.catalog = []
        self.version = 0
        self._graph = None
        self._graph_version = -1
        self._next_book = 1
        self._next_user = 1

    def _new_book_id(self):
        while self.books.contains(f"B{self._next_book:04d}"):
            self._next_book += 1
        return f"B{self._next_book:04d}"

    def _index_book(self, book):
        self.books.put(book.book_id, book)
        if not self.category_index.contains(book.category):
            self.category_index.put(book.category, [])
        self.category_index.get(book.category).append(book.book_id)
        if not self.author_index.contains(book.author):
            self.author_index.put(book.author, [])
        self.author_index.get(book.author).append(book.book_id)
        pos = lower_bound(self.catalog, (book.title_key, book.book_id),
                          key=lambda b: (b.title_key, b.book_id))
        self.catalog.insert(pos, book)

    def _unindex_book(self, book):
        ids = self.category_index.get(book.category, [])
        if book.book_id in ids:
            ids.remove(book.book_id)
        if not ids:
            self.category_index.remove(book.category)
        ids = self.author_index.get(book.author, [])
        if book.book_id in ids:
            ids.remove(book.book_id)
        if not ids:
            self.author_index.remove(book.author)
        pos = lower_bound(self.catalog, (book.title_key, book.book_id),
                          key=lambda b: (b.title_key, b.book_id))
        if pos < len(self.catalog) and self.catalog[pos] is book:
            self.catalog.pop(pos)
        self.books.remove(book.book_id)

    def add_book(self, title, author, category, year, book_id=None):
        title = v.validate_title(title)
        author = v.validate_author(author)
        category = v.validate_category(category)
        year = v.validate_year(year)
        if self.find_exact_title(title) is not None:
            raise v.ValidationError(f'A book titled "{title}" already exists.')
        book_id = book_id or self._new_book_id()
        if self.books.contains(book_id):
            raise v.ValidationError(f"Book ID {book_id} already exists.")
        book = Book(book_id, title, author, category, year)
        self._index_book(book)
        self._changed()
        return book

    def update_book(self, book_id, title, author, category, year):
        book = self.get_book(book_id)
        title = v.validate_title(title)
        author = v.validate_author(author)
        category = v.validate_category(category)
        year = v.validate_year(year)
        existing = self.find_exact_title(title)
        if existing is not None and existing.book_id != book_id:
            raise v.ValidationError(f'Another book is already titled "{title}".')
        self._unindex_book(book)
        book.title, book.author, book.category, book.year = title, author, category, year
        self._index_book(book)
        self._changed()
        return book

    def delete_book(self, book_id):
        book = self.get_book(book_id)
        for user in self.users.values():
            user.history.remove(book_id)
        self._unindex_book(book)
        self._changed()

    def get_book(self, book_id):
        book = self.books.get(book_id)
        if book is None:
            raise v.ValidationError(f"No book with ID {book_id}.")
        return book

    def all_books(self):
        return list(self.catalog)

    def categories(self):
        return merge_sort(self.category_index.keys())

    def books_in_category(self, category):
        return [self.books.get(b) for b in self.category_index.get(category, [])]

    def find_exact_title(self, title):
        key = " ".join(title.split()).lower()
        idx = binary_search(self.catalog, key, key=lambda b: b.title_key)
        return self.catalog[idx] if idx != -1 else None

    def search_title_prefix(self, prefix):
        prefix = " ".join(prefix.split()).lower()
        if not prefix:
            return list(self.catalog)
        return prefix_search(self.catalog, prefix, key=lambda b: b.title_key)

    def search(self, text):
        text = text.strip()
        if not text:
            return list(self.catalog)
        by_id = self.books.get(text.upper())
        if by_id is not None:
            return [by_id]
        results = self.search_title_prefix(text)
        if results:
            return results
        low = text.lower()
        return [b for b in self.catalog
                if low in b.title_key or low in b.author.lower()]

    SORT_KEYS = {
        "Title": (lambda b: b.title_key, False),
        "Author": (lambda b: b.author.lower(), False),
        "Year (newest)": (lambda b: b.year, True),
        "Year (oldest)": (lambda b: b.year, False),
        "Rating (highest)": (lambda b: round(b.avg_rating, 4), True),
        "Most read": (lambda b: b.rating_count, True),
    }

    def sorted_books(self, books, sort_by="Title", algorithm="Merge Sort"):
        key, reverse = self.SORT_KEYS[sort_by]
        if algorithm == "Quick Sort":
            return quick_sort(books, key=key, reverse=reverse)
        return merge_sort(books, key=key, reverse=reverse)

    def _new_user_id(self):
        while self.users.contains(f"U{self._next_user:03d}"):
            self._next_user += 1
        return f"U{self._next_user:03d}"

    def add_user(self, name, favorite_categories=None, user_id=None):
        name = v.validate_name(name)
        favs = [v.validate_category(c) for c in (favorite_categories or [])]
        user_id = user_id or self._new_user_id()
        if self.users.contains(user_id):
            raise v.ValidationError(f"User ID {user_id} already exists.")
        user = User(user_id, name, favs)
        self.users.put(user_id, user)
        self._changed()
        return user

    def update_user(self, user_id, name, favorite_categories):
        user = self.get_user(user_id)
        user.name = v.validate_name(name)
        user.favorite_categories = [v.validate_category(c) for c in favorite_categories]
        self._changed()
        return user

    def delete_user(self, user_id):
        user = self.get_user(user_id)
        for book_id, rating in user.history.items():
            book = self.books.get(book_id)
            if book:
                book.rating_total -= rating
                book.rating_count -= 1
        self.users.remove(user_id)
        self._changed()

    def get_user(self, user_id):
        user = self.users.get(user_id)
        if user is None:
            raise v.ValidationError(f"No user with ID {user_id}.")
        return user

    def all_users(self):
        return merge_sort(self.users.values(), key=lambda u: u.user_id)

    def rate_book(self, user_id, book_id, rating):
        user = self.get_user(user_id)
        book = self.get_book(book_id)
        rating = v.validate_rating(rating)
        old = user.history.get(book_id)
        if old is not None:
            book.rating_total -= old
            book.rating_count -= 1
        user.history.put(book_id, rating)
        book.rating_total += rating
        book.rating_count += 1
        self._changed()

    def remove_from_history(self, user_id, book_id):
        user = self.get_user(user_id)
        old = user.history.get(book_id)
        if old is None:
            return
        user.history.remove(book_id)
        book = self.books.get(book_id)
        if book:
            book.rating_total -= old
            book.rating_count -= 1
        self._changed()

    def user_history(self, user_id):
        user = self.get_user(user_id)
        rows = [(self.books.get(b), r) for b, r in user.history.items() if self.books.get(b)]
        return merge_sort(rows, key=lambda row: row[0].title_key)

    SIMILAR_YEAR_NEIGHBOURS = 2

    def graph(self):
        if self._graph is not None and self._graph_version == self.version:
            return self._graph
        g = Graph()
        for book in self.books.values():
            g.add_node("B:" + book.book_id)
        for user in self.users.values():
            u = "U:" + user.user_id
            g.add_node(u)
            for book_id, rating in user.history.items():
                if self.books.contains(book_id):
                    g.add_edge(u, "B:" + book_id, rating, "read")
        for author, ids in self.author_index.items():
            for i in range(len(ids)):
                for j in range(i + 1, len(ids)):
                    g.add_edge("B:" + ids[i], "B:" + ids[j], 1.0, "similar")
        for category, ids in self.category_index.items():
            books = merge_sort([self.books.get(b) for b in ids],
                               key=lambda b: (b.year, b.title_key))
            for i in range(len(books)):
                for k in range(1, self.SIMILAR_YEAR_NEIGHBOURS + 1):
                    if i + k < len(books):
                        g.add_edge("B:" + books[i].book_id,
                                   "B:" + books[i + k].book_id, 1.0, "similar")
        self._graph = g
        self._graph_version = self.version
        return g

    def _changed(self):
        self.version += 1

    def load(self, data_dir=None):
        data_dir = data_dir or self.data_dir
        self.__init__(data_dir)
        with open(os.path.join(data_dir, "books.json"), encoding="utf-8") as f:
            for d in json.load(f):
                book = Book.from_dict(d)
                self._index_book(book)
        with open(os.path.join(data_dir, "users.json"), encoding="utf-8") as f:
            for d in json.load(f):
                user = User.from_dict(d)
                self.users.put(user.user_id, user)
                for book_id, rating in user.history.items():
                    book = self.books.get(book_id)
                    if book:
                        book.rating_total += rating
                        book.rating_count += 1
        self.version = 0
        return self

    def save(self, data_dir=None):
        data_dir = data_dir or self.data_dir
        os.makedirs(data_dir, exist_ok=True)
        books = merge_sort(self.books.values(), key=lambda b: b.book_id)
        users = merge_sort(self.users.values(), key=lambda u: u.user_id)
        _atomic_write(os.path.join(data_dir, "books.json"), [b.to_dict() for b in books])
        _atomic_write(os.path.join(data_dir, "users.json"), [u.to_dict() for u in users])

    def stats(self):
        g = self.graph()
        return {
            "books": len(self.books),
            "users": len(self.users),
            "categories": len(self.category_index),
            "ratings": sum(len(u.history) for u in self.users.values()),
            "graph_nodes": g.node_count(),
            "graph_edges": g.edge_count(),
            "hash_load_factor": round(self.books.load_factor, 2),
            "hash_capacity": self.books.capacity,
            "hash_longest_chain": self.books.longest_chain(),
        }


def _atomic_write(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)
