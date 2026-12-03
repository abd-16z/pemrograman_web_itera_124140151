import os
import weakref
from dotenv import load_dotenv
from sqlalchemy import engine_from_config
from sqlalchemy.engine import URL
from sqlalchemy.orm import configure_mappers, sessionmaker
import zope.sqlalchemy

# Import seluruh model agar terdaftar ke Base.metadata sebelum configure_mappers
from .author import Author  # noqa: F401
from .book import Book  # noqa: F401

configure_mappers()

_TXN_SESSIONS = weakref.WeakKeyDictionary()


def get_database_url() -> str:
    """Bangun URL koneksi PostgreSQL secara aman dari variabel .env."""
    load_dotenv()
    url = URL.create(
        drivername='postgresql+psycopg2',
        username=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', 'postgres'),
        host=os.getenv('DB_HOST', 'localhost'),
        port=int(os.getenv('DB_PORT', '5432')),
        database=os.getenv('DB_NAME', 'library_api_db'),
    )
    return url.render_as_string(hide_password=False)


def get_engine(settings, prefix='sqlalchemy.'):
    return engine_from_config(settings, prefix)


def get_session_factory(engine):
    factory = sessionmaker()
    factory.configure(bind=engine)
    return factory


def get_tm_session(session_factory, transaction_manager):
    """Dapatkan SQLAlchemy session yang dikelola transaction manager."""
    txn = transaction_manager.get()
    if txn in _TXN_SESSIONS:
        return _TXN_SESSIONS[txn]

    dbsession = session_factory()
    zope.sqlalchemy.register(dbsession, transaction_manager=transaction_manager)
    _TXN_SESSIONS[txn] = dbsession
    return dbsession


def includeme(config):
    """Inisialisasi model dan request.dbsession pada aplikasi Pyramid."""
    settings = config.get_settings()
    settings['tm.manager_hook'] = 'pyramid_tm.explicit_manager'

    config.include('pyramid_tm')
    config.include('pyramid_retry')

    engine = settings.get('dbengine') or get_engine(settings)
    session_factory = get_session_factory(engine)
    config.registry['dbsession_factory'] = session_factory

    config.add_request_method(
        lambda r: get_tm_session(session_factory, r.tm),
        'dbsession',
        reify=True,
    )