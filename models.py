# models.py

class Author:
    table_name = "authors"
    fields = ("id", "name", "bio")

    def __init__(self, name, bio=None, id=None):
        self.id = id
        self.name = name
        self.bio = bio

    def __repr__(self):
        return f"<Author {self.id}: {self.name}>"


class Book:
    table_name = "books"
    fields = ("id", "title", "author_id", "year")

    def __init__(self, title, author_id, year, id=None):
        self.id = id
        self.title = title
        self.author_id = author_id
        self.year = year

    def __repr__(self):
        return f"<Book {self.id}: {self.title} (author_id={self.author_id}, {self.year})>"


class Reader:
    table_name = "readers"
    fields = ("id", "name", "email")

    def __init__(self, name, email, id=None):
        self.id = id
        self.name = name
        self.email = email

    def __repr__(self):
        return f"<Reader {self.id}: {self.name} ({self.email})>"


class BookIssue:
    table_name = "book_issues"
    fields = ("id", "book_id", "reader_id", "issue_date", "return_date")

    def __init__(self, book_id, reader_id, issue_date, return_date=None, id=None):
        self.id = id
        self.book_id = book_id
        self.reader_id = reader_id
        self.issue_date = issue_date
        self.return_date = return_date

    def __repr__(self):
        return (f"<BookIssue {self.id}: book={self.book_id}, reader={self.reader_id}, "
                f"issued={self.issue_date}, returned={self.return_date}>")