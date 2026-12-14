import threading
import tkinter as tk
from tkinter import ttk, messagebox

from src.core.library import Library
from src.core.recommender import Recommender
from src.core.validation import ValidationError, validate_top_n
from src.core import benchmark
from src.structures import binary_search_steps

ACCENT = "#2F5D8A"
BG = "#F4F6F9"


class App(tk.Tk):
    def __init__(self, data_dir):
        super().__init__()
        self.title("Intelligent Book Recommendation System — Data Structures II")
        self.geometry("1180x720")
        self.minsize(980, 600)
        self.configure(bg=BG)

        self.library = Library(data_dir).load()
        self.recommender = Recommender(self.library)

        self._setup_style()
        self._build_header()

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self.books_tab = BooksTab(self.notebook, self)
        self.users_tab = UsersTab(self.notebook, self)
        self.rec_tab = RecommendTab(self.notebook, self)
        self.graph_tab = GraphTab(self.notebook, self)
        self.perf_tab = PerformanceTab(self.notebook, self)
        self.notebook.add(self.books_tab, text="  Books  ")
        self.notebook.add(self.users_tab, text="  Users & History  ")
        self.notebook.add(self.rec_tab, text="  Recommendations  ")
        self.notebook.add(self.graph_tab, text="  Graph Explorer (BFS / DFS)  ")
        self.notebook.add(self.perf_tab, text="  Performance  ")
        self.refresh_all()

    def _setup_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG)
        style.configure("TLabelframe", background=BG)
        style.configure("TLabelframe.Label", background=BG, foreground=ACCENT,
                        font=("Helvetica", 11, "bold"))
        style.configure("Header.TLabel", background=ACCENT, foreground="white",
                        font=("Helvetica", 17, "bold"))
        style.configure("Sub.TLabel", background=ACCENT, foreground="#D6E4F0",
                        font=("Helvetica", 11))
        style.configure("Treeview", rowheight=24, font=("Helvetica", 11))
        style.configure("Treeview.Heading", font=("Helvetica", 11, "bold"))
        style.configure("Accent.TButton", foreground="white", background=ACCENT)
        style.map("Accent.TButton", background=[("active", "#24496D")])

    def _build_header(self):
        header = tk.Frame(self, bg=ACCENT)
        header.pack(fill="x", pady=(0, 10))
        ttk.Label(header, text="Intelligent Book Recommendation System",
                  style="Header.TLabel").pack(anchor="w", padx=16, pady=(10, 0))
        self.stats_var = tk.StringVar()
        ttk.Label(header, textvariable=self.stats_var, style="Sub.TLabel").pack(
            anchor="w", padx=16, pady=(0, 10))

    def data_changed(self):
        try:
            self.library.save()
        except OSError as e:
            messagebox.showerror("Save failed", str(e))
        self.refresh_all()

    def refresh_all(self):
        s = self.library.stats()
        self.stats_var.set(
            f"{s['books']} books  •  {s['users']} users  •  {s['categories']} categories  •  "
            f"{s['ratings']} ratings  •  graph: {s['graph_nodes']} nodes / "
            f"{s['graph_edges']} edges  •  hash table: capacity {s['hash_capacity']}, "
            f"load {s['hash_load_factor']}, longest chain {s['hash_longest_chain']}")
        self.books_tab.refresh()
        self.users_tab.refresh()
        self.rec_tab.refresh_users()
        self.graph_tab.refresh_nodes()

    def user_choices(self):
        return [f"{u.user_id} — {u.name}" for u in self.library.all_users()]

    @staticmethod
    def id_from_choice(choice):
        return choice.split(" — ")[0].strip() if choice else ""


def make_tree(parent, columns, widths, height=18):
    frame = ttk.Frame(parent)
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=height)
    for col, w in zip(columns, widths):
        tree.heading(col, text=col)
        tree.column(col, width=w, anchor="w", stretch=(w > 150))
    vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)
    tree.pack(side="left", fill="both", expand=True)
    vsb.pack(side="right", fill="y")
    tree.tag_configure("odd", background="#EEF2F7")
    return frame, tree


class BooksTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=10)
        self.app = app
        lib = app.library

        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Label(bar, text="Search (ID, title prefix or author):").pack(side="left")
        self.search_var = tk.StringVar()
        entry = ttk.Entry(bar, textvariable=self.search_var, width=30)
        entry.pack(side="left", padx=6)
        entry.bind("<Return>", lambda e: self.refresh())
        ttk.Button(bar, text="Search", command=self.refresh).pack(side="left")
        ttk.Button(bar, text="Clear", command=self._clear).pack(side="left", padx=(4, 16))

        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Label(bar, text="Category:").pack(side="left")
        self.cat_var = tk.StringVar(value="All")
        self.cat_box = ttk.Combobox(bar, textvariable=self.cat_var, width=16, state="readonly")
        self.cat_box.pack(side="left", padx=6)
        self.cat_box.bind("<<ComboboxSelected>>", lambda e: self.refresh())

        ttk.Label(bar, text="Sort by:").pack(side="left", padx=(10, 0))
        self.sort_var = tk.StringVar(value="Title")
        sort_box = ttk.Combobox(bar, textvariable=self.sort_var, width=15, state="readonly",
                                values=list(lib.SORT_KEYS.keys()))
        sort_box.pack(side="left", padx=6)
        sort_box.bind("<<ComboboxSelected>>", lambda e: self.refresh())
        ttk.Label(bar, text="using:").pack(side="left", padx=(6, 6))
        self.algo_var = tk.StringVar(value="Merge Sort")
        algo_box = ttk.Combobox(bar, textvariable=self.algo_var, width=11, state="readonly",
                                values=["Merge Sort", "Quick Sort"])
        algo_box.pack(side="left")
        algo_box.bind("<<ComboboxSelected>>", lambda e: self.refresh())

        cols = ("ID", "Title", "Author", "Category", "Year", "Avg rating", "Readers")
        frame, self.tree = make_tree(self, cols, (70, 330, 190, 130, 60, 90, 70))
        frame.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda e: self._edit())

        bottom = ttk.Frame(self)
        bottom.pack(fill="x", pady=(8, 0))
        ttk.Button(bottom, text="Add book", style="Accent.TButton",
                   command=self._add).pack(side="left")
        ttk.Button(bottom, text="Edit selected", command=self._edit).pack(side="left", padx=6)
        ttk.Button(bottom, text="Delete selected", command=self._delete).pack(side="left")
        self.info_var = tk.StringVar()
        ttk.Label(bottom, textvariable=self.info_var, foreground="#555").pack(side="right")

    def _clear(self):
        self.search_var.set("")
        self.cat_var.set("All")
        self.refresh()

    def refresh(self):
        lib = self.app.library
        self.cat_box["values"] = ["All"] + lib.categories()
        text = self.search_var.get()
        books = lib.search(text)
        how = "all books"
        if text.strip():
            if lib.books.contains(text.strip().upper()):
                how = "hash table lookup by ID — O(1)"
            elif lib.search_title_prefix(text):
                _, steps = binary_search_steps(
                    lib.catalog, " ".join(text.split()).lower(), key=lambda b: b.title_key)
                how = f"binary search on title — {len(steps)} comparisons for {len(lib.catalog)} books"
            else:
                how = "fallback scan of title words / author — O(n)"
        if self.cat_var.get() != "All":
            books = [b for b in books if b.category == self.cat_var.get()]
        books = lib.sorted_books(books, self.sort_var.get(), self.algo_var.get())
        self.tree.delete(*self.tree.get_children())
        for i, b in enumerate(books):
            rating = f"{b.avg_rating:.2f}" if b.rating_count else "—"
            self.tree.insert("", "end", iid=b.book_id, tags=("odd",) if i % 2 else (),
                             values=(b.book_id, b.title, b.author, b.category, b.year,
                                     rating, b.rating_count))
        self.info_var.set(f"{len(books)} shown  •  search: {how}  •  sorted with {self.algo_var.get()}")

    def _selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("No selection", "Please select a book first.")
            return None
        return sel[0]

    def _add(self):
        BookDialog(self.app, None)

    def _edit(self):
        book_id = self._selected()
        if book_id:
            BookDialog(self.app, self.app.library.get_book(book_id))

    def _delete(self):
        book_id = self._selected()
        if not book_id:
            return
        book = self.app.library.get_book(book_id)
        if messagebox.askyesno("Delete book",
                               f'Delete "{book.title}"?\nIt will also be removed from '
                               f"every user's reading history."):
            self.app.library.delete_book(book_id)
            self.app.data_changed()


