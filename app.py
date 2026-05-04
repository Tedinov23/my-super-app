import yfinance as yf
import streamlit as st
import pandas as pd
import socket
from cryptography.fernet import Fernet
from datetime import date
import sqlite3

# Import semua fungsi database
from database import (
    create_tables, add_data, view_all_data, delete_data, 
    add_asset, view_assets, save_credential, view_credentials,
    add_fitness_log, view_fitness_logs
)

# Inisialisasi Database
create_tables()

# --- KONFIGURASI ENKRIPSI ---
KEY = "FhvWibOxTKqd8Lyxr7O8KRFTuyFSxS2RYZ70sdP5Oy8=" 
cipher = Fernet(KEY)

# Konfigurasi Halaman Streamlit
st.set_page_config(page_title="My Personal Super-App", layout="wide")

st.title("🚀 Personal Super-App")
st.sidebar.title("Menu Utama")
menu = ["Dashboard", "Inventory", "Finance", "Fitness", "CyberSec"]
choice = st.sidebar.selectbox("Pilih Modul", menu)

# --- MODUL DASHBOARD ---
if choice == "Dashboard":
    st.subheader("📊 Ringkasan Super-App")
    st.write(f"Halo Tedi! Selamat datang di dashboard pribadi kamu.")
    st.info("Gunakan menu di samping untuk mengelola inventaris, keuangan, kebugaran, dan keamanan siber.")

# --- MODUL 1: INVENTORY ---
elif choice == "Inventory":
    st.subheader("📦 Inventory & Maintenance Tracker")
    
    with st.expander("Tambah Barang Baru"):
        col1, col2 = st.columns(2)
        with col1:
            nama = st.text_input("Nama Barang/Komponen")
            kat = st.selectbox("Kategori", ["Kendaraan", "Hobi", "Elektronik", "Alat Kerja"])
        with col2:
            stat = st.text_input("Status (Misal: Bagus, Perlu Ganti)")
            tgl = st.date_input("Tanggal Update", date.today())
        
        if st.button("Simpan Data"):
            add_data(nama, kat, stat, tgl)
            st.success(f"Berhasil menyimpan {nama}")

    st.markdown("---")
    data_inv = view_all_data()
    df_inv = pd.DataFrame(data_inv, columns=["ID", "Nama", "Kategori", "Status", "Tanggal"])
    st.table(df_inv)

    with st.expander("🗑️ Hapus Data Inventory"):
        id_hapus = st.number_input("Masukkan ID yang ingin dihapus", min_value=1, step=1, key="del_inv")
        if st.button("Hapus Barang"):
            delete_data(id_hapus)
            st.warning(f"Data ID {id_hapus} dihapus.")
            st.rerun()

# --- MODUL 2: FINANCE ---
elif choice == "Finance":
    st.subheader("📈 Investment Tracker (IDX & Crypto)")

    with st.expander("➕ Tambah Aset Baru"):
        c1, c2, c3 = st.columns(3)
        with c1:
            simbol = st.text_input("Simbol (Contoh: BBCA.JK atau BTC-USD)")
        with c2:
            jumlah = st.number_input("Jumlah Unit", min_value=0.0)
        with c3:
            harga_beli = st.number_input("Harga Beli Per Unit")
        
        kat = st.selectbox("Kategori Aset", ["Saham IDX", "Crypto", "Reksadana"])
        
        if st.button("Tambah Aset"):
            if simbol:
                add_asset(simbol.upper(), jumlah, harga_beli, kat)
                st.success("Aset berhasil dicatat!")
                st.rerun()

    st.markdown("---")
    data_aset = view_assets()

    if data_aset:
        portfolio_data = []
        for row in data_aset:
            id_a, simb, qty, beli, kateg = row
            
            # --- LOGIKA SILENT FAIL (Agar tidak muncul pesan error kuning/merah) ---
            try:
                ticker = yf.Ticker(simb)
                # Mengambil harga terakhir secara instan
                harga_now = ticker.fast_info['last_price']
                
                if harga_now and harga_now > 0:
                    val_awal = qty * beli
                    val_now = qty * harga_now
                    profit_loss = val_now - val_awal
                    persen = (profit_loss / val_awal) * 100 if val_awal != 0 else 0
                    
                    portfolio_data.append({
                        "ID": id_a,
                        "Simbol": simb,
                        "Qty": qty,
                        "Harga Beli": f"{beli:,.2f}",
                        "Harga Sekarang": f"{harga_now:,.2f}",
                        "Profit/Loss": f"{profit_loss:,.2f}",
                        "Profit (%)": f"{persen:.2f}%"
                    })
            except:
                # Jika gagal tarik data, abaikan saja agar tidak mengganggu UI
                pass
        
        if portfolio_data:
            st.table(pd.DataFrame(portfolio_data))
        else:
            st.warning("Data harga tidak dapat dimuat. Pastikan simbol benar dan koneksi internet aktif.")

        # --- FITUR PEMBERSIH DATA (Untuk menghapus WBSA.JK atau AABD) ---
        with st.expander("🗑️ Bersihkan Data Aset Salah"):
            st.write("Gunakan ID dari tabel di atas untuk menghapus baris yang error.")
            id_hapus_fin = st.number_input("Masukkan ID Aset", min_value=1, step=1, key="del_fin")
            if st.button("Hapus Aset Permanen"):
                conn = sqlite3.connect('my_data.db')
                cursor = conn.cursor()
                cursor.execute('DELETE FROM finance WHERE id=?', (id_hapus_fin,))
                conn.commit()
                conn.close()
                st.success(f"Aset ID {id_hapus_fin} dihapus!")
                st.rerun()
    else:
        st.info("Belum ada aset yang dicatat.")

