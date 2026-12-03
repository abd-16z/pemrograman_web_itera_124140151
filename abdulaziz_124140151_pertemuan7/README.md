# Tugas Praktikum Pemrograman Web - Pertemuan 7 (Pyramid Framework)
**Mata Kuliah:** Praktikum Pengembangan Aplikasi Web (PAW)  
**Topik:** Pyramid Framework (RESTful API Library: Author & Book)

## Identitas Mahasiswa
- **Nama** : Abdul Aziz
- **NIM** : 124140151
- **Kelas Praktikum** : RB

---

## Struktur Direktori
```text
abdulaziz_124140151_pertemuan7/
├── .gitignore
├── MANIFEST.in
├── README.md
├── development.ini
├── production.ini
├── testing.ini
├── pyproject.toml
├── docs/
│   ├── Screenshot 2026-12-03 155720.png
│   ├── Screenshot 2026-12-03 155758.png
│   ├── Screenshot 2026-12-03 155955.png
│   ├── Screenshot 2026-12-03 160022.png
│   ├── Screenshot 2026-12-03 160057.png
│   ├── Screenshot 2026-12-03 160133.png
│   ├── Screenshot 2026-12-03 160152.png
│   ├── Screenshot 2026-12-03 160217.png
│   ├── Screenshot 2026-12-03 160236.png
│   ├── Screenshot 2026-12-03 160252.png
│   ├── Screenshot 2026-12-03 160459.png
│   ├── Screenshot 2026-12-03 160525.png
│   └── Screenshot 2026-12-03 160744.png
├── library_api/
│   ├── __init__.py
│   ├── pshell.py
│   ├── routes.py
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   │       ├── 20261203_d6a233bfe17f.py
│   │       └── README.txt
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── meta.py
│   │   ├── author.py
│   │   └── book.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── author.py
│   │   └── book.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── author.py
│   │   └── book.py
│   ├── scripts/
│   │   ├── __init__.py
│   │   └── initialize_db.py
│   ├── static/
│   ├── templates/
│   └── views/
│       ├── __init__.py
│       ├── author.py
│       ├── book.py
│       ├── cors.py
│       ├── default.py
│       └── notfound.py
└── tests/
    ├── __init__.py
    ├── conftest.py
    └── test_library_api.py
```

---

## Deskripsi Program & Konsep Arsitektur

Program ini merupakan aplikasi **RESTful API** berbasis **Pyramid Web Framework** yang mengelola data perpustakaan (**Author** dan **Book**) dengan arsitektur berlapis (*Models*, *Schemas*, *Services*, *Views*). Seluruh data disimpan di database relasional melalui **SQLAlchemy ORM**, migrasi skema tabel dikelola oleh **Alembic**, validasi & serialisasi JSON menggunakan **Marshmallow**, serta dilengkapi pengujian otomatis menggunakan **Pytest**.

### 1. Model Data ORM (`library_api/models/author.py` & `library_api/models/book.py`)
- Memetakan entitas basis data dengan relasi **One-to-Many** antara `Author` dan `Book` (turunan dari `BaseModel` di `library_api/models/base.py`).
- **Model `Author`**: Kolom `id` (PK), `name` (String, Not Null, Indexed), `email` (String, Unique, Not Null), `bio` (Text, Nullable), `is_active` (Boolean, Default True), serta relasi `books` (`lazy='selectin'`).
- **Model `Book`**: Kolom `id` (PK), `title` (String, Not Null, Indexed), `isbn` (String, Unique, Not Null), `published_year` (Integer, Not Null), `price` (Float, Not Null), `description` (Text, Nullable), `is_active` (Boolean, Default True), dan `author_id` (`ForeignKey('authors.id', ondelete='RESTRICT')`) dengan relasi `author` (`lazy='joined'`).

### 2. Validasi & Serialisasi Marshmallow (`library_api/schemas/author.py` & `library_api/schemas/book.py`)
- `AuthorCreateSchema`, `AuthorUpdateSchema`, `AuthorSchema`: Memvalidasi panjang `name`, format `email`, panjang `bio`, serta menyaring hanya buku aktif pada field `books`.
- `BookCreateSchema`, `BookUpdateSchema`, `BookSchema`: Memvalidasi `title`, `isbn` (10–20 karakter), `published_year` (1450–2026), `price` (> 0), `author_id` (>= 1), serta menyertakan ringkasan `author` (`AuthorSummarySchema`). Pada `BookUpdateSchema`, field `isbn` tidak disertakan agar ISBN tidak dapat diubah.

