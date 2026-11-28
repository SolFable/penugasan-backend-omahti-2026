# Catatan Tugas API

Proyek sederhana untuk penugasan Backend Open Recruitment OmahTI 2026. Pengguna dapat membuat akun, login, lalu menyimpan tugas pribadinya. Setiap pengguna hanya boleh membaca dan mengubah tugas miliknya sendiri.

Repository pengumpulan: [SolFable/penugasan-backend-omahti-2026](https://github.com/SolFable/penugasan-backend-omahti-2026).

Saya memilih **Python + FastAPI + SQLite** supaya alur programnya mudah dipelajari. Proyek ini memakai satu aplikasi, tanpa microservice atau susunan lapisan yang terlalu banyak.

**Baru mengenal API? Mulai dari [PENJELASAN_5W1H.md](PENJELASAN_5W1H.md).** Penjelasan itu membahas apa programnya, siapa penggunanya, kapan dan di mana digunakan, mengapa dibuat, serta bagaimana cara kerjanya.

## Fitur

- Daftar akun dan login dengan username serta password.
- Token JWT berlaku 60 menit.
- Tambah, lihat, ubah, dan hapus tugas pribadi.
- Tandai tugas selesai atau belum selesai.
- Filter status tugas serta pembatasan jumlah hasil (pagination).
- Database SQLite yang disimpan dalam file.
- Dokumentasi interaktif Swagger UI dan pengujian otomatis.
- Konfigurasi Docker Compose dan panduan deployment Render.

## Menjalankan di komputer sendiri

Gunakan Python 3.11 atau lebih baru. Proyek ini diuji menggunakan Python 3.14.4.

Jika belum memiliki salinan proyek, unduh ZIP melalui tombol **Code → Download ZIP** pada repository, lalu ekstrak. Jika Git sudah terpasang, bisa memakai:

```bash
git clone https://github.com/SolFable/penugasan-backend-omahti-2026.git
cd penugasan-backend-omahti-2026
```

Jalankan terminal dari folder proyek ini:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

Di Windows, gunakan `python` sebagai pengganti `python3`, lalu aktifkan virtual environment dengan `.venv\Scripts\activate` di Command Prompt atau `.venv\Scripts\Activate.ps1` di PowerShell. Virtual environment adalah folder khusus untuk menyimpan pustaka proyek agar terpisah dari proyek lain.

Siapkan konfigurasi **satu kali** jika belum ada file `.env`:

```bash
cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

Di Windows, salin `.env.example` menjadi `.env` lewat file manager atau gunakan `copy .env.example .env` di Command Prompt. Buka `.env` dengan editor, lalu tempel hasil perintah Python tadi setelah `SECRET_KEY=`. Contoh bentuknya, bukan kunci yang dipakai:

```text
SECRET_KEY=tempel_hasil_acak_dari_perintah_python_di_sini
DATABASE_PATH=data/tugas.db
```

Gunakan hasil acak yang sebenarnya, jangan teks contoh di atas. File `.env` menyimpan pengaturan pribadi dan tidak boleh dimasukkan ke GitHub. Jika `.env` sudah tersedia, tidak perlu menimpanya.

Jalankan server:

```bash
python -m uvicorn app.main:app --reload
```

Buka:

- `http://127.0.0.1:8000/` untuk informasi aplikasi.
- `http://127.0.0.1:8000/docs` untuk mencoba API lewat browser.
- `http://127.0.0.1:8000/health` untuk memeriksa aplikasi dan database.

Tabel database dibuat otomatis saat aplikasi pertama kali berjalan. Hentikan server dengan `Ctrl+C`. Data tetap disimpan di `data/tugas.db` setelah server dihentikan. `--reload` hanya dipakai ketika mengembangkan aplikasi.

## Mencoba API tanpa Postman

1. Buka `/docs`, pilih `POST /auth/register`, lalu klik **Try it out**.
2. Isi JSON berikut dan klik **Execute**:

   ```json
   {"username": "budi", "password": "BelajarAPI123!"}
   ```

3. Jalankan `POST /auth/login` dengan isi yang sama. Salin nilai `access_token` dari respons, tanpa tanda kutip.
4. Klik **Authorize** di bagian atas halaman. Tempel token saja ke kolom **Value**, lalu klik **Authorize** dan **Close**. Swagger akan menambahkan `Bearer` secara otomatis.
5. Coba `POST /tasks` dengan data berikut:

   ```json
   {"title": "Belajar RESTful API", "description": "Mencoba membuat tugas pertama"}
   ```

6. Coba `GET /tasks` untuk melihat daftar tugas. Salin `id` dari tugas yang baru dibuat.
7. Coba `PATCH /tasks/{task_id}` dengan ID tersebut dan isi `{"completed": true}`.
8. Coba `DELETE /tasks/{task_id}` untuk menghapus tugas tersebut.

Username terdiri dari 3–30 huruf, angka, atau garis bawah. Huruf besar disimpan sebagai huruf kecil, sehingga `Budi` dan `budi` adalah akun yang sama. Password harus 8–128 karakter. Jangan memakai password contoh untuk akun sungguhan.

Swagger UI adalah alat dokumentasi sekaligus pengujian manual. Proyek ini tidak memiliki halaman antarmuka pengelola tugas tersendiri. Jika ingin memakai Postman, pilih **Import → Link**, lalu masukkan `http://127.0.0.1:8000/openapi.json` saat server berjalan. Untuk endpoint privat, pilih tipe autentikasi **Bearer Token** dan isi token login.

## Daftar endpoint

Endpoint adalah alamat yang menerima permintaan. Kolom “Perlu token” menunjukkan apakah pengguna harus login dahulu.

| Metode | Alamat | Kegunaan | Perlu token | Sukses |
| --- | --- | --- | --- | --- |
| GET | `/` | Informasi aplikasi | Tidak | 200 |
| GET | `/health` | Memeriksa server dan database | Tidak | 200 |
| POST | `/auth/register` | Membuat akun | Tidak | 201 |
| POST | `/auth/login` | Mendapatkan token | Tidak | 200 |
| GET | `/auth/me` | Melihat akun sendiri | Ya | 200 |
| POST | `/tasks` | Menambah tugas | Ya | 201 |
| GET | `/tasks` | Melihat daftar tugas sendiri | Ya | 200 |
| GET | `/tasks/{task_id}` | Melihat satu tugas | Ya | 200 |
| PATCH | `/tasks/{task_id}` | Mengubah sebagian isi tugas | Ya | 200 |
| DELETE | `/tasks/{task_id}` | Menghapus tugas | Ya | 204 |

Contoh filter dan pagination:

```text
GET /tasks?completed=false&limit=10&offset=0
```

Artinya: ambil maksimal 10 tugas yang belum selesai, mulai dari awal daftar. `offset=10` melewati 10 tugas pertama. Hasil diurutkan dari ID terbesar (terbaru). `limit` bawaan 20 dan maksimal 100, sedangkan `offset` minimal 0. Jika `completed` tidak dikirim, semua status ditampilkan.

Contoh membuat tugas lewat terminal Linux/macOS setelah memperoleh token:

```bash
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Authorization: Bearer TEMPEL_TOKEN_LOGIN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Belajar API","description":"Membaca dokumentasi"}'
```

Contoh respons tugas; ID dan waktu sebenarnya bisa berbeda:

```json
{
  "id": 1,
  "title": "Belajar API",
  "description": "Membaca dokumentasi",
  "completed": false,
  "created_at": "2026-11-28T05:00:00Z",
  "updated_at": "2026-11-28T05:00:00Z"
}
```

`PATCH` boleh mengirim satu atau beberapa kolom: `title`, `description`, dan `completed`. Kolom yang tidak dikirim tidak berubah. Objek kosong, nilai `null`, dan kolom yang tidak dikenal ditolak. `title` harus berisi 1–150 karakter setelah spasi tepi dihapus; `description` maksimal 1.000 karakter. `completed` harus berupa JSON `true` atau `false`.

## Arti status respons

| Kode | Arti dan contoh |
| --- | --- |
| 200 | Permintaan berhasil, misalnya membaca tugas. |
| 201 | Akun atau tugas berhasil dibuat. |
| 204 | Tugas berhasil dihapus; respons tidak memiliki isi. |
| 401 | Belum login, password salah, atau token tidak valid/kedaluwarsa. |
| 404 | Tugas tidak ada atau bukan milik pengguna tersebut. |
| 409 | Username sudah digunakan. |
| 422 | Format input salah, misalnya judul kosong atau password terlalu pendek. |

Contoh kesalahan login:

```json
{"detail": "Username atau password salah."}
```

Pada kesalahan validasi 422, `detail` berupa daftar yang menjelaskan kolom bermasalah. Bentuk lengkap permintaan dan respons tersedia di `/docs` dan `/openapi.json`.

## Struktur file dan alur kode

```text
app/
  main.py          Membuat aplikasi dan menghubungkan router.
  config.py        Membaca pengaturan dari .env/environment.
  database.py      Membuat tabel dan mengelola koneksi SQLite.
  schemas.py       Menentukan bentuk input dan respons.
  security.py      Mengelola hash password dan token JWT.
  routers/
    auth.py        Menangani pendaftaran, login, dan profil.
    tasks.py       Menangani tambah, baca, ubah, dan hapus tugas.
tests/
  conftest.py      Menyiapkan database sementara untuk pengujian.
  test_api.py      Menguji fitur serta pembatasan akses.
```

Urutan membaca kode yang disarankan: `main.py` → `schemas.py` → `database.py` → `routers/tasks.py` → `security.py` → `routers/auth.py`. `Depends(...)` berarti FastAPI menyiapkan kebutuhan fungsi, misalnya koneksi database atau identitas pengguna, sebelum fungsi dijalankan.

Database berisi tabel `users` dan `tasks`. Setiap tugas memiliki `user_id` yang menunjuk ke pemiliknya. `user_id` diambil dari identitas login, sehingga pengguna tidak bisa menentukan sendiri pemilik tugas lewat JSON.

## Keamanan yang diterapkan

- Password disimpan sebagai **hash Argon2**, bukan teks aslinya. Respons API tidak menampilkan hash.
- JWT ditandatangani memakai kunci dari konfigurasi dan memiliki waktu kedaluwarsa 60 menit. Algoritme verifikasi dibatasi ke HS256.
- Semua query yang menerima data menggunakan placeholder SQL `?`, bukan penggabungan teks input ke query.
- Pembacaan, perubahan, dan penghapusan tugas selalu memeriksa ID pengguna. Tugas milik orang lain mengembalikan 404.
- Input dibatasi panjang dan bentuknya; kolom tambahan ditolak. Token dan file database tidak dimasukkan ke GitHub.

JWT bukan tempat menyimpan password. Isinya bisa dibaca oleh pemegang token; tanda tangannya digunakan untuk memeriksa keaslian. Simpan token seperti menyimpan kunci. Belum ada fitur logout yang membatalkan token di server; token berhenti berlaku setelah kedaluwarsa. Jika aplikasi dikembangkan lebih jauh untuk penggunaan umum, tambahkan pembatasan percobaan login, pemulihan password, dan pencabutan token. Gunakan HTTPS saat online.

## Menjalankan pengujian

```bash
python -I -m pytest -q
```

Pengujian memakai database sementara yang berbeda untuk setiap test. Pengujian mencakup alur akun dan CRUD, penolakan akses tanpa token, token palsu/kedaluwarsa, pembatasan akses antar pengguna, validasi input, filter, pagination, teks menyerupai SQL injection, dan data yang tetap tersimpan saat startup diulang. Test ini tidak membutuhkan `.env` asli atau server yang sedang berjalan. Opsi `-I` mengisolasi Python dari pengaturan luar proyek, misalnya plugin dari instalasi ROS di komputer ini.

Hasil pemeriksaan terakhir: **41 test lulus**. Catatan pengujian dan hal yang belum diperiksa ada di [HASIL_PENGUJIAN.md](HASIL_PENGUJIAN.md).

## Deployment dan pengumpulan

Ikuti [DEPLOYMENT.md](DEPLOYMENT.md) untuk menjalankan Docker atau memasang aplikasi di Render dengan penyimpanan permanen. File `Dockerfile`, `compose.yaml`, dan `render.yaml` sudah disertakan.

**Status:** konfigurasi deployment tersedia, tetapi belum ada layanan publik atau URL hasil deployment yang dibuat dari proyek ini. Instalasi hosting tetap perlu dijalankan di akun pemilik proyek. Docker juga harus dipasang jika ingin memakai Compose.

Source code dan dokumentasi sudah diunggah ke [repository publik GitHub](https://github.com/SolFable/penugasan-backend-omahti-2026). Link repository tersebut dapat dipakai untuk pengumpulan source code. File `.env`, `.venv`, database, dan PDF tugas tidak ikut diunggah. Untuk melengkapi bagian deployment pada penugasan, jalankan layanan pada hosting terlebih dahulu, lalu cantumkan URL layanan yang benar-benar berhasil dijalankan.

## Referensi belajar

- [Tutorial resmi FastAPI](https://fastapi.tiangolo.com/tutorial/)
- [Keamanan JWT dan hashing password pada FastAPI](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)
- [Placeholder query pada SQLite Python](https://docs.python.org/3/library/sqlite3.html#how-to-use-placeholders-to-bind-values-in-sql-queries)
- [Panduan deployment FastAPI di Render](https://render.com/docs/deploy-fastapi)
