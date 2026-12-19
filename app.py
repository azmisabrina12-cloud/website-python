from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'schneider-batam'

def get_db():
    conn = sqlite3.connect('stock.db')
    conn.execute('CREATE TABLE IF NOT EXISTS barang (id INTEGER PRIMARY KEY AUTOINCREMENT, nama TEXT, kategori TEXT, stok INTEGER, harga INTEGER)')
    conn.execute('CREATE TABLE IF NOT EXISTS transaksi (id INTEGER PRIMARY KEY AUTOINCREMENT, nama TEXT, jenis TEXT, jumlah INTEGER, tanggal TEXT)')
    return conn

@app.route('/')
def index():
    return redirect('/login')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        if request.form['username'] == 'admin' and request.form['password'] == 'admin123':
            session['login'] = True
            return redirect('/dashboard')
        else:
            return render_template('login.html', error='Username / Password salah!')
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'login' not in session:
        return redirect('/login')
    conn = get_db()
    barang = conn.execute('SELECT * FROM barang').fetchall()
    transaksi = conn.execute('SELECT * FROM transaksi ORDER BY id DESC').fetchall()
    conn.close()
    total_nilai = sum(b[3] * b[4] for b in barang)
    return render_template('dashboard.html', barang=barang, transaksi=transaksi, total_nilai=total_nilai)
@app.route('/add', methods=['POST'])
def add():
    conn = get_db()
    conn.execute('INSERT INTO barang (nama,kategori,stok,harga) VALUES (?,?,?,?)',
                 (request.form['nama'], request.form['kategori'], request.form['stok'], request.form['harga']))
    conn.commit(); conn.close()
    return redirect('/dashboard')

@app.route('/mutasi', methods=['POST'])
def mutasi():
    nama = request.form['nama_barang']
    jenis = request.form['jenis'] # Masuk / Keluar
    jumlah = int(request.form['jumlah'])
    # Tanggal + Hari otomatis
    sekarang = datetime.now()
    hari = ['Senin','Selasa','Rabu','Kamis','Jumat','Sabtu','Minggu'][sekarang.weekday()]
    tanggal = f"{hari}, {sekarang.strftime('%d-%m-%Y %H:%M')}"
    
    conn = get_db()
    # Update stok
    if jenis == 'Masuk':
        conn.execute('UPDATE barang SET stok = stok + ? WHERE nama=?', (jumlah, nama))
    else:
        conn.execute('UPDATE barang SET stok = stok - ? WHERE nama=?', (jumlah, nama))
    # Simpan riwayat
    conn.execute('INSERT INTO transaksi (nama,jenis,jumlah,tanggal) VALUES (?,?,?,?)', (nama, jenis, jumlah, tanggal))
    conn.commit(); conn.close()
    return redirect('/dashboard')

@app.route('/delete/<int:id>')
def delete(id):
    conn = get_db()
    conn.execute('DELETE FROM barang WHERE id=?', (id,))
    conn.commit(); conn.close()
    return redirect('/dashboard')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == '__main__':
    app.run(debug=True)