class BookDialog(tk.Toplevel):
    def __init__(self, app, book):
        super().__init__(app)
        self.app = app
        self.book = book
        self.title("Edit book" if book else "Add book")
        self.resizable(False, False)
        self.configure(bg=BG, padx=16, pady=16)
        self.transient(app)

        self.vars = {}
        fields = [("Title", book.title if book else ""),
                  ("Author", book.author if book else ""),
                  ("Category", book.category if book else ""),
                  ("Year", str(book.year) if book else "")]
        for row, (label, value) in enumerate(fields):
            ttk.Label(self, text=label + ":").grid(row=row, column=0, sticky="w", pady=4)
            var = tk.StringVar(value=value)
            if label == "Category":
                w = ttk.Combobox(self, textvariable=var, width=38,
                                 values=app.library.categories())
            else:
                w = ttk.Entry(self, textvariable=var, width=40)
            w.grid(row=row, column=1, pady=4, padx=(8, 0))
            self.vars[label] = var
        btns = ttk.Frame(self)
        btns.grid(row=5, column=0, columnspan=2, pady=(12, 0), sticky="e")
        ttk.Button(btns, text="Cancel", command=self.destroy).pack(side="right")
        ttk.Button(btns, text="Save", style="Accent.TButton",
                   command=self._save).pack(side="right", padx=6)
        self.bind("<Return>", lambda e: self._save())
        self.grab_set()

    def _save(self):
        lib = self.app.library
        values = [self.vars[k].get() for k in ("Title", "Author", "Category", "Year")]
        try:
            if self.book:
                lib.update_book(self.book.book_id, *values)
            else:
                lib.add_book(*values)
        except ValidationError as e:
            messagebox.showerror("Invalid input", str(e), parent=self)
            return
        self.destroy()
        self.app.data_changed()


class UsersTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=10)
        self.app = app

        left = ttk.LabelFrame(self, text="Users", padding=8)
        left.pack(side="left", fill="both", expand=False)
        frame, self.user_tree = make_tree(left, ("ID", "Name", "Favourite categories", "Read"),
                                          (60, 100, 220, 50), height=20)
        frame.pack(fill="both", expand=True)
        self.user_tree.bind("<<TreeviewSelect>>", lambda e: self._show_history())
        ub = ttk.Frame(left)
        ub.pack(fill="x", pady=(8, 0))
        ttk.Button(ub, text="Add user", style="Accent.TButton",
                   command=lambda: UserDialog(self.app, None)).pack(side="left")
        ttk.Button(ub, text="Edit", command=self._edit_user).pack(side="left", padx=6)
        ttk.Button(ub, text="Delete", command=self._delete_user).pack(side="left")

        right = ttk.LabelFrame(self, text="Reading history", padding=8)
        right.pack(side="left", fill="both", expand=True, padx=(10, 0))
        self.hist_title = tk.StringVar(value="Select a user")
        ttk.Label(right, textvariable=self.hist_title,
                  font=("Helvetica", 12, "bold")).pack(anchor="w", pady=(0, 6))
        frame, self.hist_tree = make_tree(right, ("Book ID", "Title", "Category", "Rating"),
                                          (70, 300, 130, 70), height=14)
        frame.pack(fill="both", expand=True)

        form = ttk.Frame(right)
        form.pack(fill="x", pady=(8, 0))
        ttk.Label(form, text="Book:").pack(side="left")
        self.book_var = tk.StringVar()
        self.book_box = ttk.Combobox(form, textvariable=self.book_var, width=42)
        self.book_box.pack(side="left", padx=6)
        ttk.Label(form, text="Rating (1–5):").pack(side="left")
        self.rating_var = tk.StringVar(value="5")
        ttk.Spinbox(form, from_=1, to=5, textvariable=self.rating_var, width=4).pack(
            side="left", padx=6)
        ttk.Button(form, text="Add / update rating", style="Accent.TButton",
                   command=self._rate).pack(side="left", padx=6)
        ttk.Button(form, text="Remove selected", command=self._remove_hist).pack(side="left")

    def refresh(self):
        lib = self.app.library
        selected = self.user_tree.selection()
        self.user_tree.delete(*self.user_tree.get_children())
        for i, u in enumerate(lib.all_users()):
            self.user_tree.insert("", "end", iid=u.user_id, tags=("odd",) if i % 2 else (),
                                  values=(u.user_id, u.name,
                                          ", ".join(u.favorite_categories), len(u.history)))
        self.book_box["values"] = [f"{b.book_id} — {b.title}" for b in lib.catalog]
        if selected and lib.users.contains(selected[0]):
            self.user_tree.selection_set(selected[0])
        self._show_history()

    def _current_user(self):
        sel = self.user_tree.selection()
        return sel[0] if sel else None

    def _show_history(self):
        self.hist_tree.delete(*self.hist_tree.get_children())
        user_id = self._current_user()
        if not user_id:
            self.hist_title.set("Select a user")
            return
        lib = self.app.library
        user = lib.get_user(user_id)
        rows = lib.user_history(user_id)
        self.hist_title.set(f"{user.name} ({user.user_id}) — {len(rows)} books read")
        for i, (book, rating) in enumerate(rows):
            self.hist_tree.insert("", "end", iid=book.book_id, tags=("odd",) if i % 2 else (),
                                  values=(book.book_id, book.title, book.category, "★" * rating))

    def _rate(self):
        user_id = self._current_user()
        if not user_id:
            messagebox.showinfo("No user", "Select a user on the left first.")
            return
        book_text = self.book_var.get().strip()
        book_id = App.id_from_choice(book_text)
        lib = self.app.library
        if not lib.books.contains(book_id):
            found = lib.find_exact_title(book_text)
            if not found:
                messagebox.showerror("Invalid input", "Choose a book from the list.")
                return
            book_id = found.book_id
        try:
            lib.rate_book(user_id, book_id, self.rating_var.get())
        except ValidationError as e:
            messagebox.showerror("Invalid input", str(e))
            return
        self.app.data_changed()

    def _remove_hist(self):
        user_id = self._current_user()
        sel = self.hist_tree.selection()
        if user_id and sel:
            self.app.library.remove_from_history(user_id, sel[0])
            self.app.data_changed()

    def _edit_user(self):
        user_id = self._current_user()
        if user_id:
            UserDialog(self.app, self.app.library.get_user(user_id))

    def _delete_user(self):
        user_id = self._current_user()
        if not user_id:
            return
        user = self.app.library.get_user(user_id)
        if messagebox.askyesno("Delete user", f"Delete {user.name} and their ratings?"):
            self.app.library.delete_user(user_id)
            self.app.data_changed()


