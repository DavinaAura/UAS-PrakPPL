# KICKOFF — Pemesanan Stadion

Aplikasi web pemesanan stadion/lapangan yang dibangun dengan **Django**. Pengunjung umum dapat melihat-lihat venue dan mengajukan pemesanan tanpa perlu akun; admin venue masuk ke dasbor privat untuk mengelola venue dan pemesanan (CRUD lengkap). Menggunakan desain bertema "lapangan berlampu sorot" — rumput arang, lampu sorot hijau-listrik, dan tipografi papan skor.

---

## Fitur

### Publik (tanpa login)
- **Halaman utama** dengan statistik langsung dan venue unggulan
- **Daftar venue** dengan pencarian (nama / kota / olahraga) dan filter olahraga
- **Halaman detail venue** dengan formulir pemesanan instan yang dilengkapi pengecekan bentrokan jadwal
- **Slip konfirmasi pemesanan** dengan nomor referensi
- **Halaman info / cara kerja** beserta FAQ

### Dasbor admin (login diperlukan)
- Login aman — setiap halaman dasbor dilindungi dan mengalihkan pengguna anonim ke `/login/`
- **Ringkasan** dengan KPI (total pemesanan, yang tertunda, jumlah venue, pertandingan hari ini)
- **CRUD Venue** — buat, lihat, perbarui, hapus venue (dengan unggah gambar)
- **CRUD Pemesanan** — buat, edit, hapus, serta konfirmasi/batalkan pemesanan dengan cepat
- **Django Admin** bawaan di `/admin/` sebagai antarmuka pengelolaan tambahan

### Aturan cerdas
- Pemesanan tidak dapat dilakukan untuk tanggal yang sudah lewat
- Waktu harus berada dalam jam operasional venue
- Slot waktu yang bertumpang tindih pada venue dan hari yang sama akan ditolak secara otomatis

---

## Tumpukan teknologi

| Lapisan  | Pilihan                          |
|----------|----------------------------------|
| Backend  | Django 5.2 (Python 3.12)         |
| Database | SQLite (bawaan, tanpa konfigurasi) |
| Frontend | Template Django + CSS kustom     |
| Gambar   | Pillow (ImageField)              |
| Font     | Anton, Hanken Grotesk, Space Mono (Google Fonts) |

---

## Memulai

### 1. Prasyarat
- Python 3.10+ (dikembangkan dengan 3.12)
- `pip`

### 2. Instal dependensi

Disarankan menggunakan virtual environment.

```bash
# dari root proyek (folder yang berisi manage.py)
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Siapkan database

```bash
python manage.py migrate
```

### 4. Muat data demo (disarankan)

Perintah ini akan membuat **pengguna admin**, enam venue contoh, dan beberapa pemesanan:

```bash
python manage.py seed
```

> Kredensial admin bawaan: **`admin`** / **`admin12345`**
> Gunakan `python manage.py seed --reset` untuk menghapus venue/pemesanan dan memuat ulang data demo.

Jika ingin membuat admin sendiri tanpa memuat data demo:

```bash
python manage.py createsuperuser
```

### 5. Jalankan server pengembangan

```bash
python manage.py runserver
```

Buka **http://127.0.0.1:8000/** di browser Anda.

---

## Penggunaan

### Sebagai pengunjung
1. Kunjungi halaman utama dan klik **Cari venue**.
2. Cari atau filter, lalu buka halaman venue.
3. Isi formulir pemesanan (nama, email, tanggal, waktu) dan kirim.
4. Anda akan mendapatkan slip konfirmasi dengan nomor referensi. Permintaan baru dimulai dengan status **Tertunda**.

### Sebagai admin
1. Buka langsung **http://127.0.0.1:8000/login/** (halaman login admin sengaja tidak ditautkan dari halaman publik agar tidak terlihat oleh pengunjung biasa).
2. Masuk dengan kredensial admin Anda.
3. Dari **dasbor** Anda dapat:
   - Tambah / edit / hapus **venue** di menu **Venues**
   - Tinjau, edit, konfirmasi, batalkan, atau hapus **pemesanan** di menu **Bookings**
4. **Django Admin** klasik juga tersedia di **http://127.0.0.1:8000/admin/**.

---

## Struktur proyek

```
stadium_booking/        Pengaturan proyek & URL utama
bookings/               Aplikasi utama
├── models.py           Model Stadium & Pemesanan
├── views.py            Halaman publik, autentikasi, CRUD dasbor
├── forms.py            Formulir pemesanan dengan validasi (tumpang tindih, jam operasional, tanggal lampau)
├── urls.py             Rute aplikasi
├── admin.py            Registrasi Django Admin
└── management/commands/seed.py   Pemuat data demo
templates/              Template HTML
├── base.html           Tata letak situs publik
└── bookings/
    ├── home.html, stadium_list.html, stadium_detail.html, ...
    └── dashboard/      Tata letak dasbor + halaman CRUD
static/css/             app.css (publik) + dashboard.css
media/                  Gambar venue yang diunggah (dibuat saat runtime)
```

---

## Referensi rute

| URL                                   | Akses   | Tujuan                          |
|---------------------------------------|---------|---------------------------------|
| `/`                                   | Publik  | Halaman utama                   |
| `/venues/`                            | Publik  | Jelajahi / cari venue           |
| `/venues/<slug>/`                     | Publik  | Detail venue + formulir pesan   |
| `/info/`                              | Publik  | Cara kerja / FAQ                |
| `/login/`, `/logout/`                 | Publik  | Autentikasi                     |
| `/dashboard/`                         | Admin   | Ringkasan                       |
| `/dashboard/stadiums/`                | Admin   | Daftar venue + CRUD             |
| `/dashboard/bookings/`                | Admin   | Daftar pemesanan + CRUD         |
| `/login/`                             | Admin   | Django Admin                    |

---

## Catatan & daftar periksa produksi

Proyek ini dikirimkan dengan pengaturan yang ramah pengembangan. Sebelum diterapkan ke produksi:

- Atur `DEBUG = False` dan `SECRET_KEY` yang kuat dan rahasia (gunakan variabel lingkungan)
- Konfigurasi `ALLOWED_HOSTS` untuk domain Anda
- Gunakan database produksi (misalnya PostgreSQL) sebagai pengganti SQLite
- Sajikan file statis melalui `python manage.py collectstatic` + web server / CDN
- Jalankan aplikasi di balik HTTPS

---

## Lisensi

Kickoff
