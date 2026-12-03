import transaction
from pyramid.paster import get_appsettings, setup_logging
from sqlalchemy import engine_from_config

from ..models import get_database_url, get_session_factory, get_tm_session
from ..models.author import Author
from ..models.book import Book


def main():
    config_uri = 'development.ini'
    setup_logging(config_uri)
    settings = get_appsettings(config_uri)
    settings['sqlalchemy.url'] = get_database_url()

    engine = engine_from_config(settings, 'sqlalchemy.')
    session_factory = get_session_factory(engine)

    with transaction.manager:
        dbsession = get_tm_session(session_factory, transaction.manager)

        # 1. Seed Authors
        author_1 = dbsession.query(Author).filter_by(email='martin@cleancode.dev').first()
        if not author_1:
            author_1 = Author(
                name='Robert C. Martin',
                email='martin@cleancode.dev',
                bio='Software engineer and author of Clean Code.',
                is_active=True,
            )
            dbsession.add(author_1)
            dbsession.flush()

        author_2 = dbsession.query(Author).filter_by(email='fowler@refactoring.dev').first()
        if not author_2:
            author_2 = Author(
                name='Martin Fowler',
                email='fowler@refactoring.dev',
                bio='Author and speaker on software architecture.',
                is_active=True,
            )
            dbsession.add(author_2)
            dbsession.flush()

        # 2. Seed Books berelasi dengan Authors
        seed_books = [
            Book(
                title='Clean Code',
                isbn='9780132350884',
                published_year=2008,
                price=450000.0,
                description='A Handbook of Agile Software Craftsmanship.',
                author_id=author_1.id,
                is_active=True,
            ),
            Book(
                title='Refactoring',
                isbn='9780134757599',
                published_year=2018,
                price=520000.0,
                description='Improving the Design of Existing Code.',
                author_id=author_2.id,
                is_active=True,
            ),
        ]

        for book in seed_books:
            if not dbsession.query(Book).filter_by(isbn=book.isbn).first():
                dbsession.add(book)


if __name__ == '__main__':
    main()