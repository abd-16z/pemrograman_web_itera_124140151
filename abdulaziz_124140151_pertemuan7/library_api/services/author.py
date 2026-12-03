from typing import List, Optional
from ..models.author import Author


class AuthorService:
    """Service layer untuk logika bisnis entitas Author."""

    @staticmethod
    def get_all_authors(dbsession) -> List[Author]:
        return dbsession.query(Author).filter(Author.is_active == True).all()

    @staticmethod
    def get_author_by_id(dbsession, author_id: int) -> Optional[Author]:
        return dbsession.get(Author, author_id)

    @staticmethod
    def get_author_by_email(dbsession, email: str) -> Optional[Author]:
        return dbsession.query(Author).filter(Author.email == email).first()

    @staticmethod
    def create_author(dbsession, author_data: dict) -> Author:
        author = Author(**author_data)
        dbsession.add(author)
        dbsession.flush()
        return author

    @staticmethod
    def update_author(dbsession, author: Author, update_data: dict) -> Author:
        for field, value in update_data.items():
            setattr(author, field, value)
        dbsession.add(author)
        dbsession.flush()
        return author

    @staticmethod
    def delete_author(dbsession, author: Author) -> None:
        """Soft delete author beserta seluruh buku aktif miliknya."""
        author.is_active = False
        for book in author.books:
            if book.is_active:
                book.is_active = False
        dbsession.add(author)
        dbsession.flush()
        