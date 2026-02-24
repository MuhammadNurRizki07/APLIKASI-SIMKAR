
# Aplikasi Manajemen Karyawan (Flask + MySQL + Bootstrap)

## Prasyarat
- Python 3.10+
- MySQL Server (database `db_karyawan`)
- Kredensial MySQL (user, password)

## Setup
1. Ekstrak ZIP ini.
2. (Opsional) Buat virtualenv dan install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Buat file `.env` berdasarkan `.env.example` dan sesuaikan kredensial. generate secret key : 
   ```bash
   python -c "import secrets; print(secrets.token_hex(16))"
   ```
4. Buat database & tabel:
   - Opsi A: Jalankan `schema.sql` di MySQL.
   - Opsi B: Biarkan `db.create_all()` membuat tabel otomatis saat aplikasi pertama kali diakses (pastikan database sudah ada).
5. Jalankan aplikasi:
   ```bash
   python app.py
   ```
6. Akses di browser: `http://localhost:5000`

## Fitur
- CRUD: Karyawan, Jabatan, Departemen, Gaji, Absensi
- Perhitungan otomatis: Usia & Masa Kerja, Durasi kerja (menit)
- Bootstrap 5 via CDN (template sederhana)

## Catatan
- Email karyawan **unique**.
- Format tanggal `YYYY-MM-DD`, jam `HH:MM`.
