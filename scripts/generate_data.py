import json
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")

BOOKS = {
    "Fantasy": [
        ("The Hobbit", "J.R.R. Tolkien", 1937),
        ("The Fellowship of the Ring", "J.R.R. Tolkien", 1954),
        ("The Two Towers", "J.R.R. Tolkien", 1954),
        ("Harry Potter and the Philosopher's Stone", "J.K. Rowling", 1997),
        ("Harry Potter and the Chamber of Secrets", "J.K. Rowling", 1998),
        ("Harry Potter and the Prisoner of Azkaban", "J.K. Rowling", 1999),
        ("A Game of Thrones", "George R.R. Martin", 1996),
        ("The Name of the Wind", "Patrick Rothfuss", 2007),
        ("Mistborn: The Final Empire", "Brandon Sanderson", 2006),
        ("The Way of Kings", "Brandon Sanderson", 2010),
        ("The Lion, the Witch and the Wardrobe", "C.S. Lewis", 1950),
        ("A Wizard of Earthsea", "Ursula K. Le Guin", 1968),
    ],
    "Science Fiction": [
        ("Dune", "Frank Herbert", 1965),
        ("Foundation", "Isaac Asimov", 1951),
        ("I, Robot", "Isaac Asimov", 1950),
        ("Neuromancer", "William Gibson", 1984),
        ("The Martian", "Andy Weir", 2011),
        ("Project Hail Mary", "Andy Weir", 2021),
        ("Ender's Game", "Orson Scott Card", 1985),
        ("The Left Hand of Darkness", "Ursula K. Le Guin", 1969),
        ("The Three-Body Problem", "Liu Cixin", 2008),
        ("Hyperion", "Dan Simmons", 1989),
        ("Snow Crash", "Neal Stephenson", 1992),
        ("The Hitchhiker's Guide to the Galaxy", "Douglas Adams", 1979),
    ],
    "Mystery": [
        ("Murder on the Orient Express", "Agatha Christie", 1934),
        ("And Then There Were None", "Agatha Christie", 1939),
        ("The Murder of Roger Ackroyd", "Agatha Christie", 1926),
        ("The Hound of the Baskervilles", "Arthur Conan Doyle", 1902),
        ("A Study in Scarlet", "Arthur Conan Doyle", 1887),
        ("Gone Girl", "Gillian Flynn", 2012),
        ("The Girl with the Dragon Tattoo", "Stieg Larsson", 2005),
        ("The Da Vinci Code", "Dan Brown", 2003),
        ("Angels and Demons", "Dan Brown", 2000),
        ("The Silent Patient", "Alex Michaelides", 2019),
        ("Big Little Lies", "Liane Moriarty", 2014),
        ("The Big Sleep", "Raymond Chandler", 1939),
    ],
    "Romance": [
        ("Pride and Prejudice", "Jane Austen", 1813),
        ("Sense and Sensibility", "Jane Austen", 1811),
        ("Emma", "Jane Austen", 1815),
        ("Jane Eyre", "Charlotte Bronte", 1847),
        ("Wuthering Heights", "Emily Bronte", 1847),
        ("The Notebook", "Nicholas Sparks", 1996),
        ("Me Before You", "Jojo Moyes", 2012),
        ("Outlander", "Diana Gabaldon", 1991),
        ("The Fault in Our Stars", "John Green", 2012),
        ("Normal People", "Sally Rooney", 2018),
        ("It Ends with Us", "Colleen Hoover", 2016),
        ("The Time Traveler's Wife", "Audrey Niffenegger", 2003),
    ],
    "Classics": [
        ("1984", "George Orwell", 1949),
        ("Animal Farm", "George Orwell", 1945),
        ("To Kill a Mockingbird", "Harper Lee", 1960),
        ("The Great Gatsby", "F. Scott Fitzgerald", 1925),
        ("Crime and Punishment", "Fyodor Dostoevsky", 1866),
        ("The Brothers Karamazov", "Fyodor Dostoevsky", 1880),
        ("War and Peace", "Leo Tolstoy", 1869),
        ("Anna Karenina", "Leo Tolstoy", 1878),
        ("Moby-Dick", "Herman Melville", 1851),
        ("The Catcher in the Rye", "J.D. Salinger", 1951),
        ("One Hundred Years of Solitude", "Gabriel Garcia Marquez", 1967),
        ("Don Quixote", "Miguel de Cervantes", 1605),
    ],
    "Self-Help": [
        ("Atomic Habits", "James Clear", 2018),
        ("The 7 Habits of Highly Effective People", "Stephen R. Covey", 1989),
        ("How to Win Friends and Influence People", "Dale Carnegie", 1936),
        ("Thinking, Fast and Slow", "Daniel Kahneman", 2011),
        ("Deep Work", "Cal Newport", 2016),
        ("Digital Minimalism", "Cal Newport", 2019),
        ("The Power of Habit", "Charles Duhigg", 2012),
        ("Mindset", "Carol S. Dweck", 2006),
        ("Man's Search for Meaning", "Viktor E. Frankl", 1946),
        ("The Subtle Art of Not Giving a F*ck", "Mark Manson", 2016),
        ("Grit", "Angela Duckworth", 2016),
        ("Can't Hurt Me", "David Goggins", 2018),
    ],
    "Business": [
        ("Zero to One", "Peter Thiel", 2014),
        ("The Lean Startup", "Eric Ries", 2011),
        ("Good to Great", "Jim Collins", 2001),
        ("Rich Dad Poor Dad", "Robert T. Kiyosaki", 1997),
        ("The Intelligent Investor", "Benjamin Graham", 1949),
        ("The Hard Thing About Hard Things", "Ben Horowitz", 2014),
        ("Shoe Dog", "Phil Knight", 2016),
        ("The Innovator's Dilemma", "Clayton M. Christensen", 1997),
        ("Built to Last", "Jim Collins", 1994),
        ("Start with Why", "Simon Sinek", 2009),
        ("Leaders Eat Last", "Simon Sinek", 2014),
        ("The Psychology of Money", "Morgan Housel", 2020),
    ],
    "History": [
        ("Sapiens", "Yuval Noah Harari", 2011),
        ("Homo Deus", "Yuval Noah Harari", 2015),
        ("Guns, Germs, and Steel", "Jared Diamond", 1997),
        ("The Silk Roads", "Peter Frankopan", 2015),
        ("Lost Enlightenment", "S. Frederick Starr", 2013),
        ("Genghis Khan and the Making of the Modern World", "Jack Weatherford", 2004),
        ("The Diary of a Young Girl", "Anne Frank", 1947),
        ("The Guns of August", "Barbara W. Tuchman", 1962),
        ("SPQR", "Mary Beard", 2015),
        ("The Rise and Fall of the Third Reich", "William L. Shirer", 1960),
        ("Team of Rivals", "Doris Kearns Goodwin", 2005),
        ("The Great Game", "Peter Hopkirk", 1990),
    ],
    "Science": [
        ("A Brief History of Time", "Stephen Hawking", 1988),
        ("The Universe in a Nutshell", "Stephen Hawking", 2001),
        ("Cosmos", "Carl Sagan", 1980),
        ("Pale Blue Dot", "Carl Sagan", 1994),
        ("The Selfish Gene", "Richard Dawkins", 1976),
        ("The Gene", "Siddhartha Mukherjee", 2016),
        ("The Emperor of All Maladies", "Siddhartha Mukherjee", 2010),
        ("Astrophysics for People in a Hurry", "Neil deGrasse Tyson", 2017),
        ("The Elegant Universe", "Brian Greene", 1999),
        ("Silent Spring", "Rachel Carson", 1962),
        ("Seven Brief Lessons on Physics", "Carlo Rovelli", 2014),
        ("The Immortal Life of Henrietta Lacks", "Rebecca Skloot", 2010),
    ],
    "Programming": [
        ("Clean Code", "Robert C. Martin", 2008),
        ("Clean Architecture", "Robert C. Martin", 2017),
        ("The Pragmatic Programmer", "Andrew Hunt", 1999),
        ("Introduction to Algorithms", "Thomas H. Cormen", 1990),
        ("Grokking Algorithms", "Aditya Bhargava", 2016),
        ("Design Patterns", "Erich Gamma", 1994),
        ("Refactoring", "Martin Fowler", 1999),
        ("Code Complete", "Steve McConnell", 1993),
        ("Designing Data-Intensive Applications", "Martin Kleppmann", 2017),
        ("Fluent Python", "Luciano Ramalho", 2015),
        ("Cracking the Coding Interview", "Gayle Laakmann McDowell", 2008),
        ("Structure and Interpretation of Computer Programs", "Harold Abelson", 1985),
    ],
}

