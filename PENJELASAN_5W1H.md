# Penjelasan 5W + 1H: Catatan Tugas API

Dokumen ini ditulis untuk orang yang belum pernah membuat RESTful API. Tidak perlu memahami seluruh kode terlebih dahulu. Kita mulai dari kegunaan program dan contoh kegiatan sehari-hari.

## Bekal awal: API itu apa?

Bayangkan kamu memesan makanan di tempat makan. Kamu menyampaikan pesanan kepada pelayan, pelayan meneruskannya ke dapur, lalu hasilnya diberikan kembali kepadamu.

API bisa dibayangkan sebagai pelayan yang menerima permintaan. Program lain mengirim permintaan, API memeriksa permintaan tersebut, mengambil atau menyimpan data, lalu mengembalikan jawaban. Perumpamaan ini hanya membantu mengenal alurnya; API sebenarnya berupa program yang menerima pesan melalui jaringan.

Dalam proyek ini, permintaannya misalnya: “Simpan tugas belajar Python.” Jawabannya berupa data tugas yang berhasil disimpan.

Istilah **RESTful API** dalam proyek ini berarti cara berkomunikasi dengan memakai alamat untuk suatu data dan metode HTTP untuk tindakannya. Contohnya, alamat `/tasks` merujuk pada kumpulan tugas. `GET /tasks` meminta daftar tugas, sedangkan `POST /tasks` membuat tugas baru. Permintaan privat selalu membawa token agar server tahu siapa penggunanya.

Data yang dikirim berbentuk **JSON**, yaitu teks dengan pasangan nama dan nilai. Contohnya:

```json
{"title": "Belajar Python", "description": "Latihan selama 30 menit"}
```

`title` berarti judul dan `description` berarti penjelasan. Tanda kutip dipakai untuk teks. Nilai `true` dan `false` berarti benar dan salah, misalnya apakah tugas sudah selesai.

## 1. What — Apa program yang dibuat?

Nama programnya **Catatan Tugas API**. Program ini adalah bagian belakang aplikasi, atau **backend**, untuk mencatat tugas pribadi.

Pengguna bisa:

1. Membuat akun dengan username dan password.
2. Login ke akunnya.
3. Menambah tugas.
4. Melihat daftar atau rincian tugasnya.
5. Mengubah isi tugas dan menandainya sebagai selesai.
6. Menghapus tugas yang tidak dibutuhkan.

Contoh tugasnya adalah “Mengerjakan latihan backend” dengan penjelasan “Membuat endpoint daftar tugas”. Saat pertama dibuat, tugas berstatus belum selesai.

Program ini belum memiliki tampilan aplikasi seperti aplikasi catatan di ponsel. Untuk mencobanya, kita memakai halaman dokumentasi `/docs`. Halaman tersebut menyediakan formulir untuk mengirim permintaan ke API.

Data disimpan di **database**, yaitu tempat penyimpanan yang memiliki susunan tertentu agar data bisa dicari dan diubah. Proyek ini memakai SQLite, sehingga database berupa satu file di komputer atau server.

## 2. Why — Mengapa program ini dibuat?

Program dibuat untuk memenuhi penugasan backend sekaligus mempelajari hal dasar RESTful API melalui contoh yang dekat dengan kegiatan sehari-hari.

Saya memilih catatan tugas karena alurnya mudah dimengerti. Kita bisa melihat proses lengkap: data dibuat, dibaca, diubah, lalu dihapus. Empat kegiatan tersebut biasa disebut **CRUD**: Create, Read, Update, dan Delete.

Teknologi yang digunakan:

| Teknologi | Perannya | Alasan dipakai di proyek ini |
| --- | --- | --- |
| Python | Bahasa untuk menulis program | Kodenya cukup mudah dibaca saat belajar. |
| FastAPI | Pustaka pembuat API | Membantu menerima permintaan, memeriksa input, dan membuat dokumentasi. |
| Uvicorn | Server yang menjalankan aplikasi | Membuat aplikasi FastAPI bisa menerima permintaan HTTP. |
| SQLite | Database | Tidak perlu memasang server database terpisah untuk mulai belajar. |
| JWT | Bentuk token login bertanda tangan | Membantu server memeriksa identitas pengguna pada permintaan berikutnya. |
| Argon2 melalui pwdlib | Pembuat hash password | Menyimpan hasil pengolahan password, bukan password asli. |
| pytest | Alat pengujian | Memeriksa apakah fitur dan aturan akses berjalan sesuai harapan. |

Struktur program dibuat sederhana: satu aplikasi dengan beberapa file berdasarkan kegunaannya. Fitur tambahan yang rumit belum menjadi fokus, supaya hubungan antara permintaan, kode, dan database mudah diikuti.

## 3. Who — Siapa yang menggunakan program?

Pengguna akhirnya adalah orang yang ingin mencatat tugas pribadi. Misalnya, Budi mencatat tugas kuliah dan Siti mencatat persiapan kegiatan organisasi.

