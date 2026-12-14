import os
import shutil
import tempfile
import unittest

from src.core.library import Library
from src.core.recommender import Recommender
from src.core.baseline import ListLibrary
from src.core.validation import ValidationError

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


class TestLibrary(unittest.TestCase):
    def setUp(self):
        self.lib = Library(DATA_DIR).load()

    def test_loaded_sample_data(self):
        self.assertEqual(len(self.lib.books), 120)
        self.assertEqual(len(self.lib.users), 25)
        self.assertEqual(len(self.lib.categories()), 10)

    def test_catalog_is_sorted_by_title(self):
        keys = [b.title_key for b in self.lib.catalog]
        self.assertEqual(keys, sorted(keys))

    def test_add_edit_delete_book(self):
        book = self.lib.add_book("  Test   Book ", "Some Author", "programming", 2020)
        self.assertEqual(book.title, "Test Book")
        self.assertEqual(book.category, "Programming")
        self.assertIs(self.lib.find_exact_title("test book"), book)
        self.lib.update_book(book.book_id, "Another Title", "Some Author", "Science", 2021)
        self.assertIsNone(self.lib.find_exact_title("Test Book"))
        self.assertIs(self.lib.find_exact_title("another title"), book)
        keys = [b.title_key for b in self.lib.catalog]
        self.assertEqual(keys, sorted(keys))
        self.lib.delete_book(book.book_id)
        self.assertNotIn(book.book_id, self.lib.books)

    def test_validation(self):
        with self.assertRaises(ValidationError):
            self.lib.add_book("", "Author", "Fantasy", 2000)
        with self.assertRaises(ValidationError):
            self.lib.add_book("New", "Author", "Fantasy", "abc")
        with self.assertRaises(ValidationError):
            self.lib.add_book("New", "Author", "Fantasy", 3000)
        with self.assertRaises(ValidationError):
            self.lib.add_book("Dune", "Frank Herbert", "Science Fiction", 1965)
        with self.assertRaises(ValidationError):
            self.lib.rate_book("U001", "B0001", 6)
        with self.assertRaises(ValidationError):
            self.lib.add_user("R2D2")

    def test_rating_updates_average(self):
        user = self.lib.add_user("Tester", ["Fantasy"])
        book = self.lib.find_exact_title("Dune")
        before_count = book.rating_count
        self.lib.rate_book(user.user_id, book.book_id, 5)
        self.assertEqual(book.rating_count, before_count + 1)
        self.lib.rate_book(user.user_id, book.book_id, 1)
        self.assertEqual(book.rating_count, before_count + 1)
        self.lib.delete_user(user.user_id)
        self.assertEqual(book.rating_count, before_count)

    def test_search(self):
        self.assertEqual(self.lib.search("B0013")[0].title, "Dune")
        titles = [b.title for b in self.lib.search("harry potter")]
        self.assertEqual(len(titles), 3)
        self.assertTrue(any(b.author == "Agatha Christie" for b in self.lib.search("christie")))

    def test_save_and_load(self):
        tmp = tempfile.mkdtemp()
        try:
            self.lib.add_book("Saved Book", "Writer", "History", 1999)
            self.lib.save(tmp)
            again = Library(tmp).load()
            self.assertEqual(len(again.books), 121)
            self.assertIsNotNone(again.find_exact_title("Saved Book"))
        finally:
            shutil.rmtree(tmp)

    def test_baseline_agrees_on_lookups(self):
        base = ListLibrary(self.lib)
        for book in self.lib.catalog[:20]:
            self.assertEqual(base.find_by_id(book.book_id)[1], book.title)
            self.assertEqual(base.find_by_title(book.title)[0], book.book_id)


class TestRecommender(unittest.TestCase):
    def setUp(self):
        self.lib = Library(DATA_DIR).load()
        self.rec = Recommender(self.lib)

    def test_never_recommends_read_books(self):
        for user in self.lib.users.values():
            result = self.rec.recommend(user.user_id, 10)
            self.assertEqual(len(result.items), 10)
            for item in result.items:
                self.assertFalse(user.has_read(item.book.book_id))

    def test_sorted_by_score(self):
        result = self.rec.recommend("U001", 15)
        scores = [r.score for r in result.items]
        self.assertEqual(scores, sorted(scores, reverse=True))
        for r in result.items:
            self.assertGreaterEqual(r.score, 0.0)
            self.assertLessEqual(r.score, 1.0)

    def test_uses_bfs_and_dfs(self):
        result = self.rec.recommend("U001", 10)
        self.assertGreater(len(result.similar_users), 0)
        self.assertGreater(result.bfs_candidates, 0)
        self.assertEqual(len(result.trace), 6)

    def test_cold_start_user(self):
        user = self.lib.add_user("New Reader", ["Science"])
        result = self.rec.recommend(user.user_id, 5)
        self.assertEqual(len(result.items), 5)
        self.assertTrue(result.cold_start)
        self.assertTrue(all(r.book.category == "Science" for r in result.items))

    def test_unknown_user(self):
        with self.assertRaises(ValidationError):
            self.rec.recommend("U999", 5)


if __name__ == "__main__":
    unittest.main()
