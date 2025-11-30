import streamlit as st
import pandas as pd
import os
from datetime import date, datetime

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="Hanzol Finance Final", page_icon="💎", layout="wide")

# DATABASE FILE
FILE_USERS = 'data_users.csv'         
FILE_GAJI = 'data_gaji_bulanan.csv'
FILE_HARIAN = 'data_pengeluaran_harian.csv'

# --- FUNGSI AUTH & DATA ---
def load_users():
    if not os.path.exists(FILE_USERS):
        return pd.DataFrame(columns=['username', 'password'])
    return pd.read_csv(FILE_USERS, dtype=str)

def register_user(username, password):
    users = load_users()
    if not users.empty and username in users['username'].values:
        return False
    new_user = pd.DataFrame({'username': [username], 'password': [password]})
    pd.concat([users, new_user], ignore_index=True).to_csv(FILE_USERS, index=False)
    return True

def check_login(username, password):
    users = load_users()
    if users.empty: return False
    match = users[(users['username'] == username) & (users['password'] == str(password))]
    return not match.empty

def simpan_gaji(bulan, tahun, total, rincian):
    # Kolom disesuaikan biar konsisten: 'Total' (bukan Total Gaji)
    data = {'Waktu': [datetime.now().strftime("%Y-%m-%d")], 'Periode': [f"{bulan} {tahun}"], 'Total': [total], 'Rincian': [rincian]}
    df_new = pd.DataFrame(data)
    if os.path.exists(FILE_GAJI):
        df_old = pd.read_csv(FILE_GAJI)
        df_gabung = pd.concat([df_old, df_new], ignore_index=True)
    else:
        df_gabung = df_new
    df_gabung.to_csv(FILE_GAJI, index=False)

def simpan_harian(tanggal, item, kategori, harga):
    data = {'Tanggal': [tanggal], 'Item': [item], 'Kategori': [kategori], 'Harga': [harga]}
    df_new = pd.DataFrame(data)
    if os.path.exists(FILE_HARIAN):
        df_old = pd.read_csv(FILE_HARIAN)
        df_gabung = pd.concat([df_old, df_new], ignore_index=True)
    else:
        df_gabung = df_new
    df_gabung.to_csv(FILE_HARIAN, index=False)

# --- CEK LOGIN STATE ---
if 'status_login' not in st.session_state:
    st.session_state['status_login'] = False
if 'user_aktif' not in st.session_state:
    st.session_state['user_aktif'] = ""

# ==========================================
# BAGIAN 1: LOGIN
# ==========================================
if not st.session_state['status_login']:
    st.title("🔐 Hanzol Secure Access")
    t_log, t_reg = st.tabs(["Login", "Daftar Baru"])
    
    with t_log:
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")
        if st.button("Masuk"):
            if check_login(u, p):
                st.session_state['status_login'] = True
                st.session_state['user_aktif'] = u
                st.rerun()
            else:
                st.error("Gagal Login!")
    
    with t_reg:
        nu = st.text_input("Username Baru")
        np = st.text_input("Password Baru", type="password")
        if st.button("Daftar"):
            if register_user(nu, np): st.success("Sukses! Silakan Login.")
            else: st.error("Username terpakai.")