USER_NAMES = [
    "Bobur", "Aziza", "Jasur", "Madina", "Sardor", "Nilufar", "Otabek",
    "Dilnoza", "Javohir", "Kamola", "Rustam", "Shahzoda", "Timur", "Malika",
    "Farrux", "Gulnora", "Alisher", "Sevara", "Bekzod", "Zarina",
    "Emma", "Liam", "Sofia", "Daniel", "Yasmin",
]


def generate(seed=2026):
    rnd = random.Random(seed)
    books = []
    by_category = {}
    i = 1
    for category, items in BOOKS.items():
        by_category[category] = []
        for title, author, year in items:
            book_id = f"B{i:04d}"
            books.append({"id": book_id, "title": title, "author": author,
                          "category": category, "year": year})
            by_category[category].append(book_id)
            i += 1

    categories = list(BOOKS.keys())
    all_ids = [b["id"] for b in books]
    users = []
    for j, name in enumerate(USER_NAMES, start=1):
        favs = rnd.sample(categories, 2)
        history = {}
        target = rnd.randint(6, 14)
        while len(history) < target:
            if rnd.random() < 0.75:
                book_id = rnd.choice(by_category[rnd.choice(favs)])
                rating = rnd.choices([3, 4, 5], weights=[2, 4, 4])[0]
            else:
                book_id = rnd.choice(all_ids)
                rating = rnd.choices([1, 2, 3, 4, 5], weights=[1, 2, 3, 3, 2])[0]
            history.setdefault(book_id, rating)
        users.append({
            "id": f"U{j:03d}",
            "name": name,
            "favorite_categories": favs,
            "history": [{"book_id": b, "rating": r} for b, r in sorted(history.items())],
        })
    return books, users


def main():
    books, users = generate()
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(os.path.join(DATA_DIR, "books.json"), "w", encoding="utf-8") as f:
        json.dump(books, f, indent=2, ensure_ascii=False)
    with open(os.path.join(DATA_DIR, "users.json"), "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2, ensure_ascii=False)
    print(f"Wrote {len(books)} books and {len(users)} users to {DATA_DIR}")


if __name__ == "__main__":
    main()