class UserDialog(tk.Toplevel):
    def __init__(self, app, user):
        super().__init__(app)
        self.app = app
        self.user = user
        self.title("Edit user" if user else "Add user")
        self.resizable(False, False)
        self.configure(bg=BG, padx=16, pady=16)
        self.transient(app)
        ttk.Label(self, text="Name:").grid(row=0, column=0, sticky="w")
        self.name_var = tk.StringVar(value=user.name if user else "")
        ttk.Entry(self, textvariable=self.name_var, width=32).grid(row=0, column=1, pady=4, sticky="w")
        ttk.Label(self, text="Favourite categories:").grid(row=1, column=0, sticky="nw", pady=(8, 0))
        box = ttk.Frame(self)
        box.grid(row=1, column=1, sticky="w", pady=(8, 0))
        self.cat_vars = {}
        for i, cat in enumerate(app.library.categories()):
            var = tk.BooleanVar(value=bool(user and cat in user.favorite_categories))
            ttk.Checkbutton(box, text=cat, variable=var).grid(row=i // 2, column=i % 2, sticky="w")
            self.cat_vars[cat] = var
        btns = ttk.Frame(self)
        btns.grid(row=2, column=0, columnspan=2, pady=(12, 0), sticky="e")
        ttk.Button(btns, text="Cancel", command=self.destroy).pack(side="right")
        ttk.Button(btns, text="Save", style="Accent.TButton",
                   command=self._save).pack(side="right", padx=6)
        self.grab_set()

    def _save(self):
        favs = [c for c, v in self.cat_vars.items() if v.get()]
        try:
            if self.user:
                self.app.library.update_user(self.user.user_id, self.name_var.get(), favs)
            else:
                self.app.library.add_user(self.name_var.get(), favs)
        except ValidationError as e:
            messagebox.showerror("Invalid input", str(e), parent=self)
            return
        self.destroy()
        self.app.data_changed()


class RecommendTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=10)
        self.app = app
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Label(bar, text="User:").pack(side="left")
        self.user_var = tk.StringVar()
        self.user_box = ttk.Combobox(bar, textvariable=self.user_var, width=26, state="readonly")
        self.user_box.pack(side="left", padx=6)
        ttk.Label(bar, text="How many:").pack(side="left", padx=(10, 0))
        self.n_var = tk.StringVar(value="10")
        ttk.Spinbox(bar, from_=1, to=50, textvariable=self.n_var, width=5).pack(side="left", padx=6)
        ttk.Button(bar, text="Recommend", style="Accent.TButton",
                   command=self.run).pack(side="left", padx=10)
        self.summary_var = tk.StringVar()
        ttk.Label(bar, textvariable=self.summary_var, foreground="#555").pack(side="left", padx=10)

        cols = ("#", "Title", "Category", "Score", "Category 0.4", "Rating 0.3",
                "Similar 0.3", "Found by", "Why")
        frame, self.tree = make_tree(self, cols, (35, 240, 120, 60, 100, 90, 90, 85, 330), height=12)
        frame.pack(fill="both", expand=True)

        trace_box = ttk.LabelFrame(self, text="How the algorithm worked (step by step)", padding=8)
        trace_box.pack(fill="x", pady=(10, 0))
        self.trace = tk.Text(trace_box, height=8, wrap="word", font=("Menlo", 11),
                             bg="white", relief="flat")
        self.trace.pack(fill="x")

    def refresh_users(self):
        choices = self.app.user_choices()
        self.user_box["values"] = choices
        if choices and self.user_var.get() not in choices:
            self.user_var.set(choices[0])

    def run(self):
        user_id = App.id_from_choice(self.user_var.get())
        try:
            n = validate_top_n(self.n_var.get())
            result = self.app.recommender.recommend(user_id, n)
        except ValidationError as e:
            messagebox.showerror("Invalid input", str(e))
            return
        self.tree.delete(*self.tree.get_children())
        for i, r in enumerate(result.items, start=1):
            self.tree.insert("", "end", tags=("odd",) if i % 2 == 0 else (), values=(
                i, r.book.title, r.book.category, f"{r.score:.3f}",
                f"{0.4 * r.category_match:.2f}", f"{0.3 * r.rating_part:.2f}",
                f"{0.3 * r.similar_part:.2f}", "+".join(r.sources), "; ".join(r.reasons)))
        self.summary_var.set(
            f"{len(result.similar_users)} similar users  •  {result.total_candidates} candidates  •  "
            f"{result.elapsed_ms:.1f} ms")
        self.trace.delete("1.0", "end")
        self.trace.insert("end", "\n".join(result.trace))
        if result.similar_users:
            names = [self.app.library.users.get(u).name for u in result.similar_users[:12]]
            self.trace.insert("end", "\n\nSimilar users found by BFS: " + ", ".join(names)
                              + (" ..." if len(result.similar_users) > 12 else ""))


class GraphTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=10)
        self.app = app
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Label(bar, text="Start node:").pack(side="left")
        self.start_var = tk.StringVar()
        self.start_box = ttk.Combobox(bar, textvariable=self.start_var, width=40)
        self.start_box.pack(side="left", padx=6)
        ttk.Label(bar, text="Algorithm:").pack(side="left", padx=(8, 0))
        self.algo_var = tk.StringVar(value="BFS")
        ttk.Combobox(bar, textvariable=self.algo_var, width=6, state="readonly",
                     values=["BFS", "DFS"]).pack(side="left", padx=6)
        ttk.Label(bar, text="Edges:").pack(side="left")
        self.kind_var = tk.StringVar(value="read (user–book)")
        ttk.Combobox(bar, textvariable=self.kind_var, width=20, state="readonly",
                     values=["read (user–book)", "similar (book–book)", "all"]).pack(side="left", padx=6)
        ttk.Label(bar, text="Max depth:").pack(side="left")
        self.depth_var = tk.StringVar(value="2")
        ttk.Spinbox(bar, from_=1, to=10, textvariable=self.depth_var, width=4).pack(side="left", padx=6)
        ttk.Button(bar, text="Run", style="Accent.TButton", command=self.run).pack(side="left", padx=6)

        bar2 = ttk.Frame(self)
        bar2.pack(fill="x", pady=(0, 8))
        ttk.Label(bar2, text="Shortest path to:").pack(side="left")
        self.goal_var = tk.StringVar()
        self.goal_box = ttk.Combobox(bar2, textvariable=self.goal_var, width=40)
        self.goal_box.pack(side="left", padx=6)
        ttk.Button(bar2, text="Find path (BFS)", command=self.path).pack(side="left", padx=6)
        ttk.Button(bar2, text="Connected components (DFS)",
                   command=self.components).pack(side="left", padx=6)

        self.output = tk.Text(self, wrap="word", font=("Menlo", 11), bg="white", relief="flat")
        self.output.pack(fill="both", expand=True)

    def refresh_nodes(self):
        lib = self.app.library
        nodes = [f"U:{u.user_id} — {u.name}" for u in lib.all_users()] + \
                [f"B:{b.book_id} — {b.title}" for b in lib.catalog]
        self.start_box["values"] = nodes
        self.goal_box["values"] = nodes
        if not self.start_var.get() and nodes:
            self.start_var.set(nodes[0])

    def _label(self, node):
        lib = self.app.library
        if node.startswith("U:"):
            u = lib.users.get(node[2:])
            return f"[user] {u.name}" if u else node
        b = lib.books.get(node[2:])
        return f"[book] {b.title}" if b else node

    def _kinds(self):
        k = self.kind_var.get()
        if k.startswith("read"):
            return ("read",)
        if k.startswith("similar"):
            return ("similar",)
        return None

    def _write(self, text):
        self.output.delete("1.0", "end")
        self.output.insert("end", text)

    def run(self):
        node = App.id_from_choice(self.start_var.get())
        g = self.app.library.graph()
        if not g.has_node(node):
            messagebox.showerror("Invalid input", "Choose a start node from the list.")
            return
        try:
            depth = int(self.depth_var.get())
            if depth < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid input", "Max depth must be a positive whole number.")
            return
        kinds = self._kinds()
        algo = self.algo_var.get()
        order = g.bfs(node, depth, kinds) if algo == "BFS" else g.dfs(node, depth, kinds)
        lines = [f"{algo} from {self._label(node)}  (edges: {self.kind_var.get()}, "
                 f"max depth {depth}) — visited {len(order)} nodes", ""]
        if algo == "BFS":
            lines.append("BFS uses a QUEUE: it visits every node at depth 1, then depth 2, ...")
        else:
            lines.append("DFS uses a STACK: it follows one branch as deep as it can, then backtracks.")
        lines.append("")
        for i, (n, d) in enumerate(order, start=1):
            lines.append(f"{i:>4}. {'    ' * d}depth {d}: {self._label(n)}")
        self._write("\n".join(lines))

    def path(self):
        start = App.id_from_choice(self.start_var.get())
        goal = App.id_from_choice(self.goal_var.get())
        g = self.app.library.graph()
        if not (g.has_node(start) and g.has_node(goal)):
            messagebox.showerror("Invalid input", "Choose both nodes from the lists.")
            return
        p = g.shortest_path(start, goal, self._kinds())
        if not p:
            self._write("No path between these nodes with the selected edge type.")
            return
        self._write(f"Shortest path ({len(p) - 1} edges, found with BFS):\n\n" +
                    "\n   ↓\n".join(self._label(n) for n in p))

    def components(self):
        g = self.app.library.graph()
        comps = g.connected_components(kinds=("similar",),
                                       node_filter=lambda n: n.startswith("B:"))
        comps = sorted(comps, key=len, reverse=True)
        lines = [f"Book groups linked by 'similar' edges (DFS connected components): "
                 f"{len(comps)} groups", ""]
        for i, c in enumerate(comps, start=1):
            cats = sorted({self.app.library.books.get(n[2:]).category for n in c})
            lines.append(f"Group {i}: {len(c)} books — {', '.join(cats)}")
        self._write("\n".join(lines))


