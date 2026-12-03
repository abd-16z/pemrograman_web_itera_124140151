from marshmallow import Schema, fields, validate


class AuthorSummarySchema(Schema):
    """Schema ringkas author untuk ditampilkan bersarang di BookSchema."""
    id = fields.Integer(dump_only=True)
    name = fields.String(dump_only=True)
    email = fields.Email(dump_only=True)


class AuthorSchema(Schema):
    """Schema lengkap untuk validasi & serialisasi Author."""
    id = fields.Integer(dump_only=True)
    name = fields.String(required=True, validate=validate.Length(min=2, max=100))
    email = fields.Email(required=True, validate=validate.Length(max=120))
    bio = fields.String(validate=validate.Length(max=500), allow_none=True)
    is_active = fields.Boolean()
    books = fields.Method('get_active_books', dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    def get_active_books(self, obj):
        return [
            {
                'id': b.id,
                'title': b.title,
                'isbn': b.isbn,
                'published_year': b.published_year,
                'price': b.price,
            }
            for b in (obj.books or [])
            if b.is_active
        ]


class AuthorCreateSchema(AuthorSchema):
    """Schema untuk POST /api/v1/authors."""
    pass


class AuthorUpdateSchema(Schema):
    """Schema untuk PUT parsial /api/v1/authors/{id}."""
    name = fields.String(validate=validate.Length(min=2, max=100))
    email = fields.Email(validate=validate.Length(max=120))
    bio = fields.String(validate=validate.Length(max=500), allow_none=True)
    is_active = fields.Boolean()
    