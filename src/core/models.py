from src.structures import HashTable


class Book:
    def __init__(self, book_id, title, author, category, year):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.category = category
        self.year = year
        self.rating_total = 0
        self.rating_count = 0

    @property
    def avg_rating(self):
        if self.rating_count == 0:
            return 0.0
        return self.rating_total / self.rating_count

    @property
    def title_key(self):
        return self.title.lower()

    def to_dict(self):
        return {
            "id": self.book_id,
            "title": self.title,
            "author": self.author,
            "category": self.category,
            "year": self.year,
        }

    @staticmethod
    def from_dict(d):
        return Book(d["id"], d["title"], d["author"], d["category"], int(d["year"]))

    def __repr__(self):
        return f"Book({self.book_id}, {self.title!r})"


class User:
    def __init__(self, user_id, name, favorite_categories=None):
        self.user_id = user_id
        self.name = name
        self.favorite_categories = list(favorite_categories or [])
        self.history = HashTable()

    def has_read(self, book_id):
        return self.history.contains(book_id)

    def liked_books(self, min_rating=4):
        return [b for b, r in self.history.items() if r >= min_rating]

    def to_dict(self):
        return {
            "id": self.user_id,
            "name": self.name,
            "favorite_categories": list(self.favorite_categories),
            "history": [{"book_id": b, "rating": r} for b, r in self.history.items()],
        }

    @staticmethod
    def from_dict(d):
        
        user = User(d["id"], d["name"], d.get("favorite_categories", []))
        for entry in d.get("history", []):
            user.history.put(entry["book_id"], int(entry["rating"]))
        return user

    def __repr__(self):
        return f"User({self.user_id}, {self.name!r})"
