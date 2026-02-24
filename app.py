
from flask import Flask, render_template, request, redirect, url_for, flash
from config import Config
from models import db, Departemen, Jabatan, Karyawan, Gaji, Absensi
from utils import parse_date, parse_time
from datetime import date

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

@app.before_request
def create_tables():
    db.create_all()

@app.route("/")
def index():
    total_karyawan = Karyawan.query.count()
    total_departemen = Departemen.query.count()
    total_jabatan = Jabatan.query.count()
    total_gaji_bulan_ini = db.session.query(db.func.sum(Gaji.gaji + Gaji.bonus - Gaji.potongan)).filter(
        Gaji.periode_bulan == date.today().month,
        Gaji.periode_tahun == date.today().year
    ).scalar() or 0
    return render_template("index.html",
                           total_karyawan=total_karyawan,
                           total_departemen=total_departemen,
                           total_jabatan=total_jabatan,
                           total_gaji_bulan_ini=total_gaji_bulan_ini)

# Departemen
@app.route("/departemen")
def departemen_list():
    items = Departemen.query.order_by(Departemen.nama_departemen).all()
    return render_template("departemen_list.html", items=items)

@app.route("/departemen/new", methods=["GET", "POST"]) 
def departemen_new():
    if request.method == "POST":
        nama = request.form.get("nama_departemen")
        if not nama:
            flash("Nama departemen wajib diisi", "danger")
        else:
            db.session.add(Departemen(nama_departemen=nama))
            db.session.commit()
            flash("Departemen ditambahkan", "success")
            return redirect(url_for("departemen_list"))
    return render_template("departemen_form.html", item=None)

@app.route("/departemen/<int:id>/edit", methods=["GET", "POST"]) 
def departemen_edit(id):
    item = Departemen.query.get_or_404(id)
    if request.method == "POST":
        nama = request.form.get("nama_departemen")
        if not nama:
            flash("Nama departemen wajib diisi", "danger")
        else:
            item.nama_departemen = nama
            db.session.commit()
            flash("Departemen diperbarui", "success")
            return redirect(url_for("departemen_list"))
    return render_template("departemen_form.html", item=item)

@app.route("/departemen/<int:id>/delete", methods=["POST"]) 
def departemen_delete(id):
    item = Departemen.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    flash("Departemen dihapus", "success")
    return redirect(url_for("departemen_list"))

# Jabatan
@app.route("/jabatan")
def jabatan_list():
    items = Jabatan.query.order_by(Jabatan.nama_jabatan).all()
    return render_template("jabatan_list.html", items=items)

@app.route("/jabatan/new", methods=["GET", "POST"]) 
def jabatan_new():
    if request.method == "POST":
        nama = request.form.get("nama_jabatan")
        gaji_pokok = request.form.get("gaji_pokok", "0")
        if not nama:
            flash("Nama jabatan wajib diisi", "danger")
        else:
            db.session.add(Jabatan(nama_jabatan=nama, gaji_pokok=gaji_pokok))
            db.session.commit()
            flash("Jabatan ditambahkan", "success")
            return redirect(url_for("jabatan_list"))
    return render_template("jabatan_form.html", item=None)

@app.route("/jabatan/<int:id>/edit", methods=["GET", "POST"]) 
def jabatan_edit(id):
    item = Jabatan.query.get_or_404(id)
    if request.method == "POST":
        item.nama_jabatan = request.form.get("nama_jabatan")
        item.gaji_pokok = request.form.get("gaji_pokok", "0")
        db.session.commit()
        flash("Jabatan diperbarui", "success")
        return redirect(url_for("jabatan_list"))
    return render_template("jabatan_form.html", item=item)

@app.route("/jabatan/<int:id>/delete", methods=["POST"]) 
def jabatan_delete(id):
    item = Jabatan.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    flash("Jabatan dihapus", "success")
    return redirect(url_for("jabatan_list"))

# Karyawan
@app.route("/karyawan")
def karyawan_list():
    items = Karyawan.query.order_by(Karyawan.nama).all()
    return render_template("karyawan_list.html", items=items)

@app.route("/karyawan/new", methods=["GET", "POST"]) 
def karyawan_new():
    jabatans = Jabatan.query.all()
    departemens = Departemen.query.all()
    if request.method == "POST":
        nama = request.form.get("nama")
        gender = request.form.get("gender")
        tgl_lahir = parse_date(request.form.get("tgl_lahir"))
        email = request.form.get("email")
        tgl_masuk = parse_date(request.form.get("tgl_masuk"))
        id_jabatan = request.form.get("id_jabatan") or None
        id_departemen = request.form.get("id_departemen") or None
        no_hp = request.form.get("no_hp")
        alamat = request.form.get("alamat")
        status_aktif = bool(request.form.get("status_aktif"))

        if not all([nama, gender, tgl_lahir, email, tgl_masuk]):
            flash("Field wajib tidak lengkap.", "danger")
        else:
            k = Karyawan(
                nama=nama, gender=gender, tgl_lahir=tgl_lahir, email=email,
                tgl_masuk=tgl_masuk, id_jabatan=id_jabatan, id_departemen=id_departemen,
                no_hp=no_hp, alamat=alamat, status_aktif=status_aktif
            )
            db.session.add(k)
            try:
                db.session.commit()
                flash("Karyawan ditambahkan", "success")
                return redirect(url_for("karyawan_list"))
            except Exception as e:
                db.session.rollback()
                flash(f"Error: {e}", "danger")
    return render_template("karyawan_form.html", item=None, jabatans=jabatans, departemens=departemens)

