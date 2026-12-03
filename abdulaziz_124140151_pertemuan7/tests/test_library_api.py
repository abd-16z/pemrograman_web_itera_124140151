from library_api.models.author import Author
from library_api.models.book import Book


def test_author_book_model_relationship(dbsession):
    """Menguji relasi One-to-Many antara model Author dan Book."""
    author = Author(
        name='Kent Beck',
        email='kent@tdd.dev',
        bio='Creator of Extreme Programming and TDD.',
    )
    dbsession.add(author)
    dbsession.flush()

    book = Book(
        title='Test Driven Development',
        isbn='9780321146533',
        published_year=2002,
        price=380000.0,
        author_id=author.id,
    )
    dbsession.add(book)
    dbsession.flush()

    assert author.id is not None
    assert book.id is not None
    assert book.author.email == 'kent@tdd.dev'
    assert len(author.books) == 1
    assert author.books[0].title == 'Test Driven Development'


def test_authors_crud_endpoints(testapp):
    """Menguji POST, GET list, GET detail, PUT, dan DELETE pada /api/v1/authors."""
    # 1. CREATE (POST)
    create_res = testapp.post_json(
        '/api/v1/authors',
        {
            'name': 'Andrea Hirata',
            'email': 'andrea@belitung.id',
            'bio': 'Penulis novel Indonesia.',
        },
        status=201,
    )
    created = create_res.json
    author_id = created['id']
    assert created['name'] == 'Andrea Hirata'
    assert created['is_active'] is True

    # 2. Validasi duplikat email (400)
    dup_res = testapp.post_json(
        '/api/v1/authors',
        {'name': 'Duplikat', 'email': 'andrea@belitung.id'},
        status=400,
    )
    assert 'email' in dup_res.json['errors']

    # 3. READ ALL (GET)
    list_res = testapp.get('/api/v1/authors', status=200)
    assert any(a['id'] == author_id for a in list_res.json)

    # 4. READ DETAIL (GET /{id})
    detail_res = testapp.get(f'/api/v1/authors/{author_id}', status=200)
    assert detail_res.json['email'] == 'andrea@belitung.id'

    # 5. UPDATE (PUT /{id})
    update_res = testapp.put_json(
        f'/api/v1/authors/{author_id}',
        {'bio': 'Penulis Laskar Pelangi.'},
        status=200,
    )
    assert update_res.json['bio'] == 'Penulis Laskar Pelangi.'

    # 6. DELETE (Soft Delete)
    testapp.delete(f'/api/v1/authors/{author_id}', status=204)
    testapp.get(f'/api/v1/authors/{author_id}', status=404)


def test_books_crud_and_validation_endpoints(testapp):
    """Menguji CRUD /api/v1/books beserta validasi relasi author_id & Marshmallow."""
    # Siapkan author aktif terlebih dahulu
    author_res = testapp.post_json(
        '/api/v1/authors',
        {'name': 'Pramoedya Ananta Toer', 'email': 'pram@sastra.id'},
        status=201,
    )
    author_id = author_res.json['id']

    # 1. CREATE BOOK (POST)
    create_res = testapp.post_json(
        '/api/v1/books',
        {
            'title': 'Bumi Manusia',
            'isbn': '9789799731234',
            'published_year': 1980,
            'price': 125000.0,
            'description': 'Tetralogi Buru bagian pertama.',
            'author_id': author_id,
        },
        status=201,
    )
    book = create_res.json
    book_id = book['id']
    assert book['title'] == 'Bumi Manusia'
    assert book['author']['id'] == author_id
    assert book['author']['name'] == 'Pramoedya Ananta Toer'

    # 2. Validasi Marshmallow: harga negatif & author_id tidak ada (400)
    bad_price = testapp.post_json(
        '/api/v1/books',
        {
            'title': 'Invalid Book',
            'isbn': '9780000000001',
            'published_year': 2020,
            'price': -10,
            'author_id': author_id,
        },
        status=400,
    )
    assert 'price' in bad_price.json['errors']

    bad_author = testapp.post_json(
        '/api/v1/books',
        {
            'title': 'Ghost Author Book',
            'isbn': '9780000000002',
            'published_year': 2020,
            'price': 50000,
            'author_id': 99999,
        },
        status=400,
    )
    assert 'author_id' in bad_author.json['errors']

    # 3. READ ALL + Filter by author_id (GET)
    filtered = testapp.get(f'/api/v1/books?author_id={author_id}', status=200)
    assert len(filtered.json) == 1
    assert filtered.json[0]['id'] == book_id

    # 4. UPDATE (PUT)
    updated = testapp.put_json(
        f'/api/v1/books/{book_id}',
        {'price': 135000.0},
        status=200,
    )
    assert updated.json['price'] == 135000.0

    # 5. DELETE (Soft Delete)
    testapp.delete(f'/api/v1/books/{book_id}', status=204)
    testapp.get(f'/api/v1/books/{book_id}', status=404)