# ==========================================
# BAGIAN 2: APLIKASI UTAMA
# ==========================================
else:
    with st.sidebar:
        st.write(f"Halo, **{st.session_state['user_aktif']}**")
        if st.button("Logout"):
            st.session_state['status_login'] = False
            st.rerun()
        st.divider()
        # Hitung Saldo Realtime
        tg, th = 0, 0
        if os.path.exists(FILE_GAJI): tg = pd.read_csv(FILE_GAJI)['Total'].sum()
        if os.path.exists(FILE_HARIAN): th = pd.read_csv(FILE_HARIAN)['Harga'].sum()
        st.metric("Total Pemasukan", f"Rp {tg:,}")
        st.metric("Total Pengeluaran", f"Rp {th:,}")
        st.metric("Sisa Uang", f"Rp {tg - th:,}", delta_color="normal")

    st.title("💰 Sistem Keuangan Hanzol")
    t1, t2, t3, t4 = st.tabs(["Input Gaji", "Input Jajan", "Laporan Grafik", "Edit Data"])

    # TAB 1: INPUT GAJI
    with t1:
        st.header("💸 Pemasukan Bulanan")
        c1, c2 = st.columns(2)
        with c1:
            bln = st.selectbox("Bulan", ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"])
            thn = st.number_input("Tahun", 2025)
        with c2:
            upah = st.number_input("Upah Harian", 121000, step=5000)
            hari = st.slider("Masuk Hari", 1, 31, 24)
        
        pokok = upah * hari
        st.subheader("Lembur & Lainnya")
        metode = st.radio("Metode", ["Shift", "Jam", "Nominal"], horizontal=True)
        ulembur = 0
        if metode == "Shift": ulembur = st.number_input("Hari Lembur", 0) * upah
        elif metode == "Jam": ulembur = st.number_input("Jam Lembur", 0) * st.number_input("Tarif/Jam", 20000)
        else: ulembur = st.number_input("Uang Lembur", 0)
        
        ulain = st.number_input("Penghasilan Lain", 0)
        total = pokok + ulembur + ulain
        
        st.success(f"Total: Rp {total:,}")
        if st.button("Simpan Gaji"):
            rincian = f"Pokok: {pokok}, Lembur: {ulembur}, Lain: {ulain}"
            simpan_gaji(bln, thn, total, rincian)
            st.success("Tersimpan!")

    # TAB 2: INPUT JAJAN
    with t2:
        st.header("📝 Pengeluaran Harian")
        c_in1, c_in2 = st.columns(2)
        with c_in1:
            tgl = st.date_input("Tanggal", date.today())
            item = st.text_input("Item")
        with c_in2:
            kat = st.selectbox("Kategori", ["Makan", "Transport", "Rokok", "Pulsa", "Lainnya"])
            hrg = st.number_input("Harga", 0, step=1000)
        
        if st.button("Simpan Pengeluaran"):
            if item and hrg > 0:
                simpan_harian(tgl, item, kat, hrg)
                st.success("Tersimpan!")

    # TAB 3: GRAFIK
    with t3:
        st.header("📊 Analisa")
        if os.path.exists(FILE_HARIAN):
            df = pd.read_csv(FILE_HARIAN)
            df['Tanggal'] = pd.to_datetime(df['Tanggal'])
            per = st.selectbox("Periode", ["Harian", "Minguan", "Bulanan"])
            if per == "Harian": df_grp = df.groupby('Tanggal')['Harga'].sum()
            elif per == "Minguan": df_grp = df.set_index('Tanggal').resample('W')['Harga'].sum()
            elif per == "Bulanan": df_grp = df.set_index('Tanggal').resample('M')['Harga'].sum()
            st.line_chart(df_grp)
        else:
            st.info("Belum ada data pengeluaran.")

    # TAB 4: EDIT DATA (INI DIA!)
    with t4:
        st.header("✏️ Koreksi Data")
        st.caption("Klik angka di tabel untuk mengedit, lalu tekan tombol Simpan.")
        
        # BAGIAN 1: EDIT JAJAN
        st.subheader("1. Tabel Pengeluaran (Jajan)")
        if os.path.exists(FILE_HARIAN):
            df_h = pd.read_csv(FILE_HARIAN)
            # Editor Harian
            edit_h = st.data_editor(df_h, num_rows="dynamic", use_container_width=True, key="editor_harian")
            if st.button("💾 Simpan Koreksi Jajan"):
                edit_h.to_csv(FILE_HARIAN, index=False)
                st.success("Data Jajan Berhasil Diupdate!")
                st.rerun()
        else:
            st.warning("⚠️ Data Jajan Kosong. Input dulu di Tab 2.")

        st.divider()

        # BAGIAN 2: EDIT GAJI (YANG ABANG CARI)
        st.subheader("2. Tabel Pemasukan (Gaji)")
        if os.path.exists(FILE_GAJI):
            df_g = pd.read_csv(FILE_GAJI)
            # Editor Gaji
            edit_g = st.data_editor(df_g, num_rows="dynamic", use_container_width=True, key="editor_gaji")
            if st.button("💾 Simpan Koreksi Gaji"):
                edit_g.to_csv(FILE_GAJI, index=False)
                st.success("Data Gaji Berhasil Diupdate!")
                st.rerun()
        else:
            st.warning("⚠️ Data Gaji Kosong. Input dulu di Tab 1 (Input Gaji).")