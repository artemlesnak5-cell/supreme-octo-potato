# library_manager.py

import sqlite3
from datetime import date
from models import Author, Book, Reader, BookIssue


class LibraryManager:
    def __init__(self, db_name="library.db"):
        self.db_name = db_name
        self.connection = None

    def connect(self):
        self.connection = sqlite3.connect(self.db_name)
        self.connection.row_factory = sqlite3.Row

    def close(self):
        if self.connection:
            self.connection.close()

    def create_tables(self):
        with self.connection:
            cursor = self.connection.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS authors (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    bio TEXT
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS books (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author_id INTEGER NOT NULL,
                    year INTEGER,
                    FOREIGN KEY (author_id) REFERENCES authors(id)
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS readers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS book_issues (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    book_id INTEGER NOT NULL,
                    reader_id INTEGER NOT NULL,
                    issue_date DATE NOT NULL,
                    return_date DATE NULL,
                    FOREIGN KEY (book_id) REFERENCES books(id),
                    FOREIGN KEY (reader_id) REFERENCES readers(id)
                )
            ''')

    def add_author(self, name, bio=None):
        with self.connection:
            cursor = self.connection.cursor()
            cursor.execute(
                "INSERT INTO authors (name, bio) VALUES (?, ?)",
                (name, bio)
            )
            return cursor.lastrowid

    def get_author(self, author_id):
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM authors WHERE id = ?", (author_id,))
        row = cursor.fetchone()
        if row:
            return Author(row["name"], row["bio"], row["id"])
        return None

    def get_all_authors(self):
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM authors ORDER BY name")
        return cursor.fetchall()

    def delete_author(self, author_id):
        cursor = self.connection.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM books WHERE author_id = ?", (author_id,))
        row = cursor.fetchone()
        if row["count"] > 0:
            raise ValueError(f"Невозможно удалить автора: у него есть {row['count']} книг в библиотеке")

        with self.connection:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM authors WHERE id = ?", (author_id,))

    def add_book(self, title, author_id, year):
        with self.connection:
            cursor = self.connection.cursor()
            cursor.execute(
                "INSERT INTO books (title, author_id, year) VALUES (?, ?, ?)",
                (title, author_id, year)
            )
            return cursor.lastrowid

    def get_book(self, book_id):
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM books WHERE id = ?", (book_id,))
        row = cursor.fetchone()
        if row:
            return Book(row["title"], row["author_id"], row["year"], row["id"])
        return None

    def get_all_books(self):
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT books.id, books.title, books.year, authors.name as author_name, authors.id as author_id
            FROM books
            JOIN authors ON books.author_id = authors.id
            ORDER BY authors.name, books.title
        ''')
        return cursor.fetchall()

    def delete_book(self, book_id):
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT COUNT(*) as count FROM book_issues WHERE book_id = ? AND return_date IS NULL",
            (book_id,)
        )
        row = cursor.fetchone()
        if row["count"] > 0:
            raise ValueError(f"Невозможно удалить книгу: она выдана читателю (активных выдач: {row['count']})")

        with self.connection:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))

    def find_books_by_author_name(self, author_name):
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT books.id, books.title, books.year, authors.name as author_name
            FROM books
            JOIN authors ON books.author_id = authors.id
            WHERE authors.name LIKE ?
        ''', (f'%{author_name}%',))
        return cursor.fetchall()

    def display_all_books_with_authors(self):
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT books.id, books.title, books.year, authors.name as author_name
            FROM books
            JOIN authors ON books.author_id = authors.id
            ORDER BY authors.name, books.title
        ''')
        rows = cursor.fetchall()
        if not rows:
            print("В библиотеке нет книг")
            return

        print("\n=== Список всех книг ===")
        for row in rows:
            print(f"{row['id']:>3}. {row['title']} - {row['author_name']} ({row['year']})")
        print()

    def add_reader(self, name, email):
        with self.connection:
            cursor = self.connection.cursor()
            cursor.execute(
                "INSERT INTO readers (name, email) VALUES (?, ?)",
                (name, email)
            )
            return cursor.lastrowid

    def get_reader(self, reader_id):
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM readers WHERE id = ?", (reader_id,))
        row = cursor.fetchone()
        if row:
            return Reader(row["name"], row["email"], row["id"])
        return None

    def get_all_readers(self):
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM readers ORDER BY name")
        return cursor.fetchall()

    def delete_reader(self, reader_id):
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT COUNT(*) as count FROM book_issues WHERE reader_id = ? AND return_date IS NULL",
            (reader_id,)
        )
        row = cursor.fetchone()
        if row["count"] > 0:
            raise ValueError(f"Невозможно удалить читателя: у него есть {row['count']} активных книг")

        with self.connection:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM readers WHERE id = ?", (reader_id,))

    def issue_book_to_reader(self, book_id, reader_id):
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT id FROM book_issues WHERE book_id = ? AND return_date IS NULL",
            (book_id,)
        )
        active = cursor.fetchone()
        if active:
            raise ValueError(f"Книга с id {book_id} уже выдана (issue_id={active['id']})")

        today = date.today().isoformat()
        with self.connection:
            cursor = self.connection.cursor()
            cursor.execute(
                "INSERT INTO book_issues (book_id, reader_id, issue_date) VALUES (?, ?, ?)",
                (book_id, reader_id, today)
            )
            return cursor.lastrowid

    def return_book_from_reader(self, issue_id):
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT return_date FROM book_issues WHERE id = ?",
            (issue_id,)
        )
        row = cursor.fetchone()
        if not row:
            raise ValueError(f"Запись о выдаче с id {issue_id} не найдена")
        if row["return_date"] is not None:
            raise ValueError(f"Книга по выдаче {issue_id} уже возвращена")

        today = date.today().isoformat()
        with self.connection:
            cursor = self.connection.cursor()
            cursor.execute(
                "UPDATE book_issues SET return_date = ? WHERE id = ?",
                (today, issue_id)
            )

    def get_active_issues(self):
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT bi.id, bi.issue_date, bi.return_date,
                   b.title as book_title, b.id as book_id,
                   r.name as reader_name, r.id as reader_id
            FROM book_issues bi
            JOIN books b ON bi.book_id = b.id
            JOIN readers r ON bi.reader_id = r.id
            WHERE bi.return_date IS NULL
            ORDER BY bi.issue_date
        ''')
        return cursor.fetchall()

    def get_issues_by_book(self, book_id):
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT bi.id, bi.issue_date, bi.return_date,
                   r.name as reader_name
            FROM book_issues bi
            JOIN readers r ON bi.reader_id = r.id
            WHERE bi.book_id = ?
            ORDER BY bi.issue_date DESC
        ''', (book_id,))
        return cursor.fetchall()

    def get_issues_by_reader(self, reader_id):
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT bi.id, bi.issue_date, bi.return_date,
                   b.title as book_title
            FROM book_issues bi
            JOIN books b ON bi.book_id = b.id
            WHERE bi.reader_id = ?
            ORDER BY bi.issue_date DESC
        ''', (reader_id,))
        return cursor.fetchall()