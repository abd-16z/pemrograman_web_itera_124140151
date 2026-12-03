from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNoContent, HTTPNotFound
from pyramid.view import view_config

from ..schemas.book import BookCreateSchema, BookSchema, BookUpdateSchema
from ..services.author import AuthorService
from ..services.book import BookService


@view_config(route_name='api_v1.books', request_method='GET', renderer='json')
def get_books(request):
    """Ambil seluruh buku aktif (mendukung query param opsional ?author_id=)."""
    author_id_param = request.params.get('author_id')
    author_id = None
    if author_id_param is not None:
        try:
            author_id = int(author_id_param)
        except ValueError:
            raise HTTPBadRequest(
                json={'errors': {'author_id': ['author_id must be an integer']}}
            )

    books = BookService.get_all_books(request.dbsession, author_id=author_id)
    return BookSchema(many=True).dump(books)


@view_config(route_name='api_v1.books', request_method='POST', renderer='json')
def create_book(request):
    """Buat buku baru dengan validasi relasi author_id dan ISBN unik."""
    try:
        payload = request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})

    try:
        book_data = BookCreateSchema().load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    author = AuthorService.get_author_by_id(request.dbsession, book_data['author_id'])
    if not author or not author.is_active:
        raise HTTPBadRequest(
            json={'errors': {'author_id': ['Author not found or inactive']}}
        )

    if BookService.get_book_by_isbn(request.dbsession, book_data['isbn']):
        raise HTTPBadRequest(
            json={'errors': {'isbn': ['Book with this ISBN already exists']}}
        )

    book = BookService.create_book(request.dbsession, book_data)
    request.response.status = 201
    return BookSchema().dump(book)


@view_config(route_name='api_v1.book', request_method='GET', renderer='json')
def get_book(request):
    """Ambil detail buku berdasarkan ID."""
    book_id = int(request.matchdict['id'])
    book = BookService.get_book_by_id(request.dbsession, book_id)
    if not book or not book.is_active:
        raise HTTPNotFound(json={'errors': {'book': ['Book not found']}})
    return BookSchema().dump(book)


@view_config(route_name='api_v1.book', request_method='PUT', renderer='json')
def update_book(request):
    """Perbarui data buku secara parsial."""
    book_id = int(request.matchdict['id'])
    book = BookService.get_book_by_id(request.dbsession, book_id)
    if not book or not book.is_active:
        raise HTTPNotFound(json={'errors': {'book': ['Book not found']}})

    try:
        payload = request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})

    try:
        update_data = BookUpdateSchema().load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    if 'author_id' in update_data:
        author = AuthorService.get_author_by_id(
            request.dbsession, update_data['author_id']
        )
        if not author or not author.is_active:
            raise HTTPBadRequest(
                json={'errors': {'author_id': ['Author not found or inactive']}}
            )

    updated_book = BookService.update_book(request.dbsession, book, update_data)
    return BookSchema().dump(updated_book)


@view_config(route_name='api_v1.book', request_method='DELETE')
def delete_book(request):
    """Soft delete buku berdasarkan ID."""
    book_id = int(request.matchdict['id'])
    book = BookService.get_book_by_id(request.dbsession, book_id)
    if not book or not book.is_active:
        raise HTTPNotFound(json={'errors': {'book': ['Book not found']}})

    BookService.delete_book(request.dbsession, book)
    return HTTPNoContent()