### 3. Service Layer (`library_api/services/author.py` & `library_api/services/book.py`)
- Memisahkan logika bisnis dan query database dari view controller.
- Mendukung filter buku berdasarkan `author_id`, pengecekan duplikasi `email` / `isbn`, serta **soft delete** (`is_active = False`). Menghapus author otomatis menonaktifkan seluruh buku aktif milik author tersebut.

### 4. URL Dispatch, Views & CORS (`library_api/routes.py`, `library_api/views/`)
- Mendaftarkan rute `/api/v1/authors`, `/api/v1/authors/{id:\d+}`, `/api/v1/books`, dan `/api/v1/books/{id:\d+}`.
- Mengembalikan HTTP `400 Bad Request` untuk payload JSON tidak valid, error validasi Marshmallow, atau duplikasi data unik (`email`/`isbn`), serta HTTP `404 Not Found` (`notfound.py`) jika resource tidak ditemukan.
- Mendukung header **CORS** melalui `NewResponse` subscriber di `__init__.py` dan handler `OPTIONS` di `views/cors.py`.

---

## Daftar Endpoint API

### 1. Endpoint Author (`/api/v1/authors`)
| Method | URL | Status Code | Deskripsi |
|---|---|---|---|
| GET | `/api/v1/authors` | 200 OK | Mengambil seluruh daftar author aktif |
| GET | `/api/v1/authors/{id}` | 200 OK / 404 Not Found | Mengambil detail 1 author berdasarkan ID |
| POST | `/api/v1/authors` | 201 Created / 400 Bad Request | Menambahkan author baru (validasi & cek duplikat email) |
| PUT | `/api/v1/authors/{id}` | 200 OK / 400 / 404 | Memperbarui data author secara parsial |
| DELETE | `/api/v1/authors/{id}` | 204 No Content / 404 Not Found | Soft delete author beserta buku aktif miliknya |

### 2. Endpoint Book (`/api/v1/books`)
| Method | URL | Status Code | Deskripsi |
|---|---|---|---|
| GET | `/api/v1/books` | 200 OK / 400 Bad Request | Mengambil seluruh daftar buku aktif (opsional `?author_id=`) |
| GET | `/api/v1/books/{id}` | 200 OK / 404 Not Found | Mengambil detail 1 buku berdasarkan ID |
| POST | `/api/v1/books` | 201 Created / 400 Bad Request | Menambahkan buku baru (validasi relasi `author_id` & ISBN unik) |
| PUT | `/api/v1/books/{id}` | 200 OK / 400 / 404 | Memperbarui data buku secara parsial (tanpa mengubah ISBN) |
| DELETE | `/api/v1/books/{id}` | 204 No Content / 404 Not Found | Soft delete buku berdasarkan ID |

---

## Panduan Menjalankan Program

Buka terminal di VS Code dan arahkan ke folder `abdulaziz_124140151_pertemuan7`:

### 1. Menyiapkan & Mengaktifkan Virtual Environment
```powershell
python -m venv venv
# Aktivasi di Windows PowerShell:
.\venv\Scripts\Activate.ps1
# Atau di Linux/macOS:
# source venv/bin/activate
```

### 2. Memasang Dependensi Proyek
```powershell
pip install --upgrade pip setuptools
pip install -e ".[testing]"
```

### 3. Menjalankan Migrasi Skema Database
```powershell
alembic -c development.ini upgrade head
```

### 4. Menjalankan Seeding Data Awal
```powershell
initialize_library_api_db development.ini
```

### 5. Menjalankan Pengujian Otomatis (Pytest)
```powershell
pytest tests
```

### 6. Menjalankan Server Pyramid
```powershell
pserve development.ini --reload
```
Server web lokal akan berjalan di `http://localhost:6543`.

---

## Contoh Output Eksekusi

