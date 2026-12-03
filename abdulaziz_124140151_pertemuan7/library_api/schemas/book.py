from marshmallow import Schema, fields, validate
from .author import AuthorSummarySchema


class BookSchema(Schema):
    """Schema lengkap untuk validasi & serialisasi Book beserta relasi Author."""
    id = fields.Integer(dump_only=True)
    title = fields.String(required=True, validate=validate.Length(min=2, max=150))
    isbn = fields.String(required=True, validate=validate.Length(min=10, max=20))
    published_year = fields.Integer(
        required=True,
        validate=validate.Range(min=1450, max=2026),
    )
    price = fields.Float(required=True, validate=validate.Range(min=0.01))
    description = fields.String(validate=validate.Length(max=500), allow_none=True)
    author_id = fields.Integer(required=True, validate=validate.Range(min=1))
    author = fields.Nested(AuthorSummarySchema, dump_only=True)
    is_active = fields.Boolean()
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class BookCreateSchema(BookSchema):
    """Schema untuk POST /api/v1/books."""
    pass


class BookUpdateSchema(Schema):
    """Schema untuk PUT parsial /api/v1/books/{id} (ISBN tidak dapat diubah)."""
    title = fields.String(validate=validate.Length(min=2, max=150))
    published_year = fields.Integer(validate=validate.Range(min=1450, max=2026))
    price = fields.Float(validate=validate.Range(min=0.01))
    description = fields.String(validate=validate.Length(max=500), allow_none=True)
    author_id = fields.Integer(validate=validate.Range(min=1))
    is_active = fields.Boolean()