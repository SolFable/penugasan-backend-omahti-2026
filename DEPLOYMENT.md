# Menjalankan dan memasang Catatan Tugas API

Deployment berarti memasang program agar dapat berjalan sebagai layanan. Ada dua pilihan di bawah: Docker di komputer/server sendiri, atau layanan hosting Render. Pilih satu sesuai kebutuhan.

**Status proyek:** source code sudah diunggah ke [repository publik GitHub](https://github.com/SolFable/penugasan-backend-omahti-2026), dan konfigurasi deployment sudah dibuat. Belum ada layanan Render publik yang dibuat dari proyek ini. URL API publik dan hasil pengujian hosting baru bisa dicatat setelah deployment benar-benar dijalankan.

## Pilihan A: Docker Compose

Pasang Docker Engine/Docker Desktop beserta Compose. Siapkan `.env` dengan kunci acak sesuai `README.md`. Jalankan dari folder proyek:

```bash
docker compose up --build -d
docker compose ps
```

API tersedia di `http://localhost:8000/docs`. Cek kesehatannya di `http://localhost:8000/health`; hasil yang diharapkan adalah `{"status":"ok"}`.

Lihat log jika aplikasi gagal mulai:

```bash
docker compose logs api
```

Hentikan layanan:

```bash
docker compose down
```

Database disimpan pada named volume `tugas_data` milik Docker. Volume tersebut tetap ada setelah `docker compose down`, sehingga data tersedia kembali saat layanan dinyalakan. Opsi `down -v` akan menghapus volume beserta datanya; tidak diperlukan untuk menghentikan layanan biasa. Kunci JWT diambil dari `.env`, sedangkan database dalam container selalu memakai `/app/data/tugas.db`.

Konfigurasi ini membuka port 8000. Untuk memasangnya di server internet milik sendiri, sediakan domain serta HTTPS melalui reverse proxy, dan gunakan firewall sesuai lingkungan server. Menjalankan Compose di laptop sendiri belum menghasilkan URL publik.

Docker belum tersedia pada lingkungan pengerjaan ini, sehingga build image dan Compose belum diuji langsung. Aplikasi Python dan pengujiannya diperiksa secara terpisah.

## Pilihan B: Render dengan penyimpanan permanen

SQLite menyimpan data sebagai file. Render secara bawaan memiliki filesystem sementara, sehingga penyimpanan permanen diperlukan supaya database tidak hilang saat layanan di-redeploy atau di-restart. Persistent disk tersedia pada layanan berbayar; `render.yaml` memakai paket `starter` dan disk 1 GB. Periksa biaya di akun Render sebelum membuat layanan.

1. Gunakan repository [SolFable/penugasan-backend-omahti-2026](https://github.com/SolFable/penugasan-backend-omahti-2026) yang sudah berisi source code. Jangan unggah `.env`, `.venv/`, atau `data/` pada perubahan berikutnya. File `.gitignore` sudah mengabaikannya jika memakai Git.
2. Buka dashboard Render dan pilih **New → Blueprint**.
3. Hubungkan repository tersebut. Render akan membaca `render.yaml`.
4. Tinjau paket layanan dan disk yang ditawarkan, lalu lanjutkan jika sesuai. Konfigurasi akan membuat `SECRET_KEY` acak dan mengatur `DATABASE_PATH=/var/data/tugas.db`.
5. Tunggu build dan startup selesai. Aplikasi membuat tabel database saat startup, ketika disk sudah tersedia.
6. Buka URL yang benar-benar diberikan Render, lalu tambahkan `/health`. Pastikan responsnya `{"status":"ok"}`.
7. Buka `/docs` pada URL yang sama. Lakukan alur daftar → login → buat tugas → ubah → hapus.
8. Buat satu tugas uji, restart layanan melalui dashboard, login kembali, lalu periksa bahwa tugas masih ada. Ini memeriksa penyimpanan data di hosting.
9. Cantumkan URL layanan serta tanggal pemeriksaan yang sebenarnya pada README sebelum dikumpulkan.

Jika membuat Web Service secara manual, gunakan pengaturan berikut:

| Pengaturan | Nilai |
| --- | --- |
| Runtime | Python |
| Build command | `pip install -r requirements.txt` |
| Start command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Python version | `3.14.4` |
| Health check path | `/health` |
| SECRET_KEY | Kunci acak minimal 32 karakter |
| DATABASE_PATH | `/var/data/tugas.db` |
| Disk mount path | `/var/data` |

Pada pilihan manual, pastikan disk benar-benar ditambahkan; mengisi `DATABASE_PATH` saja tidak membuat penyimpanan menjadi permanen. Jangan pakai `--reload` pada hosting. Gunakan satu instance untuk SQLite ini; persistent disk Render juga hanya dapat diakses satu instance layanan. Jangan mengganti kunci JWT setiap restart.

## Mencadangkan data

Simpan cadangan database di tempat terpisah dari disk layanan. Untuk penggunaan lokal, hentikan server atau layanan Compose terlebih dahulu sebelum menyalin file database. Jika perlu membuat backup saat aplikasi tetap berjalan, gunakan fitur SQLite backup, bukan sekadar menyalin file yang sedang ditulis.

Simpan konfigurasi `SECRET_KEY` secara pribadi. Database berisi data akun dan hash password, sehingga cadangannya juga tidak boleh diunggah ke repository publik.

## Referensi resmi

- [Deployment FastAPI di Render](https://render.com/docs/deploy-fastapi)
- [Penyimpanan permanen dan batasan disk Render](https://render.com/docs/disks)
- [Filesystem sementara pada deployment Render](https://render.com/docs/deploys#ephemeral-filesystem)
