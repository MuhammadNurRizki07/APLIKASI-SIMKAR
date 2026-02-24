
from flask_sqlalchemy import SQLAlchemy
from datetime import date, datetime

db = SQLAlchemy()

class Departemen(db.Model):
    __tablename__ = 't_departemen'
    id_departemen = db.Column(db.Integer, primary_key=True)
    nama_departemen = db.Column(db.String(100), nullable=False)

class Jabatan(db.Model):
    __tablename__ = 't_jabatan'
    id_jabatan = db.Column(db.Integer, primary_key=True)
    nama_jabatan = db.Column(db.String(100), nullable=False)
    gaji_pokok = db.Column(db.Numeric(12, 2), nullable=False, default=0)

class Karyawan(db.Model):
    __tablename__ = 't_karyawan'
    id_karyawan = db.Column(db.Integer, primary_key=True)
    id_jabatan = db.Column(db.Integer, db.ForeignKey('t_jabatan.id_jabatan'), nullable=True)
    id_departemen = db.Column(db.Integer, db.ForeignKey('t_departemen.id_departemen'), nullable=True)
    nama = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.Enum('L', 'P'), nullable=False)
    tgl_lahir = db.Column(db.Date, nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    tgl_masuk = db.Column(db.Date, nullable=False)
    no_hp = db.Column(db.String(20))
    alamat = db.Column(db.Text)
    status_aktif = db.Column(db.Boolean, nullable=False, default=True)

    jabatan = db.relationship('Jabatan', backref='karyawans', lazy=True)
    departemen = db.relationship('Departemen', backref='karyawans', lazy=True)
    gajis = db.relationship('Gaji', backref='karyawan', lazy=True, cascade="all, delete-orphan")
    absensis = db.relationship('Absensi', backref='karyawan', lazy=True, cascade="all, delete-orphan")

    @property
    def usia_tahun(self):
        today = date.today()
        return today.year - self.tgl_lahir.year - ((today.month, today.day) < (self.tgl_lahir.month, self.tgl_lahir.day))

    @property
    def masa_kerja(self):
        today = date.today()
        years = today.year - self.tgl_masuk.year
        months = today.month - self.tgl_masuk.month
        if today.day < self.tgl_masuk.day:
            months -= 1
        if months < 0:
            years -= 1
            months += 12
        return years, months

class Gaji(db.Model):
    __tablename__ = 't_gaji'
    id_gaji = db.Column(db.Integer, primary_key=True)
    id_karyawan = db.Column(db.Integer, db.ForeignKey('t_karyawan.id_karyawan'), nullable=False)
    tanggal_bayar = db.Column(db.Date, nullable=False)
    gaji = db.Column(db.Numeric(12, 2), nullable=False, default=0)
    periode_bulan = db.Column(db.SmallInteger, nullable=False)
    periode_tahun = db.Column(db.SmallInteger, nullable=False)
    potongan = db.Column(db.Numeric(12, 2), nullable=False, default=0)
    bonus = db.Column(db.Numeric(12, 2), nullable=False, default=0)
    keterangan = db.Column(db.String(255))

    @property
    def total_dibayar(self):
        return (self.gaji or 0) + (self.bonus or 0) - (self.potongan or 0)

class Absensi(db.Model):
    __tablename__ = 't_absensi'
    id_absensi = db.Column(db.Integer, primary_key=True)
    id_karyawan = db.Column(db.Integer, db.ForeignKey('t_karyawan.id_karyawan'), nullable=False)
    tanggal = db.Column(db.Date, nullable=False)
    jam_masuk = db.Column(db.Time, nullable=False)
    jam_keluar = db.Column(db.Time, nullable=True)
    status = db.Column(db.Enum('HADIR','IZIN','SAKIT','CUTI','WFH'), nullable=False, default='HADIR')
    keterangan = db.Column(db.String(255))
    lembur_menit = db.Column(db.Integer, nullable=False, default=0)

    @property
    def durasi_menit(self):
        if not self.jam_keluar:
            return 0
        masuk_dt = datetime.combine(self.tanggal, self.jam_masuk)
        keluar_dt = datetime.combine(self.tanggal, self.jam_keluar)
        return int((keluar_dt - masuk_dt).total_seconds() // 60)
