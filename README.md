# Intelligent Book Recommendation System

**Course:** Data Structures II, Webster University Tashkent
**Student:** Maxammatov Bobirmirzo

A Python + Tkinter app that recommends books from a user's interests, favourite categories, ratings and reading history.
Every data structure and algorithm is written from scratch. The app does not use `dict` for its core storage, `sorted()`, `bisect`, `heapq`, `collections.deque` or any graph library.

| Data structure / algorithm | File | Used for | Complexity |
|---|---|---|---|
| Hash Table (separate chaining, resizes at load factor 0.75) | `src/structures/hash_table.py` | books and users by ID, category and author indexes, graph adjacency, visited sets | O(1) average |
| Merge Sort / Quick Sort | `src/structures/sorting.py` | ranking recommendations, sorting the catalog | O(n log n) |
| Binary Search | `src/structures/binary_search.py` | title search, prefix search, sorted insert | O(log n) |
| Graph (adjacency list) | `src/structures/graph.py` | users ↔ books ("read") and books ↔ books ("similar") | O(V + E) to build |
| BFS (Queue) | `src/structures/graph.py` | finding similar users and candidate books, shortest path | O(V + E) |
| DFS (Stack) | `src/structures/graph.py` | deeper related books, connected components | O(V + E) |
| Queue / Stack (linked list) | `src/structures/linear.py` | used inside BFS and DFS | O(1) |

## How to run (VS Code on a Mac)

1. Open this folder in VS Code (**File → Open Folder… → BookRecommendationSystem**).
2. Open a terminal (**Terminal → New Terminal**) and run:

```bash
python3 main.py
```

There are no packages to install, because the app only uses the Python standard library.

If you see **"Tkinter is not available"**, you're on a Homebrew Python without Tk. Fix it with:

```bash
brew install python-tk
```

You can also install Python from python.org, which already includes Tkinter.

### Other commands

```bash
python3 main.py --cli U001                 # recommendations in the terminal
python3 main.py --benchmark                # performance comparison in the terminal
python3 -m unittest discover tests -v      # run the 32 unit tests
python3 scripts/generate_data.py           # reset the sample data
```

## What's in the app

| Tab | What it shows |
|---|---|
| **Books** | Add, edit and delete books. Search by ID (hash table) or title (binary search; the status bar shows how many comparisons it took). Filter by category, and sort by title, author, year, rating or number of readers using Merge Sort or Quick Sort. |
| **Users & History** | Add, edit and delete users and their favourite categories. Add a book to a user's history with a 1–5 rating, change the rating, or remove the book. |
| **Recommendations** | Pick a user and N to get the top N books. Each one shows its score split into its three parts, which algorithm found it (BFS or DFS), why it was recommended, and a step-by-step trace. |
| **Graph Explorer** | Run BFS or DFS from any user or book with a chosen edge type and depth, find the shortest path between two nodes, and list the connected components. |
| **Performance** | Benchmarks the data structures against a plain list-based version and draws a bar chart. |

Every change is validated (empty fields, invalid years, ratings outside 1–5, duplicate titles, digits in names) and saved to `data/*.json` straight away.

## The recommendation algorithm (`src/core/recommender.py`)

1. **Hash table:** look up the user, their history and their favourite categories. O(1).
2. **Graph:** nodes are users and books.
   - A `read` edge connects a user to a book, with the rating as its weight.
   - A `similar` edge connects two books by the same author, or two books in the same category with close publication years.
3. **BFS** from the user over `read` edges, depth 3:
   - depth 1 = books the user has read (excluded from the results)
   - depth 2 = similar users
   - depth 3 = books those users read, which become the candidates
4. **DFS** from every book the user rated 4 or higher, over `similar` edges, depth 3. This adds more candidates.
5. **Score** each candidate:
   `0.4 × category match + 0.3 × average rating / 5 + 0.3 × similar-user count / max count`
6. **Merge Sort** the candidates by score, highest first, and return the top N.

A new user with no history (cold start) gets the top-rated books in their favourite categories.

## Project structure

```
BookRecommendationSystem/
├── main.py                  entry point (GUI, --cli, --benchmark)
├── data/                    books.json (120 books), users.json (25 users)
├── src/structures/          hash_table, linear (queue/stack), sorting, binary_search, graph
├── src/core/                models, validation, library, recommender, baseline, benchmark
├── gui/app.py               Tkinter interface
├── scripts/generate_data.py sample-data generator
└── tests/                   unit tests
```
