from src.structures.sorting import insertion_sort


class ListLibrary:
    def __init__(self, library):
        self.books = [(b.book_id, b.title, b.author, b.category, b.year)
                      for b in library.books.values()]
        self.users = []
        for u in library.users.values():
            history = [(b, r) for b, r in u.history.items()]
            self.users.append((u.user_id, list(u.favorite_categories), history))

    def find_by_id(self, book_id):
        for book in self.books:
            if book[0] == book_id:
                return book
        return None

    def find_by_title(self, title):
        title = title.lower()
        for book in self.books:
            if book[1].lower() == title:
                return book
        return None

    def avg_rating(self, book_id):
        total = count = 0
        for _, _, history in self.users:
            for b, r in history:
                if b == book_id:
                    total += r
                    count += 1
        return total / count if count else 0.0

    def sort_by_rating(self):
        rated = [(book, self.avg_rating(book[0])) for book in self.books]
        return insertion_sort(rated, key=lambda x: x[1], reverse=True)

    def sort_by_title(self):
        return insertion_sort(self.books, key=lambda b: b[1].lower())

    def recommend(self, user_id, n=10):
        user = None
        for u in self.users:
            if u[0] == user_id:
                user = u
                break
        if user is None:
            return []
        _, favorites, history = user
        read_ids = [b for b, _ in history]

        similar = []
        for other in self.users:
            if other[0] == user_id:
                continue
            shared = False
            for b, _ in other[2]:
                if b in read_ids:
                    shared = True
                    break
            if shared:
                similar.append(other)

        counts = []
        for book in self.books:
            if book[0] in read_ids:
                continue
            c = 0
            for other in similar:
                for b, _ in other[2]:
                    if b == book[0]:
                        c += 1
                        break
            counts.append((book, c))
        max_c = max((c for _, c in counts), default=0)

        scored = []
        for book, c in counts:
            cat = 1.0 if book[3] in favorites else 0.0
            rating = self.avg_rating(book[0]) / 5.0
            sim = c / max_c if max_c else 0.0
            scored.append((book, 0.4 * cat + 0.3 * rating + 0.3 * sim))
        ranked = insertion_sort(scored, key=lambda x: x[1], reverse=True)
        return ranked[:n]
