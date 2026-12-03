from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNoContent, HTTPNotFound
from pyramid.view import view_config

from ..schemas.author import (
    AuthorCreateSchema,
    AuthorSchema,
    AuthorUpdateSchema,
)
from ..services.author import AuthorService


@view_config(route_name='api_v1.authors', request_method='GET', renderer='json')
def get_authors(request):
    """Ambil seluruh author aktif."""
    authors = AuthorService.get_all_authors(request.dbsession)
    return AuthorSchema(many=True).dump(authors)


@view_config(route_name='api_v1.authors', request_method='POST', renderer='json')
def create_author(request):
    """Buat author baru dengan validasi Marshmallow dan cek duplikat email."""
    try:
        payload = request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})

    try:
        author_data = AuthorCreateSchema().load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    if AuthorService.get_author_by_email(request.dbsession, author_data['email']):
        raise HTTPBadRequest(
            json={'errors': {'email': ['Author with this email already exists']}}
        )

    author = AuthorService.create_author(request.dbsession, author_data)
    request.response.status = 201
    return AuthorSchema().dump(author)


@view_config(route_name='api_v1.author', request_method='GET', renderer='json')
def get_author(request):
    """Ambil detail author berdasarkan ID."""
    author_id = int(request.matchdict['id'])
    author = AuthorService.get_author_by_id(request.dbsession, author_id)
    if not author or not author.is_active:
        raise HTTPNotFound(json={'errors': {'author': ['Author not found']}})
    return AuthorSchema().dump(author)


@view_config(route_name='api_v1.author', request_method='PUT', renderer='json')
def update_author(request):
    """Perbarui data author secara parsial."""
    author_id = int(request.matchdict['id'])
    author = AuthorService.get_author_by_id(request.dbsession, author_id)
    if not author or not author.is_active:
        raise HTTPNotFound(json={'errors': {'author': ['Author not found']}})

    try:
        payload = request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})

    try:
        update_data = AuthorUpdateSchema().load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    if 'email' in update_data and update_data['email'] != author.email:
        if AuthorService.get_author_by_email(request.dbsession, update_data['email']):
            raise HTTPBadRequest(
                json={'errors': {'email': ['Author with this email already exists']}}
            )

    updated_author = AuthorService.update_author(request.dbsession, author, update_data)
    return AuthorSchema().dump(updated_author)


@view_config(route_name='api_v1.author', request_method='DELETE')
def delete_author(request):
    """Soft delete author beserta buku aktif miliknya."""
    author_id = int(request.matchdict['id'])
    author = AuthorService.get_author_by_id(request.dbsession, author_id)
    if not author or not author.is_active:
        raise HTTPNotFound(json={'errors': {'author': ['Author not found']}})

    AuthorService.delete_author(request.dbsession, author)
    return HTTPNoContent()