from typing import List, Optional
from ..models.book import Book


class BookService:
    """Service layer untuk logika bisnis entitas Book."""

    @staticmethod
    def get_all_books(dbsession, author_id: Optional[int] = None) -> List[Book]:
        query = dbsession.query(Book).filter(Book.is_active == True)
        if author_id is not None:
            query = query.filter(Book.author_id == author_id)
        return query.all()

    @staticmethod
    def get_book_by_id(dbsession, book_id: int) -> Optional[Book]:
        return dbsession.get(Book, book_id)

    @staticmethod
    def get_book_by_isbn(dbsession, isbn: str) -> Optional[Book]:
        return dbsession.query(Book).filter(Book.isbn == isbn).first()

    @staticmethod
    def create_book(dbsession, book_data: dict) -> Book:
        book = Book(**book_data)
        dbsession.add(book)
        dbsession.flush()
        dbsession.refresh(book)
        return book

    @staticmethod
    def update_book(dbsession, book: Book, update_data: dict) -> Book:
        for field, value in update_data.items():
            setattr(book, field, value)
        dbsession.add(book)
        dbsession.flush()
        dbsession.refresh(book)
        return book

    @staticmethod
    def delete_book(dbsession, book: Book) -> None:
        """Soft delete buku dengan menonaktifkan flag is_active."""
        book.is_active = False
        dbsession.add(book)
        dbsession.flush()
        