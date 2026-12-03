from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from .base import BaseModel


class Book(BaseModel):
    """Model buku (sisi Many dengan ForeignKey ke tabel authors)."""
    __tablename__ = 'books'

    title = Column(String(150), nullable=False, index=True)
    isbn = Column(String(20), unique=True, nullable=False)
    published_year = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    author_id = Column(
        Integer,
        ForeignKey('authors.id', ondelete='RESTRICT'),
        nullable=False,
        index=True,
    )

    author = relationship(
        'Author',
        back_populates='books',
        lazy='joined',
    )

    def __repr__(self):
        return f"<Book(title='{self.title}', isbn='{self.isbn}')>"
    