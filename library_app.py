import json
import os
import tkinter as tk
from tkinter import ttk, messagebox

DATA_FILE = "books.json"

# ---------- OOP Model ----------
class Book:
    def __init__(self, id, title, author, isbn, total, available):
        self.id = id
        self.title = title
        self.author = author
        self.isbn = isbn
        self.total = int(total)
        self.available = int(available)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "author": self.author,
            "isbn": self.isbn,
            "total": self.total,
            "available": self.available
        }

# ---------- Storage ----------
class BookManager:
    def __init__(self, path=DATA_FILE):
        self.path = path
        self.books = []
        self._load()

    def _load(self):
        if not os.path.exists(self.path):
            with open(self.path, "w") as f:
                json.dump([], f)

        try:
            with open(self.path, "r") as f:
                data = json.load(f)
                self.books = [Book(**b) for b in data]
        except:
            self.books = []
            with open(self.path, "w") as f:
                json.dump([], f)

    def _save(self):
        with open(self.path, "w") as f:
            json.dump([b.to_dict() for b in self.books], f, indent=4)

    def _next_id(self):
        if not self.books:
            return 1
        return max(b.id for b in self.books) + 1

    def add_book(self, title, author, isbn, total):
        for b in self.books:
            if isbn and b.isbn == isbn:
                return False, "ISBN already exists"

        book = Book(self._next_id(), title, author, isbn, total, total)
        self.books.append(book)
        self._save()
        return True, "Book Added"

    def get_all(self):
        return [b.to_dict() for b in self.books]

    def find_by_id(self, book_id):
        for b in self.books:
            if b.id == book_id:
                return b
        return None

    def update_book(self, book_id, title, author, isbn, total, available):
        book = self.find_by_id(book_id)
        if not book:
            return False, "Book not found"

        for b in self.books:
            if isbn and isbn != book.isbn and b.isbn == isbn:
                return False, "ISBN already exists"

        book.title = title
        book.author = author
        book.isbn = isbn
        book.total = int(total)
        book.available = min(book.total, int(available))
        self._save()
        return True, "Updated"

    def delete_book(self, book_id):
        book = self.find_by_id(book_id)
        if not book:
            return False, "Not found"
        self.books.remove(book)
        self._save()
        return True, "Deleted"

    def search(self, keyword):
        key = keyword.lower()
        return [
            b.to_dict() for b in self.books
            if key in b.title.lower() or key in b.author.lower() or key in (b.isbn or "").lower()
        ]

    def issue_book(self, book_id):
        book = self.find_by_id(book_id)
        if not book:
            return False, "Not found"
        if book.available <= 0:
            return False, "No copies available"
        book.available -= 1
        self._save()
        return True, "Issued"

    def return_book(self, book_id):
        book = self.find_by_id(book_id)
        if not book:
            return False, "Not found"
        if book.available < book.total:
            book.available += 1
            self._save()
            return True, "Returned"
        return False, "All copies already returned"


# ---------- GUI ----------
class LibraryGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management")
        self.root.geometry("1000x650")
        self.manager = BookManager()

        tk.Label(root, text="Library Management System", font=("Arial", 22, "bold")).pack(pady=10)

        frm = tk.Frame(root)
        frm.pack(padx=10, pady=5, fill="x")

        tk.Label(frm, text="Title").grid(row=0, column=0)
        self.e_title = tk.Entry(frm, width=30)
        self.e_title.grid(row=0, column=1)

        tk.Label(frm, text="Author").grid(row=0, column=2)
        self.e_author = tk.Entry(frm, width=25)
        self.e_author.grid(row=0, column=3)

        tk.Label(frm, text="ISBN").grid(row=1, column=0)
        self.e_isbn = tk.Entry(frm, width=30)
        self.e_isbn.grid(row=1, column=1)

        tk.Label(frm, text="Total Qty").grid(row=1, column=2)
        self.e_total = tk.Entry(frm, width=10)
        self.e_total.grid(row=1, column=3)
        self.e_total.insert(0, "1")

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=8)

        tk.Button(btn_frame, text="Add Book", command=self.add_book).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="Update Selected", command=self.update_selected).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="Delete Selected", command=self.delete_selected).grid(row=0, column=2, padx=5)
        tk.Button(btn_frame, text="Issue Selected", command=self.issue_selected).grid(row=0, column=3, padx=5)
        tk.Button(btn_frame, text="Return Selected", command=self.return_selected).grid(row=0, column=4, padx=5)

        self.e_search = tk.Entry(btn_frame, width=30)
        self.e_search.grid(row=1, column=0, columnspan=2, pady=10)
        tk.Button(btn_frame, text="Search", command=self.search).grid(row=1, column=2)
        tk.Button(btn_frame, text="Show All", command=self.show_all).grid(row=1, column=3)

        cols = ("ID", "Title", "Author", "ISBN", "Total", "Available")
        self.tree = ttk.Treeview(root, columns=cols, show="headings", height=18)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120)

        self.tree.column("Title", width=250)
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        self.show_all()

    def show_all(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for b in self.manager.get_all():
            self.tree.insert("", "end", values=(b["id"], b["title"], b["author"], b["isbn"], b["total"], b["available"]))

    def add_book(self):
        t = self.e_title.get().strip()
        a = self.e_author.get().strip()
        i = self.e_isbn.get().strip()
        q = self.e_total.get().strip()

        if not t or not a:
            messagebox.showwarning("Missing", "Title & Author required")
            return

        ok, msg = self.manager.add_book(t, a, i, int(q))
        messagebox.showinfo("Info", msg)
        self.show_all()

    def on_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return

        item = self.tree.item(sel[0])["values"]
        self.e_title.delete(0, tk.END)
        self.e_title.insert(0, item[1])

        self.e_author.delete(0, tk.END)
        self.e_author.insert(0, item[2])

        self.e_isbn.delete(0, tk.END)
        self.e_isbn.insert(0, item[3])

        self.e_total.delete(0, tk.END)
        self.e_total.insert(0, item[4])

    def get_id(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return int(self.tree.item(sel[0])["values"][0])

    def update_selected(self):
        idd = self.get_id()
        if not idd:
            return messagebox.showwarning("Select", "Select a book")

        t = self.e_title.get()
        a = self.e_author.get()
        i = self.e_isbn.get()
        total = int(self.e_total.get())

        book = self.manager.find_by_id(idd)
        ok, msg = self.manager.update_book(idd, t, a, i, total, book.available)
        messagebox.showinfo("Info", msg)
        self.show_all()

    def delete_selected(self):
        idd = self.get_id()
        if not idd:
            return messagebox.showwarning("Select", "Select book")

        ok, msg = self.manager.delete_book(idd)
        messagebox.showinfo("Info", msg)
        self.show_all()

    def search(self):
        key = self.e_search.get().strip()
        res = self.manager.search(key)

        for i in self.tree.get_children():
            self.tree.delete(i)

        for b in res:
            self.tree.insert("", "end", values=(b["id"], b["title"], b["author"], b["isbn"], b["total"], b["available"]))

    def issue_selected(self):
        idd = self.get_id()
        if not idd:
            return messagebox.showwarning("Select", "Select book")

        ok, msg = self.manager.issue_book(idd)
        messagebox.showinfo("Info", msg)
        self.show_all()

    def return_selected(self):
        idd = self.get_id()
        if not idd:
            return messagebox.showwarning("Select", "Select book")

        ok, msg = self.manager.return_book(idd)
        messagebox.showinfo("Info", msg)
        self.show_all()


# ---------- MAIN ----------
if __name__ == "__main__":
    root = tk.Tk()
    LibraryGUI(root)
    root.mainloop()
