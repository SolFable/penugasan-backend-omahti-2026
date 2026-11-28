# Hasil pengujian Catatan Tugas API

Pemeriksaan dilakukan pada 28 November 2026 di lingkungan Linux dengan Python 3.14.4.

## Pengujian otomatis

Perintah dari folder proyek:

```bash
.venv/bin/python -I -m pytest -q
```

Hasil akhir:

```text
41 passed in 7.50s
```

Tidak ada pengujian gagal atau peringatan pada pengujian akhir. Jumlah 41 mencakup variasi input yang dijalankan lewat parameter pengujian. Lama proses bisa berbeda di komputer lain.

| Bagian yang diperiksa | Hasil |
| --- | --- |
| Endpoint publik, dokumentasi, dan spesifikasi OpenAPI | Lulus |
| Pendaftaran akun dan penyimpanan hash Argon2 | Lulus |
| Penolakan username duplikat, termasuk perbedaan huruf besar/kecil | Lulus |
| Login salah dan username tidak ditemukan | Lulus |
| Tambah, baca, ubah, serta hapus tugas | Lulus |
| Pengguna lain tidak bisa membaca, mengubah, atau menghapus tugas pemilik | Lulus |
| Seluruh endpoint privat menolak permintaan tanpa token | Lulus |
| Token kedaluwarsa, tanda tangan salah, klaim tidak lengkap, dan token tidak valid | Lulus |
| Input tidak valid dan kolom tambahan ditolak | Lulus |
| Perubahan tidak valid tidak mengubah tugas asli | Lulus |
| Filter status, urutan hasil, dan pagination | Lulus |
| Teks menyerupai SQL injection diperlakukan sebagai data | Lulus |
| Data tetap ada ketika startup aplikasi diulang dengan file database sama | Lulus |
| ID tugas yang tidak ditemukan menghasilkan 404 | Lulus |
| Startup tanpa kunci rahasia yang memenuhi syarat ditolak | Lulus |

Test memakai database sementara. Pemeriksaan SQL injection ini menguji contoh input tertentu dan didukung penggunaan query berparameter di kode; ini bukan audit keamanan menyeluruh.

## Pemeriksaan server nyata dan dependensi

Server berhasil dijalankan dengan Uvicorn di `127.0.0.1:8000`. Permintaan HTTP langsung ke `/health` menghasilkan:

```json
{"status":"ok"}
```

Pemeriksaan dependensi dilakukan dengan:

```bash
.venv/bin/python -I -m pip check
```

Hasil: `No broken requirements found.` Sintaks file Python dan tautan dokumen lokal juga sudah diperiksa.

Versi dependensi langsung yang diuji tersedia pada `requirements.txt` dan `requirements-dev.txt`. Opsi `-I` dipakai untuk menghindari pengaruh `PYTHONPATH` dan plugin ROS dari luar virtual environment di lingkungan pengerjaan. Izin pembukaan socket juga diperlukan di lingkungan sandbox pengerjaan; pengujian akhir dijalankan dengan izin tersebut.

## Pemeriksaan yang belum dilakukan

- Build image Docker serta menjalankan Compose, karena Docker tidak tersedia di lingkungan pengerjaan.
- Deployment Render dan verifikasi URL API publik, karena akun hosting belum ditentukan. Repository source code sudah tersedia di GitHub.
- Uji beban dan audit keamanan menyeluruh.

Panduan langkah deployment dan pemeriksaannya tersedia di `DEPLOYMENT.md`.
