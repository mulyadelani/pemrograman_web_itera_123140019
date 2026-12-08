# Praktikum Pemrograman Web ITERA - Pertemuan 7

**Nama:** Mulya Delani  
**NIM:** 123140019  
**Kelas praktikum:** RA

## Deskripsi

Proyek ini mengimplementasikan REST API Katalog Buku dengan Pyramid, SQLAlchemy 2, Alembic, dan Marshmallow. Relasi database menggunakan pola **satu kategori memiliki banyak produk/buku** (`Category 1:N Product`): setiap produk wajib memiliki `category_id` sebagai foreign key. SKU produk dan nama kategori harus unik. Produk dihapus secara soft delete (`is_active = false`), sedangkan kategori yang masih memiliki produk tidak dapat dihapus (HTTP 409).

## Struktur

- `katalog_api/models/`: model ORM `Category` dan `Product`, relasi, serta session factory.
- `katalog_api/schemas/`: validasi masukan dan serialisasi keluaran Marshmallow.
- `katalog_api/services/`: query dan aturan bisnis.
- `katalog_api/views/`: endpoint HTTP dan penanganan respons.
- `katalog_api/alembic/`: konfigurasi dan migrasi skema awal.
- `katalog_api/scripts/initialize_db.py`: seeding idempoten untuk dua kategori dan dua produk.
- `tests/`: pengujian endpoint dengan SQLite sementara; tidak memerlukan PostgreSQL aktif.

## Instalasi dan konfigurasi

Persyaratan: Python 3.10+ dan PostgreSQL 12+.

```powershell
cd MulyaDelani_123140019_pertemuan7
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[testing]"
Copy-Item .env.example .env
```

Pastikan PostgreSQL aktif, lalu buat database `katalog_buku_db` (contoh menggunakan `psql`):

```sql
CREATE DATABASE katalog_buku_db;
```

Sesuaikan kredensial dalam `.env`. Aplikasi membaca `DATABASE_URL` bila diisi; jika tidak, ia merangkai URL dari `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, dan `DB_NAME`. File `.env` tidak boleh dimasukkan ke Git. Contoh nilai lokal:

```dotenv
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
DB_NAME=katalog_buku_db
```

## Migrasi dan menjalankan server

Jalankan perintah dari folder ini setelah database tersedia:

```powershell
alembic -c development.ini upgrade head
python -m katalog_api.scripts.initialize_db
pserve development.ini --reload
```

Server berjalan di `http://localhost:6543`. Endpoint root `GET /` memberi informasi status API. Alembic mengambil URL dari `.env`; database SQLite yang dipakai pengujian tetap terisolasi.

## Endpoint API

| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/api/v1/categories` | Daftar kategori |
| POST | `/api/v1/categories` | Membuat kategori |
| GET | `/api/v1/categories/{id}` | Detail kategori |
| PUT | `/api/v1/categories/{id}` | Memperbarui kategori |
| DELETE | `/api/v1/categories/{id}` | Menghapus kategori tanpa produk terkait |
| GET | `/api/v1/products` | Daftar produk aktif |
| POST | `/api/v1/products` | Membuat produk dengan kategori valid |
| GET | `/api/v1/products/{id}` | Detail produk aktif |
| PUT | `/api/v1/products/{id}` | Memperbarui sebagian field produk |
| DELETE | `/api/v1/products/{id}` | Soft delete produk (204 No Content) |

Data kategori:

```json
{
  "name": "Fiksi",
  "description": "Novel dan cerita."
}
```

Data produk:

```json
{
  "name": "Laskar Pelangi",
  "description": "Novel karya Andrea Hirata.",
  "price": 85000,
  "sku": "FIK-0001",
  "category_id": 1
}
```

Validasi memastikan nama, SKU, deskripsi, harga positif, dan kategori yang dirujuk tersedia. Masukan tidak valid menghasilkan 400, duplikasi atau kategori yang masih digunakan menghasilkan 409, dan resource yang tidak ada menghasilkan 404.

## Contoh uji manual PowerShell

```powershell
Invoke-RestMethod http://localhost:6543/api/v1/categories
Invoke-RestMethod http://localhost:6543/api/v1/products

$category = Invoke-RestMethod -Method Post `
  -Uri http://localhost:6543/api/v1/categories `
  -ContentType "application/json" `
  -Body '{"name":"Referensi","description":"Buku referensi"}'

$product = Invoke-RestMethod -Method Post `
  -Uri http://localhost:6543/api/v1/products `
  -ContentType "application/json" `
  -Body "{`"name`":`"Dasar Basis Data`",`"price`":95000,`"sku`":`"REF-001`",`"category_id`":$($category.category.id)}"

Invoke-RestMethod "http://localhost:6543/api/v1/products/$($product.product.id)"
```

Pembaruan dan penghapusan memakai endpoint detail yang sama dengan method `PUT` dan `DELETE`. Penghapusan produk adalah soft delete.

## Pengujian

```powershell
python -m pytest
```

Tes membuat database SQLite in-memory baru untuk setiap kasus. Tes mencakup pembuatan dan pembacaan kategori, relasi produk-kategori, soft delete, validasi input, dan larangan menghapus kategori yang masih memiliki produk. Minimal dua endpoint diuji secara integrasi.

## Hasil Pengujian

Berikut bukti pengujian endpoint secara berurutan:

### 1. GET - Membaca kategori dan produk

Menampilkan daftar kategori serta produk aktif, termasuk informasi kategori yang berelasi dengan produk.

![Hasil pengujian GET](screenshots/Uji%20GET.png)

### 2. POST - Menambahkan kategori dan produk

Membuat kategori baru beserta produk yang merujuk ke kategori tersebut; respons menampilkan data yang berhasil disimpan.

![Hasil pengujian POST](screenshots/Uji%20POST.png)

### 3. PUT - Memperbarui produk

Memperbarui nama dan harga produk, lalu menampilkan nilai terbaru pada respons.

![Hasil pengujian PUT](screenshots/Uji%20PUT.png)

### 4. DELETE - Soft delete produk

Menghapus produk secara soft delete dan memverifikasi respons `204 No Content`.

![Hasil pengujian DELETE](screenshots/Uji%20DELETE.png)

### 5. Error handling - Validasi dan resource tidak ditemukan

Memverifikasi respons `404` untuk produk yang tidak ditemukan, `400` untuk payload tidak valid, dan `409` saat kategori yang masih memiliki produk hendak dihapus.

![Hasil pengujian error handling](screenshots/Uji%20Error%20Handling.png)

## Checklist materi/praktikum

1. Siapkan virtual environment dan instal paket proyek.
2. Salin `.env.example` menjadi `.env`, konfigurasi PostgreSQL dan buat database.
3. Definisikan model `Category` dan `Product` dengan relasi foreign key.
4. Terapkan revisi Alembic dan jalankan script seeding.
5. Validasi request dan serialisasi respons dengan Marshmallow.
6. Pisahkan operasi database serta aturan bisnis di service layer.
7. Daftarkan endpoint CRUD dan dukungan preflight CORS.
8. Jalankan server, uji endpoint, dan jalankan pytest.

Frontend React pada bagian bonus materi bersifat opsional dan tidak termasuk tugas backend ini.