### 1. Output JSON Endpoint Author (`GET /api/v1/authors`)
```json
[
    {
        "id": 1,
        "name": "Andrea Hirata",
        "email": "andrea@example.com",
        "bio": "Penulis novel Laskar Pelangi",
        "is_active": true,
        "books": [
            {
                "id": 1,
                "title": "Laskar Pelangi",
                "isbn": "9789793062792",
                "published_year": 2005,
                "price": 85000.0
            }
        ],
        "created_at": "2026-12-03T08:00:00",
        "updated_at": "2026-12-03T08:00:00"
    }
]
```

### 2. Output Penambahan Book (`POST /api/v1/books`)
```json
{
    "id": 1,
    "title": "Laskar Pelangi",
    "isbn": "9789793062792",
    "published_year": 2005,
    "price": 85000.0,
    "description": "Novel inspiratif dari Belitung",
    "author_id": 1,
    "author": {
        "id": 1,
        "name": "Andrea Hirata",
        "email": "andrea@example.com"
    },
    "is_active": true,
    "created_at": "2026-12-03T08:05:00",
    "updated_at": "2026-12-03T08:05:00"
}
```

---

## Dokumentasi Output Pengujian API (Screenshot)

> **Catatan:** Seluruh file screenshot disimpan pada folder `docs/`.

### 1. Pengujian Endpoint Author (`/api/v1/authors`)

| No | Keterangan | Screenshot |
|---|---|---|
| 1 | `GET /api/v1/authors` — Mengambil seluruh daftar author aktif (`200 OK`) | ![GET Authors](docs/Screenshot%202026-12-03%20155720.png) |
| 2 | `GET /api/v1/authors/1` — Mengambil detail author berdasarkan ID (`200 OK`) | ![GET Author Detail](docs/Screenshot%202026-12-03%20155758.png) |
| 3 | `POST /api/v1/authors` — Menambahkan author baru *Tere Liye* (`201 Created`) | ![POST Author](docs/Screenshot%202026-12-03%20155955.png) |
| 4 | `POST /api/v1/authors` — Validasi gagal karena email sudah terdaftar (`400 Bad Request`) | ![POST Author Gagal](docs/Screenshot%202026-12-03%20160022.png) |
| 5 | `PUT /api/v1/authors/1` — Memperbarui bio author ID 1 (`200 OK`) | ![PUT Author](docs/Screenshot%202026-12-03%20160057.png) |
| 6 | `DELETE /api/v1/authors/1` — Soft delete author ID 1 beserta buku miliknya (`204 No Content`) | ![DELETE Author](docs/Screenshot%202026-12-03%20160525.png) |

### 2. Pengujian Endpoint Book (`/api/v1/books`)

| No | Keterangan | Screenshot |
|---|---|---|
| 1 | `GET /api/v1/books` — Mengambil seluruh daftar buku aktif (`200 OK`) | ![GET Books](docs/Screenshot%202026-12-03%20160133.png) |
| 2 | `GET /api/v1/books/1` — Mengambil detail buku berdasarkan ID (`200 OK`) | ![GET Book Detail](docs/Screenshot%202026-12-03%20160152.png) |
| 3 | `POST /api/v1/books` — Menambahkan buku baru *Bumi* (`201 Created`) | ![POST Book](docs/Screenshot%202026-12-03%20160217.png) |
| 4 | `POST /api/v1/books` — Validasi gagal pada `published_year` di luar rentang 1450–2026 (`400 Bad Request`) | ![POST Book Gagal](docs/Screenshot%202026-12-03%20160236.png) |
| 5 | `PUT /api/v1/books/1` — Memperbarui `price` dan `description` buku ID 1 (`200 OK`) | ![PUT Book](docs/Screenshot%202026-12-03%20160252.png) |
| 6 | `DELETE /api/v1/books/2` — Soft delete buku ID 2 (`204 No Content`) | ![DELETE Book](docs/Screenshot%202026-12-03%20160459.png) |

### 3. Pengujian Otomatis (`pytest tests`)

| No | Keterangan | Screenshot |
|---|---|---|
| 1 | Menjalankan `pytest tests` — Seluruh unit & endpoint test berhasil (`3 passed`) | ![Pytest Passed](docs/Screenshot%202026-12-03%20160744.png) |