Setiap pengguna memiliki akun sendiri. Budi hanya dapat melihat dan mengelola tugas Budi. Siti hanya dapat melihat dan mengelola tugas Siti. Mengetahui nomor tugas Budi tidak membuat Siti boleh membukanya.

Ada juga **client**, yaitu alat atau program yang mengirim permintaan ke API. Saat belajar, client-nya bisa berupa halaman Swagger `/docs` atau Postman. Jika dikembangkan lagi, client-nya bisa berupa aplikasi web atau ponsel.

Pembuat program memakai kode serta pengujian untuk merawat API. Penilai tugas bisa memakai `/docs` dan menjalankan test untuk memeriksa hasilnya. Saat ini tidak ada akun admin atau fitur untuk melihat seluruh tugas pengguna lain.

## 4. When — Kapan program digunakan?

Program digunakan ketika pengguna ingin menyimpan, melihat, memperbarui, atau menghapus tugas. Contoh urutannya:

1. Pagi hari, Budi menambahkan tugas “Membaca materi API”.
2. Siang hari, Budi membuka daftar tugas yang belum selesai.
3. Setelah belajar, Budi menandai tugas tadi sebagai selesai.
4. Jika tugas sudah tidak diperlukan, Budi menghapusnya.

Untuk kegiatan tersebut, server harus sedang berjalan. Akun cukup didaftarkan satu kali. Setelah login, server memberikan token yang berlaku 60 menit. Jika token kedaluwarsa, pengguna perlu login lagi untuk mendapatkan token baru.

Selama file database masih ada, akun dan tugas tetap tersimpan walaupun server dimatikan dan dinyalakan kembali. Jika file database dihapus, data di dalamnya ikut hilang. Pada hosting, file tersebut perlu ditempatkan di penyimpanan permanen.

## 5. Where — Di mana program berjalan dan data disimpan?

Saat belajar, program berjalan di komputer sendiri. Alamat bawaan yang dipakai adalah:

```text
http://127.0.0.1:8000
```

`127.0.0.1` berarti komputer yang sedang kita gunakan. `8000` adalah nomor port, yaitu nomor pintu masuk untuk layanan ini. Alamat itu hanya menunjuk ke komputer masing-masing; teman yang membukanya di komputernya tidak otomatis masuk ke server milik kita.

Dokumentasinya dapat dibuka di:

```text
http://127.0.0.1:8000/docs
```

Secara bawaan, data disimpan di `data/tugas.db`. Di dalamnya ada dua tabel:

- `users`: menyimpan ID, username, hash password, dan waktu pembuatan akun.
- `tasks`: menyimpan ID tugas, ID pemilik, judul, penjelasan, status selesai, serta waktu dibuat dan diubah.

**ID** adalah nomor pengenal. `user_id` pada sebuah tugas menunjukkan akun pemiliknya. Dengan hubungan ini, server bisa mencari tugas milik pengguna yang sedang login.

Supaya dapat diakses lewat internet, aplikasi perlu dipasang di komputer server atau layanan hosting. Proses itu disebut **deployment**. Langkahnya ada di `DEPLOYMENT.md`. Konfigurasi sudah disiapkan, tetapi proyek ini belum memiliki URL layanan publik yang benar-benar dipasang di akun hosting.

## 6. How — Bagaimana program bekerja?

### A. Menjalankan program

Ikuti langkah instalasi di `README.md`, isi kunci rahasia di `.env`, lalu jalankan:

```bash
python -m uvicorn app.main:app --reload
```

Uvicorn menjalankan aplikasi yang bernama `app` di file `app/main.py`. Saat mulai, aplikasi memeriksa kunci rahasia dan membuat tabel database jika belum ada. Terminal perlu tetap terbuka selama aplikasi dipakai.

### B. Membuat akun

Kirim permintaan `POST /auth/register` dengan isi:

```json
{"username": "budi", "password": "BelajarAPI123!"}
```

Server memeriksa aturan input. Jika username belum dipakai, server mengolah password menjadi hash Argon2 dan menyimpannya bersama username.

**Hash password** adalah hasil pengolahan satu arah. Saat login, pustaka keamanan memeriksa apakah password yang dikirim cocok dengan hash yang tersimpan. Program tidak perlu menyimpan password aslinya.

Jika berhasil, server menjawab dengan status **201**, yang berarti data baru berhasil dibuat. Password dan hash tidak ikut dikirim kembali.

### C. Login dan mendapatkan token

Kirim `POST /auth/login` menggunakan username dan password tadi. Jika benar, respons berisi `access_token`, `token_type`, dan `expires_in`. Nilai `expires_in` adalah 3.600 detik, yaitu 60 menit.

Token bisa dibayangkan sebagai kartu masuk sementara. Pada permintaan berikutnya, pengguna membawa kartu tersebut agar server dapat mengenali akunnya.

Token dikirim melalui **header**, yaitu informasi tambahan pada permintaan:

```text
Authorization: Bearer TOKEN_HASIL_LOGIN
```