class PerformanceTab(ttk.Frame):
    SERIES = [
        ("Find by ID (300×)", "id_hash_ms", "id_linear_ms", "Hash table", "Linear search"),
        ("Find by title (300×)", "title_binary_ms", "title_linear_ms", "Binary search", "Linear search"),
        ("Sort catalog", "sort_merge_ms", "sort_insertion_ms", "Merge sort", "Insertion sort"),
        ("Recommend (5 users)", "rec_graph_ms", "rec_brute_ms", "Graph + BFS/DFS", "Brute force lists"),
    ]

    def __init__(self, parent, app):
        super().__init__(parent, padding=10)
        self.app = app
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 8))
        self.run_btn = ttk.Button(bar, text="Run benchmark", style="Accent.TButton",
                                  command=self.run)
        self.run_btn.pack(side="left")
        self.status = tk.StringVar(value="Compares our data structures with a plain list-based "
                                         "approach on 500 – 4000 books (takes ~10 seconds).")
        ttk.Label(bar, textvariable=self.status, foreground="#555").pack(side="left", padx=10)

        self.canvas = tk.Canvas(self, bg="white", height=330, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.table = tk.Text(self, height=9, font=("Menlo", 10), bg="white", relief="flat")
        self.table.pack(fill="x", pady=(8, 0))

    def run(self):
        self.run_btn.state(["disabled"])

        def work():
            try:
                rows = benchmark.run_benchmark(
                    progress=lambda msg: self.after(0, self.status.set, msg))
                self.after(0, self._show, rows)
            except Exception as e:
                self.after(0, self.status.set, f"Benchmark failed: {e}")
                self.after(0, lambda: self.run_btn.state(["!disabled"]))

        threading.Thread(target=work, daemon=True).start()

    def _show(self, rows):
        self.run_btn.state(["!disabled"])
        self.status.set("Done. Lower is better. Bars show the largest dataset "
                        f"({rows[-1]['n']} books, {rows[-1]['users']} users).")
        self.table.delete("1.0", "end")
        self.table.insert("end", benchmark.format_table(rows))
        self._draw(rows[-1])

    def _draw(self, row):
        c = self.canvas
        c.delete("all")
        c.update_idletasks()
        w = max(c.winfo_width(), 900)
        panel_w = w / 4
        top, bottom = 60, 280
        for i, (title, fast_key, slow_key, fast_name, slow_name) in enumerate(self.SERIES):
            x0 = i * panel_w
            fast, slow = row[fast_key], row[slow_key]
            peak = max(fast, slow) or 1
            c.create_text(x0 + panel_w / 2, 16, text=title, font=("Helvetica", 12, "bold"))
            for j, (val, name, color) in enumerate(((fast, fast_name, ACCENT),
                                                     (slow, slow_name, "#C8553D"))):
                bx = x0 + panel_w * (0.2 + 0.35 * j)
                bw = panel_w * 0.25
                h = (bottom - top) * val / peak
                c.create_rectangle(bx, bottom - h, bx + bw, bottom, fill=color, outline="")
                c.create_text(bx + bw / 2, bottom - h - 10, text=f"{val:.1f} ms",
                              font=("Helvetica", 10))
                c.create_text(bx + bw / 2, bottom + 14, text=name, font=("Helvetica", 10),
                              width=panel_w * 0.4)
            speedup = slow / fast if fast else 0
            c.create_text(x0 + panel_w / 2, bottom + 42, text=f"{speedup:.0f}× faster",
                          font=("Helvetica", 12, "bold"), fill=ACCENT)