@app.route("/karyawan/<int:id>/edit", methods=["GET", "POST"]) 
def karyawan_edit(id):
    item = Karyawan.query.get_or_404(id)
    jabatans = Jabatan.query.all()
    departemens = Departemen.query.all()
    if request.method == "POST":
        item.nama = request.form.get("nama")
        item.gender = request.form.get("gender")
        item.tgl_lahir = parse_date(request.form.get("tgl_lahir"))
        item.email = request.form.get("email")
        item.tgl_masuk = parse_date(request.form.get("tgl_masuk"))
        item.id_jabatan = int(request.form.get("id_jabatan")) if request.form.get("id_jabatan") else None
        item.id_departemen = int(request.form.get("id_departemen")) if request.form.get("id_departemen") else None
        item.no_hp = request.form.get("no_hp")
        item.alamat = request.form.get("alamat")
        item.status_aktif = bool(request.form.get("status_aktif"))
        try:
            db.session.commit()
            flash("Karyawan diperbarui", "success")
            return redirect(url_for("karyawan_list"))
        except Exception as e:
            db.session.rollback()
            flash(f"Error: {e}", "danger")
    return render_template("karyawan_form.html", item=item, jabatans=jabatans, departemens=departemens)

@app.route("/karyawan/<int:id>/delete", methods=["POST"]) 
def karyawan_delete(id):
    item = Karyawan.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    flash("Karyawan dihapus", "success")
    return redirect(url_for("karyawan_list"))

# Gaji
@app.route("/gaji")
def gaji_list():
    items = Gaji.query.order_by(Gaji.periode_tahun.desc(), Gaji.periode_bulan.desc()).all()
    return render_template("gaji_list.html", items=items)

@app.route("/gaji/new", methods=["GET", "POST"]) 
def gaji_new():
    karyawans = Karyawan.query.order_by(Karyawan.nama).all()
    if request.method == "POST":
        id_karyawan = int(request.form.get("id_karyawan"))
        tanggal_bayar = parse_date(request.form.get("tanggal_bayar"))
        gaji = request.form.get("gaji") or "0"
        periode_bulan = int(request.form.get("periode_bulan"))
        periode_tahun = int(request.form.get("periode_tahun"))
        potongan = request.form.get("potongan") or "0"
        bonus = request.form.get("bonus") or "0"
        keterangan = request.form.get("keterangan")
        g = Gaji(id_karyawan=id_karyawan, tanggal_bayar=tanggal_bayar, gaji=gaji,
                 periode_bulan=periode_bulan, periode_tahun=periode_tahun,
                 potongan=potongan, bonus=bonus, keterangan=keterangan)
        db.session.add(g)
        db.session.commit()
        flash("Pembayaran gaji ditambahkan", "success")
        return redirect(url_for("gaji_list"))
    return render_template("gaji_form.html", karyawans=karyawans, item=None)

@app.route("/gaji/<int:id>/delete", methods=["POST"]) 
def gaji_delete(id):
    item = Gaji.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    flash("Transaksi gaji dihapus", "success")
    return redirect(url_for("gaji_list"))

# Absensi
@app.route("/absensi")
def absensi_list():
    items = Absensi.query.order_by(Absensi.tanggal.desc()).limit(200).all()
    return render_template("absensi_list.html", items=items)

@app.route("/absensi/new", methods=["GET", "POST"]) 
def absensi_new():
    karyawans = Karyawan.query.order_by(Karyawan.nama).all()
    if request.method == "POST":
        id_karyawan = int(request.form.get("id_karyawan"))
        tanggal = parse_date(request.form.get("tanggal"))
        jam_masuk = parse_time(request.form.get("jam_masuk"))
        jam_keluar = request.form.get("jam_keluar")
        jam_keluar = parse_time(jam_keluar) if jam_keluar else None
        status = request.form.get("status")
        keterangan = request.form.get("keterangan")
        lembur_menit = int(request.form.get("lembur_menit") or 0)

        a = Absensi(id_karyawan=id_karyawan, tanggal=tanggal, jam_masuk=jam_masuk,
                    jam_keluar=jam_keluar, status=status, keterangan=keterangan,
                    lembur_menit=lembur_menit)
        db.session.add(a)
        db.session.commit()
        flash("Absensi ditambahkan", "success")
        return redirect(url_for("absensi_list"))
    return render_template("absensi_form.html", karyawans=karyawans, item=None)

@app.route("/absensi/<int:id>/delete", methods=["POST"]) 
def absensi_delete(id):
    item = Absensi.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    flash("Absensi dihapus", "success")
    return redirect(url_for("absensi_list"))

if __name__ == "__main__":
    app.run(debug=True)