`TOKEN_HASIL_LOGIN` diganti dengan nilai token asli dari respons login. Pada tombol **Authorize** di Swagger, cukup tempel tokennya; Swagger menambahkan tulisan `Bearer` sendiri.

JWT memiliki tanda tangan untuk memeriksa keasliannya, tetapi isinya tidak dirahasiakan dengan enkripsi. Karena itu, password tidak dimasukkan ke dalam token. Jangan membagikan token kepada orang lain.

### D. Membuat tugas

Setelah login, kirim `POST /tasks` dengan token dan isi:

```json
{"title": "Belajar API", "description": "Mencoba dokumentasi Swagger"}
```

Alurnya seperti ini:

```text
Client mengirim permintaan + token
  → Server memeriksa token dan mengenali pengguna
  → Server memeriksa judul serta penjelasan
  → Server menyimpan tugas dengan ID pemilik dari akun login
  → Database menyimpan data
  → Server mengirim data tugas yang baru dibuat
```

Pengguna tidak perlu mengirim `user_id`. Server mengambilnya dari identitas login supaya seseorang tidak dapat membuat tugas atas nama pengguna lain.

### E. Membaca, mengubah, dan menghapus tugas

| Permintaan | Arti sederhana |
| --- | --- |
| `GET /tasks` | Tampilkan daftar tugas saya. |
| `GET /tasks/1` | Tampilkan tugas saya yang memiliki ID 1. |
| `PATCH /tasks/1` dengan `{"completed": true}` | Tandai tugas 1 sebagai selesai. |
| `PATCH /tasks/1` dengan `{"title": "Judul baru"}` | Ganti judul tugas 1 saja. |
| `DELETE /tasks/1` | Hapus tugas 1. |

Nomor `1` hanyalah contoh. Gunakan ID yang diberikan server ketika membuat tugas. Jika tugas tersebut bukan milik pengguna yang sedang login, server mengembalikan **404**. Data milik orang lain tidak ditampilkan atau diubah.

Untuk melihat tugas belum selesai, gunakan `GET /tasks?completed=false`. Untuk mengambil lima tugas pertama, gunakan `GET /tasks?limit=5&offset=0`.

### F. Menangani permintaan yang salah

Respons juga memiliki **status HTTP**, yaitu kode angka yang menjelaskan hasil permintaan. Misalnya:

- **401**: belum membawa token, token bermasalah, atau login salah. Coba login kembali.
- **404**: tugas tidak ditemukan atau bukan milik akun tersebut. Periksa ID tugas.
- **409**: username sudah dipakai. Pilih username lain.
- **422**: input tidak sesuai aturan. Periksa pesan kesalahannya, misalnya judul kosong.

Jika tugas berhasil dihapus, statusnya **204** dan tidak ada isi respons. Ini memang perilaku yang diharapkan.

### G. Menjaga keamanan dan menguji program

Selain hash password dan pemeriksaan pemilik tugas, query database menggunakan placeholder `?`. Nilai input dikirim terpisah dari perintah SQL, sehingga teks pengguna diperlakukan sebagai data. Cara ini membantu mencegah **SQL injection**, yaitu usaha menyisipkan perintah database melalui input.

Kunci untuk menandatangani token disimpan di `.env`. File itu tidak ikut diunggah ke repository. Jangan menghapus kunci setiap server dinyalakan; kunci yang tetap sama membuat token yang belum kedaluwarsa tetap bisa diperiksa. Mengganti kunci menyebabkan token lama gagal diverifikasi.

Untuk menjalankan pengujian otomatis:

```bash
python -I -m pytest -q
```

Test berpura-pura menjadi client: membuat akun, login, membuat tugas, dan mencoba tindakan yang seharusnya ditolak. Salah satu hal yang diperiksa adalah apakah akun Siti gagal membaca dan menghapus tugas Budi. Database test dibuat sementara, sehingga tidak menghapus tugas asli.

Proyek ini masih punya batasan: belum ada reset password, pembatasan percobaan login, atau fitur logout yang mencabut token di server. SQLite dan satu aplikasi dipakai untuk lingkup tugas sederhana ini. Jika dikembangkan menjadi layanan untuk banyak pengguna, bagian-bagian tersebut perlu dievaluasi lagi.

## Contoh percobaan pertama

Buka `/docs`, daftarkan akun Budi, login, lalu gunakan tombol **Authorize**. Buat satu tugas, baca hasilnya, tandai selesai, lalu hapus. Setelah itu, coba membaca daftar tugas tanpa token dengan menekan **Logout** di kotak Authorize Swagger. Permintaan akan ditolak dengan 401 karena Swagger berhenti mengirim token. Tombol itu tidak mencabut token di server.

Jika urutan tersebut sudah dipahami, baca `app/routers/tasks.py`. Fungsi-fungsi di file itu mengikuti tindakan yang baru saja dicoba, sehingga hubungan antara penggunaan dan kode menjadi lebih mudah terlihat.
