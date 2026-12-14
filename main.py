import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(ROOT, "data")
sys.path.insert(0, ROOT)


def run_cli(user_id, n=10):
    from src.core.library import Library
    from src.core.recommender import Recommender
    lib = Library(DATA_DIR).load()
    result = Recommender(lib).recommend(user_id, n)
    print(f"\nRecommendations for {result.user.name} ({result.user.user_id})\n")
    for line in result.trace:
        print("  " + line)
    print()
    for i, r in enumerate(result.items, start=1):
        print(f"{i:>2}. {r.score:.3f}  {r.book.title}  [{r.book.category}]")
        print(f"      why: {'; '.join(r.reasons)}")
    print(f"\nDone in {result.elapsed_ms:.1f} ms")


def run_benchmark():
    from src.core import benchmark
    rows = benchmark.run_benchmark(progress=print)
    print()
    print(benchmark.format_table(rows))


def main():
    args = sys.argv[1:]
    if args and args[0] == "--cli":
        run_cli(args[1] if len(args) > 1 else "U001")
        return
    if args and args[0] == "--benchmark":
        run_benchmark()
        return
    if not os.path.exists(os.path.join(DATA_DIR, "books.json")):
        from scripts.generate_data import main as generate
        generate()
    try:
        from gui.app import App
    except ImportError as e:
        print("Tkinter is not available in this Python installation.")
        print("On macOS with Homebrew run:  brew install python-tk")
        print("Or install Python from https://www.python.org/downloads/ (includes Tkinter).")
        print(f"(details: {e})")
        sys.exit(1)
    App(DATA_DIR).mainloop()


if __name__ == "__main__":
    main()