# --- MODUL 3: FITNESS ---
elif choice == "Fitness":
    st.subheader("🏋️ Fitness & Muscle Progress")
    
    col_input, col_stats = st.columns([1, 2])
    
    with col_input:
        st.write("**Log Latihan Hari Ini**")
        with st.form("fitness_form"):
            ex_name = st.selectbox("Jenis Latihan", ["Bench Press", "Squat", "Deadlift", "Pull Up", "Overhead Press"])
            weight = st.number_input("Beban (kg)", min_value=0.0, step=0.5)
            reps = st.number_input("Reps", min_value=1, step=1)
            sets = st.number_input("Set Ke-", min_value=1, step=1)
            tgl_log = st.date_input("Tanggal", date.today())
            
            if st.form_submit_button("Simpan Log"):
                add_fitness_log(ex_name, weight, reps, sets, tgl_log)
                st.success("Log tersimpan!")

    with col_stats:
        st.write("**Riwayat & Volume Load**")
        logs = view_fitness_logs()
        
        if logs:
            df_fit = pd.DataFrame(logs, columns=["ID", "Latihan", "Beban", "Reps", "Set", "Tanggal"])
            df_fit['Volume'] = df_fit['Beban'] * df_fit['Reps']
            
            st.dataframe(df_fit[["Tanggal", "Latihan", "Beban", "Reps", "Set", "Volume"]], use_container_width=True)
            st.line_chart(df_fit.groupby('Tanggal')['Volume'].sum())
        else:
            st.info("Belum ada data latihan.")

# --- MODUL 4: CYBER SECURITY ---
elif choice == "CyberSec":
    st.subheader("🛡️ Cyber Security Toolkit")
    
    tab1, tab2 = st.tabs(["Port Scanner", "Password Vault"])
    
    with tab1:
        st.write("Scan port terbuka pada IP tertentu")
        target = st.text_input("Target IP/Domain", "127.0.0.1")
        ports = [21, 22, 80, 443, 3306, 8080]
        
        if st.button("Start Scan"):
            results = []
            for port in ports:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                socket.setdefaulttimeout(1)
                result = s.connect_ex((target, port))
                if result == 0:
                    results.append(f"✅ Port {port} is OPEN")
                s.close()
            
            if results:
                for r in results: st.write(r)
            else:
                st.info("Tidak ada port umum yang terbuka.")

    with tab2:
        st.write("Simpan password dengan enkripsi AES")
        with st.form("vault_form"):
            plat = st.text_input("Platform (Misal: GitHub, Bank)")
            user = st.text_input("Username/Email")
            pwd = st.text_input("Password", type="password")
            submit = st.form_submit_button("Simpan Terenkripsi")
            
            if submit:
                encrypted_pwd = cipher.encrypt(pwd.encode()).decode()
                save_credential(plat, user, encrypted_pwd)
                st.success(f"Data {plat} berhasil diamankan!")

        st.markdown("---")
        st.write("**Daftar Akun Tersimpan:**")
        creds = view_credentials()
        for c in creds:
            try:
                decrypted_pwd = cipher.decrypt(c[3].encode()).decode()
                with st.expander(f"🔑 {c[1]} - {c[2]}"):
                    st.code(f"Password: {decrypted_pwd}")
            except:
                st.error(f"Gagal dekripsi password untuk {c[1]}")