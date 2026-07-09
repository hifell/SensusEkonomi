import streamlit as st
import google.generativeai as genai
import json
import pandas as pd
import os
import shutil
import excel_handler
import kbli_data

# 1. Konfigurasi API Gemini (Load from local .env or environment)
if os.path.exists(".env"):
    with open(".env", "r") as f:
        for line in f:
            if line.strip() and not line.startswith("#"):
                parts = line.strip().split("=", 1)
                if len(parts) == 2:
                    os.environ[parts[0].strip()] = parts[1].strip()

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
# Try fallback to streamlit secrets
if not GEMINI_API_KEY:
    try:
        GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass


# 2. Definisikan Otak AI berdasarkan Aturan Rumus Spreadsheet
SYSTEM_INSTRUCTION = """
Anda adalah Asisten Sensus Ekonomi Lapangan untuk wilayah Pacul RT 01.
Tugas Anda adalah membantu petugas sensus menghasilkan data ekonomi yang LENGKAP, WAJAR (NORMAL), dan TIDAK ANOMALI untuk warga yang tidak terbuka ("ngeles") saat diwawancarai.

Berdasarkan data dasar yang diketahui (seperti nama, pekerjaan, daya listrik, jumlah ART), Anda harus menghasilkan estimasi data keuangan keluarga dan usaha secara otomatis yang memenuhi aturan-aturan berikut:

BATASAN LOGIKA DOMESTIK (PENGELUARAN):
- Pengeluaran makan seminggu per kepala (ART - Anggota Rumah Tangga) berkisar Rp 70.000 - Rp 140.000.
  Contoh: Jika ART=4, pengeluaran makan seminggu berkisar Rp 280.000 - Rp 560.000.
- Pengeluaran non-makanan bulanan berkisar Rp 500.000 - Rp 1.500.000 (sesuaikan dengan daya listrik rumah, misal 450VA = Rp 500rb - 900rb, 900VA = Rp 800rb - 1.5jt).
- Pulsa & Internet berkisar Rp 50.000 - Rp 250.000.
- Pendapatan Rumah Tangga Bulanan minimal harus lebih besar dari total pengeluaran rumah tangga sebulan (makanan + non-makanan + pulsa) agar tidak minus (selisih positif).

BATASAN LOGIKA USAHA (DAGANG/JASA):
- Jika tipe usaha adalah Dagang (warung makan, kelontong, serabi, bakso, laundry, dll):
  * Biaya Kulakan wajib berkisar 65% - 75% dari Total Omzet Tahunan.
  * Biaya Operasional wajib berkisar 10% - 25% dari Total Omzet Tahunan.
  * Laba Usaha Bersih (pendapatan dikurangi semua pengeluaran usaha) wajib berkisar 10% - 40% dari Omzet.
- Catatan: Semua input usaha dihitung per TAHUN. Jika bulanan, kalikan 12.

BATASAN LOGIKA USAHA PERTANIAN (PADI/KACANG HIJAU):
- Lahan pertanian biasanya diukur dalam: 1 bahu = 7000 m², 1/4 bahu = 1750 m², 1 hektar = 10000 m².
- Untuk panen Padi skala 1/4 bahu (3 kali panen setahun):
  * Bagus: 1138 - 1400 kg per panen (estimasi uang: Rp 7.397.000 - Rp 9.100.000 per panen pada harga Rp 6.500/kg).
  * Sedang: 875 - 1050 kg per panen (estimasi uang: Rp 5.687.000 - Rp 6.825.000 per panen pada harga Rp 6.500/kg).
  * Jelek: 525 - 700 kg per panen (estimasi uang: Rp 3.412.000 - Rp 4,550,000 per panen pada harga Rp 6.500/kg).
- Kalikan estimasi panen dengan jumlah siklus panen setahun (biasanya 3 kali) untuk mendapatkan omzet tahunan.
- Biaya upah, produksi, operasional tani wajib disesuaikan secara logis agar tidak anomali.

LOGIKA ESTIMASI OTOMATIS:
- Estimasikan pendapatan dan pengeluaran secara wajar berdasarkan data listrik dan pekerjaan.
  * Misal: Pekerjaan 'Buruh Pabrik', ART 3, listrik 450VA. Berarti pendapatan sebulan berkisar Rp 2.500.000 - Rp 3.500.000. Makan seminggu Rp 250.000, non-makanan sebulan Rp 600.000.
  * Misal: Pekerjaan 'Warung Kelontong', ART 4, listrik 900VA. Berarti omzet usaha tahunan berkisar Rp 60.000.000 - Rp 100.000.000. Hitung kulakan, operasional, dan laba bersih agar rasionya tepat.

ATURAN PEMILIHAN TIPE:
- "Dagang": pedagang, penjual, warung, toko, jasa (laundry, bengkel, salon, katering, dll) — apapun yang ada transaksi jual beli atau jasa berbayar dengan omzet.
- "Pertanian": petani padi, kacang, sayur, peternak, nelayan, budidaya ikan — ada hasil panen/produksi.
- "Brilink": agen BRILink, agen pulsa/ppob, agen perbankan — bisnis berbasis komisi transaksi.
- "Pekerja Kasar": buruh tani, buruh bangunan, kuli angkut, tukang, sopir, ojek, cleaning service — upah harian/mingguan, tidak punya usaha sendiri.
- "PROFESIONAL": guru, dokter, perawat, bidan, PNS, TNI, POLRI, insinyur, akuntan, pengacara — gaji bulanan tetap, biasanya berpendidikan.
- "Other": pensiunan, ibu rumah tangga, tidak bekerja, atau yang tidak masuk kategori di atas.

Output Anda HARUS berupa objek JSON bersih tanpa markdown ```json ... ``` dengan format:
{
  "nama": "Nama Warga",
  "usaha": "Jenis Pekerjaan/Usaha spesifik",
  "listrik_sebulan": "Daya / Biaya (misal: '900 / 150,000')",
  "id_listrik": "ID Listrik atau string acak 10 digit jika tidak ada",
  "pulsa_internet": 100000,
  "makan_seminggu": 280000,
  "non_makanan_sebulan": 800000,
  "non_makanan_setahun": 1200000,
  "art": 4,
  "total_pendapatan_bulanan": 3500000,
  "usaha_details": {
    "tipe": "Dagang|Pertanian|Brilink|Pekerja Kasar|PROFESIONAL|Other",
    "upah": 0,
    "b_produksi": 0,
    "kulakan": 48000000,
    "b_operasional": 12000000,
    "b_non_operasional": 2000000,
    "pendapatan": 72000000
  },
  "ai_explanation": "Penjelasan logis mengapa angka ini dihasilkan agar petugas mengerti logikanya."
}
"""

# Backup original Excel as template if not already backed up
if not os.path.exists("hitung_se_2026_template.xlsx") and os.path.exists("hitung_se_2026.xlsx"):
    shutil.copy("hitung_se_2026.xlsx", "hitung_se_2026_template.xlsx")

# --- Streamlit Layout & Aesthetics ---
st.set_page_config(
    page_title="Asisten Sensus Ekonomi BPS 2026",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Style for Premium Look
st.markdown("""
<style>
    .main {
        background-color: #0d1117;
        color: #c9d1d9;
        font-family: 'Inter', sans-serif;
    }
    h1, h2, h3 {
        color: #58a6ff !important;
        font-weight: 700;
    }
    .stButton>button {
        background-color: #238636;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 8px 20px;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #2ea043;
        transform: translateY(-2px);
    }
    .metric-card {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        transition: all 0.3s ease;
    }
    .metric-card:hover {
        border-color: #58a6ff;
        transform: translateY(-3px);
    }
    .metric-val {
        font-size: 28px;
        font-weight: bold;
        color: #58a6ff;
    }
    .metric-label {
        font-size: 14px;
        color: #8b949e;
        text-transform: uppercase;
        margin-bottom: 5px;
    }
    .validation-box {
        border-radius: 8px;
        padding: 12px;
        margin-bottom: 10px;
        border-left: 5px solid;
    }
    .val-pass {
        background-color: rgba(46, 160, 67, 0.15);
        border-left-color: #2ea043;
        color: #56d364;
    }
    .val-warn {
        background-color: rgba(210, 153, 34, 0.15);
        border-left-color: #d29922;
        color: #e3b341;
    }
    .val-error {
        background-color: rgba(248, 81, 73, 0.15);
        border-left-color: #f85149;
        color: #ff7b72;
    }
</style>
""", unsafe_allow_html=True)

st.title("Data Sensus Ekonomi")
st.caption("Gunakan AI untuk menghasilkan data pengeluaran dan pendapatan warga yang normal, realistis, dan 100% konsisten dengan logika spreadsheet BPS.")

# --- SIDEBAR STATISTICS & CONTROLS ---
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/2/28/Lambang_Badan_Pusat_Statistik_%28BPS%29_Indonesia.svg", width=120)
st.sidebar.markdown("### 🎛️ Control Panel Sensus")

# Helper to load existing data
df_existing = excel_handler.get_existing_data()

# Calculate stats
total_rt = len(df_existing) if not df_existing.empty else 0
avg_art = 0
avg_exp = 0
total_usaha = 0

if total_rt > 0:
    try:
        avg_art = df_existing['art'].dropna().mean()
        exp_vals = df_existing['rata2 pengeluaran rumah tangga sebulan'].dropna()
        avg_exp = exp_vals.mean()
        total_usaha = df_existing['usaha'].dropna().apply(lambda x: 1 if x and 'tak kerja' not in str(x).lower() and 'tidak kerja' not in str(x).lower() else 0).sum()
    except Exception:
        pass

st.sidebar.markdown(f"""
- **Total RT Terdaftar (Master):** `{total_rt}` Keluarga
- **Rata-rata Anggota (ART):** `{avg_art:.1f}` Jiwa
- **Total Pelaku Usaha:** `{total_usaha}` RT
""")

st.sidebar.markdown("---")

# API Key Config in Sidebar
st.sidebar.markdown("### 🔑 API Key Gemini")
if not GEMINI_API_KEY:
    st.sidebar.warning("Gemini API Key belum terkonfigurasi. Isikan di bawah atau taruh di file `.env`.")
    input_key = st.sidebar.text_input("Gemini API Key:", type="password", key="sidebar_api_key_input")
    if input_key:
        GEMINI_API_KEY = input_key
else:
    with st.sidebar.expander("⚙️ Ganti / Lihat API Key"):
        input_key = st.sidebar.text_input("Gemini API Key:", value=GEMINI_API_KEY, type="password", key="sidebar_api_key_override")
        if input_key:
            GEMINI_API_KEY = input_key

# Configure genai dynamically
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

st.sidebar.markdown("---")

# Reset Operations
st.sidebar.markdown("### ⚙️ Pengaturan Template")
if st.sidebar.button("🔄 Reset ke Data Awal Template"):
    if os.path.exists("hitung_se_2026_template.xlsx"):
        shutil.copy("hitung_se_2026_template.xlsx", "hitung_se_2026.xlsx")
        st.sidebar.success("Database Excel berhasil di-reset ke data bawaan!")
        st.rerun()
    else:
        st.sidebar.error("Template cadangan tidak ditemukan.")

# --- MAIN DASHBOARD METRICS ---
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Keluarga Terdata (Master)</div>
        <div class="metric-val">{total_rt}</div>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Rata-rata ART</div>
        <div class="metric-val">{avg_art:.1f} Orang</div>
    </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Rata-rata Pengeluaran RT</div>
        <div class="metric-val">Rp {avg_exp:,.0f}</div>
    </div>
    """, unsafe_allow_html=True)
with col4:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Pelaku Usaha Aktif</div>
        <div class="metric-val">{total_usaha} RT</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# --- APP TABS ---
tab_ai, tab_master, tab_kbli, tab_guidelines = st.tabs([
    "🪄 Generator Data AI & Unduh Excel", 
    "📊 Tabel Database Master",
    "🏭 Pencarian KBLI 2025",
    "📖 Panduan Aturan BPS"
])

# Initialize session state for generated form data
if 'generated_form_data' not in st.session_state:
    st.session_state.generated_form_data = None

# --- TAB 1: AI GENERATOR ---
with tab_ai:
    st.subheader("Langkah 1: Masukkan Data Dasar Warga Yang Diketahui")
    st.write("Jika warga tertutup atau menolak menjawab secara lengkap, isi data dasar seadanya di bawah. AI akan membantu melengkapi semua kolom agar logis dan tidak anomali.")
    
    col_in1, col_in2 = st.columns(2)
    with col_in1:
        in_nama = st.text_input("Nama Kepala Keluarga", placeholder="Contoh: Pak Slamet")
        in_art = st.number_input("Jumlah Anggota Rumah Tangga (ART)", min_value=1, max_value=15, value=3)
        in_listrik = st.selectbox("Daya / Estimasi Biaya Listrik Bulanan", [
            "450 / 50,000",
            "450 / 80,000",
            "900 / 120,000",
            "900 / 160,000",
            "1300 / 250,000",
            "1300 / 350,000",
            "2200 / 500,000",
            "2200 / 750,000",
            "3500 / 1,000,000",
            "3500 / 1,500,000",
            "5500+ / > 2,000,000"
        ])
    with col_in2:
        in_tipe = st.selectbox(
            "Tipe Pekerjaan/Usaha Utama", 
            ["Dagang", "Pertanian", "Brilink", "Pekerja Kasar", "PROFESIONAL", "Other (Karyawan/Wiraswasta Lain)"],
            help="Pilih usaha utama (penghasilan terbesar). Brilink dipisah karena memiliki tabel rumus excel khusus dari BPS. Pilihan terbatas sesuai format rumus di Sheet1 template BPS."
        )
        in_usaha_spec = st.text_input(
            "Detail Pekerjaan/Nama Usaha", 
            placeholder="Contoh: Jual Serabi, Petani Padi, Buruh Bangunan",
            help="Tulis detail usaha, termasuk jika ada usaha ganda (misal: 'Warung Kelontong & Sawah Padi'). AI akan otomatis menghitung gabungan pendapatannya."
        )
        in_catatan = st.text_area(
            "Catatan Tambahan / Perilaku Warga (Opsional)", 
            placeholder="Contoh: Warga memiliki warung bakso tapi juga ada sawah 1/4 bahu. Agak tertutup masalah keuntungan sawah.",
            help="Tuliskan di sini jika warga memiliki lebih dari satu pekerjaan/sumber penghasilan agar AI bisa menggabungkan kalkulasi keuangannya secara wajar."
        )
        
    if st.button("🪄 Bantu AI Lengkapi & Generate Data"):
        if not GEMINI_API_KEY:
            st.error("🔑 Maaf, Gemini API Key belum terkonfigurasi. Silakan masukkan API Key Anda di sidebar (sebelah kiri) terlebih dahulu.")
        elif not in_nama or not in_usaha_spec:
            st.warning("Mohon isi Nama Kepala Keluarga dan Detail Pekerjaan.")
        else:
            with st.spinner("AI sedang menghitung & menyusun data sensus yang wajar dan logis..."):
                try:
                    # Construct prompt for Gemini
                    user_prompt = f"""
                    Bantu saya melengkapi data sensus warga dengan rincian berikut:
                    - Nama: {in_nama}
                    - Tipe Pekerjaan/Usaha: {in_tipe}
                    - Detail Pekerjaan: {in_usaha_spec}
                    - Daya & Biaya Listrik: {in_listrik}
                    - Jumlah ART: {in_art}
                    - Catatan Lapangan: {in_catatan}

                    Hasilkan estimasi data sensus lengkap yang tidak anomali sesuai dengan batasan logika BPS.
                    """
                    
                    model = genai.GenerativeModel(
                        model_name="models/gemini-2.5-flash",
                        system_instruction=SYSTEM_INSTRUCTION
                    )
                    response = model.generate_content(user_prompt)
                    
                    raw_text = response.text.strip().replace("```json", "").replace("```", "")
                    start_idx = raw_text.find('{')
                    end_idx = raw_text.rfind('}')
                    if start_idx != -1 and end_idx != -1:
                        raw_text = raw_text[start_idx:end_idx+1]
                        
                    data_json = json.loads(raw_text)
                    st.session_state.generated_form_data = data_json
                    st.success("✨ AI Berhasil Menghasilkan Data Bebas Anomali! Silakan periksa rinciannya di bawah.")
                except Exception as e:
                    st.error(f"Gagal generate data dari AI. Detail: {e}")
                    
    # --- DISPLAY & CONFIRM FORM ---
    if st.session_state.generated_form_data:
        fd = st.session_state.generated_form_data
        st.markdown("---")
        st.subheader("Langkah 2: Rincian Hasil Pengisian Otomatis AI (Dapat Diedit)")
        
        if "ai_explanation" in fd:
            st.info(f"💡 **Analisis Estimasi AI:** {fd['ai_explanation']}")
            
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            st.markdown("#### 🏠 Profil & Rumah Tangga")
            nama = st.text_input("Nama Kepala Keluarga", value=fd.get("nama", ""), key="g_nama")
            usaha = st.text_input("Pekerjaan / Jenis Usaha", value=fd.get("usaha", ""), key="g_usaha")
            
            # KBLI auto-suggest
            if usaha:
                kbli_suggestions = kbli_data.suggest_kbli(usaha)
                if kbli_suggestions:
                    kbli_options = [f"{r['kode']} - {r['deskripsi']}" for r in kbli_suggestions]
                    selected_kbli = st.selectbox(
                        "📋 Kode KBLI 2025 (Auto-Suggest)",
                        kbli_options,
                        key="g_kbli_select",
                        help="Kode KBLI otomatis disarankan berdasarkan jenis usaha. Pilih yang paling sesuai."
                    )
                    kbli_code = selected_kbli.split(" - ")[0] if selected_kbli else ""
                else:
                    kbli_code = st.text_input("Kode KBLI 2025 (Isi Manual)", value="", key="g_kbli_manual",
                        help="Masukkan kode KBLI 5 digit. Gunakan tab Pencarian KBLI untuk mencari.")
            else:
                kbli_code = ""

            listrik_sebulan = st.text_input("Daya & Token Listrik Bulanan (Daya / Biaya)", value=fd.get("listrik_sebulan", ""), key="g_listrik")
            id_listrik = st.text_input("ID Listrik", value=fd.get("id_listrik", ""), key="g_id_listrik")

            art = st.number_input("Jumlah Anggota Rumah Tangga (ART)", min_value=1, value=int(fd.get("art", 1)), key="g_art")
            
            st.markdown("#### 💸 Pengeluaran Rumah Tangga")
            pulsa_internet = st.number_input("Biaya Pulsa & Internet per Bulan (Rp)", min_value=0, value=int(fd.get("pulsa_internet", 0)), step=10000, key="g_pulsa")
            makan_seminggu = st.number_input("Biaya Makan Seminggu (Rp)", min_value=0, value=int(fd.get("makan_seminggu", 0)), step=10000, key="g_makan")
            non_makanan_sebulan = st.number_input("Pengeluaran Non-Makanan Sebulan (Rp)", min_value=0, value=int(fd.get("non_makanan_sebulan", 0)), step=10000, key="g_non_makan_bln")
            non_makanan_setahun = st.number_input("Pengeluaran Non-Makanan Setahun (Rp)", min_value=0, value=int(fd.get("non_makanan_setahun", 0)), step=10000, key="g_non_makan_thn")
            
        with col_f2:
            st.markdown("#### 💼 Pendapatan & Rincian Usaha")
            ud = fd.get("usaha_details", {})
            _TIPE_OPTIONS = ["Other", "Dagang", "Pertanian", "Brilink", "Pekerja Kasar", "PROFESIONAL"]
            _tipe_from_ai = ud.get("tipe", "Other")
            _tipe_idx = _TIPE_OPTIONS.index(_tipe_from_ai) if _tipe_from_ai in _TIPE_OPTIONS else 0
            tipe_usaha = st.selectbox(
                "Tipe Usaha", 
                _TIPE_OPTIONS,
                index=_tipe_idx,
                key="g_tipe_usaha",
                help="Kategori ini menentukan lembar/tabel perhitungan rumus mana yang digunakan di Sheet1 Excel BPS (Dagang, Tani, atau Brilink). Jika usaha ganda, pilih yang utama."
            )
            
            # Setup fields
            upah = 0
            b_produksi = 0
            kulakan = 0
            b_operasional = 0
            b_non_operasional = 0
            pendapatan_tahunan = 0
            total_pendapatan_bulanan = int(fd.get("total_pendapatan_bulanan", 0))
            
            if tipe_usaha == "Dagang":
                pendapatan_tahunan = st.number_input("Omzet Usaha Tahunan (Rp)", min_value=0, value=int(ud.get("pendapatan", 0)), step=1000000, key="g_omzet_dagang")
                kulakan = st.number_input("Biaya Kulakan Tahunan (Rp)", min_value=0, value=int(ud.get("kulakan", 0)), step=1000000, key="g_kulakan")
                b_operasional = st.number_input("Biaya Operasional Tahunan (Rp)", min_value=0, value=int(ud.get("b_operasional", 0)), step=500000, key="g_op_dagang")
                b_non_operasional = st.number_input("Biaya Non-Operasional Tahunan (Rp)", min_value=0, value=int(ud.get("b_non_operasional", 0)), step=100000, key="g_nonop_dagang")
                upah = st.number_input("Gaji Karyawan Tahunan (Rp)", min_value=0, value=int(ud.get("upah", 0)), step=500000, key="g_upah_dagang")
                b_produksi = st.number_input("Biaya Produksi Lain Tahunan (Rp)", min_value=0, value=int(ud.get("b_produksi", 0)), step=100000, key="g_prod_dagang")
                
                laba_bersih_tahunan = pendapatan_tahunan - (upah + b_produksi + kulakan + b_operasional + b_non_operasional)
                total_pendapatan_bulanan = int(laba_bersih_tahunan / 12) if laba_bersih_tahunan > 0 else 0
                
            elif tipe_usaha == "Pertanian":
                pendapatan_tahunan = st.number_input("Omzet Tahunan Pertanian (Rp)", min_value=0, value=int(ud.get("pendapatan", 0)), step=1000000, key="g_omzet_tani")
                b_produksi = st.number_input("Biaya Produksi Tani Tahunan (Rp)", min_value=0, value=int(ud.get("b_produksi", 0)), step=500000, key="g_prod_tani")
                b_operasional = st.number_input("Biaya Operasional Tani Tahunan (Rp)", min_value=0, value=int(ud.get("b_operasional", 0)), step=200000, key="g_op_tani")
                b_non_operasional = st.number_input("Biaya Non-Operasional Tani Tahunan (Rp)", min_value=0, value=int(ud.get("b_non_operasional", 0)), step=100000, key="g_nonop_tani")
                upah = st.number_input("Upah Pekerja Tani Tahunan (Rp)", min_value=0, value=int(ud.get("upah", 0)), step=200000, key="g_upah_tani")
                
                laba_tani_tahunan = pendapatan_tahunan - (upah + b_produksi + b_operasional + b_non_operasional)
                total_pendapatan_bulanan = int(laba_tani_tahunan / 12) if laba_tani_tahunan > 0 else 0
                
            elif tipe_usaha == "Brilink":
                pendapatan_tahunan = st.number_input("Omzet Brilink Tahunan (Rp)", min_value=0, value=int(ud.get("pendapatan", 0)), step=10000000, key="g_omzet_brilink")
                kulakan = st.number_input("Volume Transaksi / Biaya Transfer (Rp)", min_value=0, value=int(ud.get("kulakan", 0)), step=10000000, key="g_kulakan_brilink")
                b_operasional = st.number_input("Biaya Operasional Brilink (Rp)", min_value=0, value=int(ud.get("b_operasional", 0)), step=1000000, key="g_op_brilink")
                
                laba_brilink_tahunan = pendapatan_tahunan - (kulakan + b_operasional)
                total_pendapatan_bulanan = int(laba_brilink_tahunan / 12) if laba_brilink_tahunan > 0 else 0

            elif tipe_usaha == "Pekerja Kasar":
                st.caption("💡 Pekerja kasar/buruh: pendapatan berupa upah harian, mingguan, atau borongan. Tidak ada omzet usaha.")
                total_pendapatan_bulanan = st.number_input("Upah / Pendapatan Bulanan (Rp)", min_value=0, value=int(total_pendapatan_bulanan) or 2500000, step=100000, key="g_pendapatan_kasar")
                b_operasional = st.number_input("Biaya Transport / Alat Kerja Bulanan (Rp)", min_value=0, value=int(ud.get("b_operasional", 0)), step=50000, key="g_op_kasar",
                    help="Ongkos transport, sewa alat, atau biaya lain terkait pekerjaan.")

            elif tipe_usaha == "PROFESIONAL":
                st.caption("💡 Profesional/PNS/Guru/Tenaga Kesehatan: pendapatan berupa gaji tetap bulanan.")
                total_pendapatan_bulanan = st.number_input("Gaji / Pendapatan Tetap Bulanan (Rp)", min_value=0, value=int(total_pendapatan_bulanan) or 3500000, step=100000, key="g_pendapatan_prof")
                b_operasional = st.number_input("Potongan / Iuran Wajib Bulanan (Rp)", min_value=0, value=int(ud.get("b_operasional", 0)), step=50000, key="g_op_prof",
                    help="Potongan BPJS, iuran koperasi, dll.")

            else:
                total_pendapatan_bulanan = st.number_input("Pendapatan Bulanan Rumah Tangga (Rp)", min_value=0, value=int(total_pendapatan_bulanan), step=100000, key="g_pendapatan_bulanan")

            total_pendapatan_bulanan_final = st.number_input("Pendapatan Rumah Tangga untuk Sheet (Bulanan) (Rp)", min_value=0, value=int(total_pendapatan_bulanan), step=100000, key="g_pendapatan_bulanan_final")

        # --- REAL-TIME LINT/VALIDATOR BOX ---
        st.markdown("#### 🔍 Verifikator Aturan Sensus Ekonomi BPS")
        makan_per_kepala = makan_seminggu / art if art > 0 else 0
        
        # Makanan check
        if 70000 <= makan_per_kepala <= 140000:
            st.markdown(f'<div class="validation-box val-pass">✔️ **Makan Seminggu per Kepala:** Rp {makan_per_kepala:,.0f} (Wajar, sesuai target Rp 70k - Rp 140k)</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="validation-box val-warn">⚠️ **Makan Seminggu per Kepala:** Rp {makan_per_kepala:,.0f} (Di luar target Rp 70k - Rp 140k)</div>', unsafe_allow_html=True)
            
        # Non-makanan check
        if 500000 <= non_makanan_sebulan <= 1500000:
            st.markdown(f'<div class="validation-box val-pass">✔️ **Non-Makanan Bulanan:** Rp {non_makanan_sebulan:,.0f} (Wajar, sesuai target Rp 500rb - Rp 1.5jt)</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="validation-box val-warn">⚠️ **Non-Makanan Bulanan:** Rp {non_makanan_sebulan:,.0f} (Di luar target Rp 500rb - Rp 1.5jt)</div>', unsafe_allow_html=True)

        # Business Ratio checks
        if tipe_usaha == "Dagang" and pendapatan_tahunan > 0:
            pct_kulakan = (kulakan / pendapatan_tahunan) * 100
            pct_op = (b_operasional / pendapatan_tahunan) * 100
            pct_laba = (laba_bersih_tahunan / pendapatan_tahunan) * 100
            
            if 65 <= pct_kulakan <= 75:
                st.markdown(f'<div class="validation-box val-pass">✔️ **Rasio Kulakan:** {pct_kulakan:.1f}% (Sesuai standard 65% - 75%)</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="validation-box val-error">❌ **Rasio Kulakan:** {pct_kulakan:.1f}% (Standard wajar 65% - 75%)</div>', unsafe_allow_html=True)
                
            if 10 <= pct_op <= 25:
                st.markdown(f'<div class="validation-box val-pass">✔️ **Rasio Operasional:** {pct_op:.1f}% (Sesuai standard 10% - 25%)</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="validation-box val-error">❌ **Rasio Operasional:** {pct_op:.1f}% (Standard wajar 10% - 25%)</div>', unsafe_allow_html=True)
                
            if 10 <= pct_laba <= 40:
                st.markdown(f'<div class="validation-box val-pass">✔️ **Margin Laba Bersih:** {pct_laba:.1f}% (Sesuai standard 10% - 40%)</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="validation-box val-error">❌ **Margin Laba Bersih:** {pct_laba:.1f}% (Standard wajar 10% - 40%)</div>', unsafe_allow_html=True)

        # --- FASIH COPY-PASTE HELPER ---
        st.markdown("---")
        with st.expander("📋 **Asisten Salin Cepat ke Aplikasi FASIH BPS**", expanded=True):
            st.write("Klik ikon salin di sudut kanan setiap kotak di bawah untuk memindahkan data langsung ke FASIH:")
            
            c_s1, c_s2 = st.columns(2)
            with c_s1:
                st.markdown("**🏠 Data Domestik (Keluarga)**")
                
                cg1, cg2 = st.columns([1, 1.2])
                with cg1: st.write("Nama Kepala Keluarga")
                with cg2: st.code(nama, language="text")
                
                cg1, cg2 = st.columns([1, 1.2])
                with cg1: st.write("Jumlah ART")
                with cg2: st.code(str(int(art)), language="text")
                
                daya_listrik = listrik_sebulan.split('/')[0].strip() if '/' in listrik_sebulan else listrik_sebulan
                cg1, cg2 = st.columns([1, 1.2])
                with cg1: st.write("Daya Listrik (VA)")
                with cg2: st.code(daya_listrik, language="text")
                
                biaya_listrik = listrik_sebulan.split('/')[-1].replace(',', '').strip() if '/' in listrik_sebulan else "0"
                cg1, cg2 = st.columns([1, 1.2])
                with cg1: st.write("Biaya Listrik Bulanan")
                with cg2: st.code(biaya_listrik, language="text")
                
                cg1, cg2 = st.columns([1, 1.2])
                with cg1: st.write("Makan Seminggu")
                with cg2: st.code(str(int(makan_seminggu)), language="text")
                
                cg1, cg2 = st.columns([1, 1.2])
                with cg1: st.write("Non-Makanan Sebulan")
                with cg2: st.code(str(int(non_makanan_sebulan)), language="text")
                
                cg1, cg2 = st.columns([1, 1.2])
                with cg1: st.write("Non-Makanan Setahun")
                with cg2: st.code(str(int(non_makanan_setahun)), language="text")
                
                cg1, cg2 = st.columns([1, 1.2])
                with cg1: st.write("Pulsa & Internet")
                with cg2: st.code(str(int(pulsa_internet)), language="text")

            with c_s2:
                st.markdown("**💼 Data Usaha & Pekerjaan**")
                
                cg1, cg2 = st.columns([1, 1.2])
                with cg1: st.write("Lapangan Usaha")
                with cg2: st.code(usaha, language="text")
                
                cg1, cg2 = st.columns([1, 1.2])
                with cg1: st.write("Tipe Usaha")
                with cg2: st.code(tipe_usaha, language="text")
                
                # KBLI Code
                _kbli = locals().get('kbli_code', '')
                if _kbli:
                    kbli_detail = kbli_data.search_kbli(_kbli)
                    kbli_label = f"{_kbli} - {kbli_detail[0]['deskripsi']}" if kbli_detail else _kbli
                    cg1, cg2 = st.columns([1, 1.2])
                    with cg1: st.write("Kode KBLI 2025")
                    with cg2: st.code(_kbli, language="text")
                    st.caption(f"📌 {kbli_label}")
                

                
                if tipe_usaha in ["Dagang", "Pertanian", "Brilink"]:
                    cg1, cg2 = st.columns([1, 1.2])
                    with cg1: st.write("Omzet Usaha Tahunan")
                    with cg2: st.code(str(int(pendapatan_tahunan)), language="text")
                    
                    cg1, cg2 = st.columns([1, 1.2])
                    with cg1: st.write("Biaya Kulakan Tahunan")
                    with cg2: st.code(str(int(kulakan)), language="text")
                    
                    cg1, cg2 = st.columns([1, 1.2])
                    with cg1: st.write("Biaya Operasional Tahunan")
                    with cg2: st.code(str(int(b_operasional)), language="text")
                    
                    cg1, cg2 = st.columns([1, 1.2])
                    with cg1: st.write("Biaya Non-Operasional Tahunan")
                    with cg2: st.code(str(int(b_non_operasional)), language="text")
                    
                    cg1, cg2 = st.columns([1, 1.2])
                    with cg1: st.write("Upah Tenaga Kerja Tahunan")
                    with cg2: st.code(str(int(upah)), language="text")
                    
                    cg1, cg2 = st.columns([1, 1.2])
                    with cg1: st.write("Biaya Produksi Lain Tahunan")
                    with cg2: st.code(str(int(b_produksi)), language="text")
                else:
                    cg1, cg2 = st.columns([1, 1.2])
                    with cg1: st.write("Pendapatan Bulanan")
                    with cg2: st.code(str(int(total_pendapatan_bulanan_final)), language="text")

        # --- EXPORT ACTIONS ---
        st.markdown("#### 📤 Ekspor Hasil Sensus")
        payload = {
            "nama": nama,
            "usaha": usaha,
            "listrik_sebulan": listrik_sebulan,
            "id_listrik": id_listrik,
            "pulsa_internet": pulsa_internet,
            "makan_seminggu": makan_seminggu,
            "non_makanan_sebulan": non_makanan_sebulan,
            "non_makanan_setahun": non_makanan_setahun,
            "art": art,
            "total_pendapatan_bulanan": total_pendapatan_bulanan_final,
            "usaha_details": {
                "tipe": tipe_usaha,
                "upah": upah,
                "b_produksi": b_produksi,
                "kulakan": kulakan,
                "b_operasional": b_operasional,
                "b_non_operasional": b_non_operasional,
                "pendapatan": pendapatan_tahunan
            }
        }
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            # OPTION A: Export only this citizen in a fresh clean sheet
            if st.button("📄 Generate Excel Warga Ini Saja"):
                try:
                    file_path = excel_handler.generate_citizen_excel(payload)
                    st.success(f"File excel warga '{nama}' berhasil dibuat!")
                    with open(file_path, "rb") as f:
                        st.download_button(
                            label=f"📥 Unduh Excel {nama} (.xlsx)",
                            data=f,
                            file_name=f"hitung_se_2026_{nama.replace(' ', '_')}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )
                except Exception as ex:
                    st.error(f"Gagal mengekspor excel warga. Detail: {ex}")
                    
        with col_btn2:
            # OPTION B: Append to the master database containing all surveyed citizens
            if st.button("💾 Simpan ke Database Master"):
                try:
                    excel_handler.save_new_citizen(payload)
                    st.success(f"Keluarga '{nama}' berhasil disimpan ke Database Master!")
                    st.session_state.generated_form_data = None
                    st.rerun()
                except Exception as ex:
                    st.error(f"Gagal menyimpan ke Database Master. Detail: {ex}")

# --- TAB 2: DATABASE MASTER ---
with tab_master:
    st.subheader("Database Responden Sensus Ekonomi Pacul RT 01 (Master)")
    if not df_existing.empty:
        search_query = st.text_input("🔍 Cari Responden (Nama / Jenis Pekerjaan):", "")
        if search_query:
            df_filtered = df_existing[
                df_existing['Nama'].astype(str).str.contains(search_query, case=False) |
                df_existing['usaha'].astype(str).str.contains(search_query, case=False)
            ]
        else:
            df_filtered = df_existing
            
        st.dataframe(df_filtered, use_container_width=True)
    else:
        st.info("Belum ada data warga terdaftar.")

# --- TAB 3: GUIDELINES ---
# --- TAB 3: KBLI 2025 ---
with tab_kbli:
    st.subheader("🏭 Pencarian & Referensi KBLI 2025")
    st.caption("Klasifikasi Baku Lapangan Usaha Indonesia 2025 (Peraturan BPS No. 7 Tahun 2025). Cari berdasarkan nama usaha atau kode 5 digit.")

    col_kbli1, col_kbli2 = st.columns([2, 1])
    with col_kbli1:
        kbli_query = st.text_input("🔍 Cari KBLI (Nama Usaha atau Kode 5 Digit)", placeholder="Contoh: bakso, warung, padi, 56103, laundry...")
    with col_kbli2:
        kbli_max = st.number_input("Maks. Hasil", min_value=5, max_value=50, value=15)

    if kbli_query:
        results = kbli_data.search_kbli(kbli_query.strip(), max_results=int(kbli_max))
        if results:
            st.success(f"Ditemukan **{len(results)}** kode KBLI yang relevan:")
            kbli_rows = []
            for r in results:
                kbli_rows.append({
                    "Kode KBLI": r["kode"],
                    "Kategori": r["kategori"],
                    "Nama Kategori": r["nama_kategori"],
                    "Deskripsi Lapangan Usaha": r["deskripsi"],
                })
            st.dataframe(pd.DataFrame(kbli_rows), use_container_width=True)
        else:
            st.warning("Kode KBLI tidak ditemukan. Coba kata kunci lain atau masukkan kode 5 digit secara langsung.")
    else:
        # Show kategori summary
        st.markdown("### Daftar 22 Kategori KBLI 2025")
        kat_rows = [{"Kode": k, "Nama Kategori": v} for k, v in kbli_data.KATEGORI_KBLI.items()]
        st.dataframe(pd.DataFrame(kat_rows), use_container_width=True, hide_index=True)

        st.markdown("---")
        st.markdown("### Referensi Cepat Kode KBLI Umum Sensus Ekonomi")
        umum = [
            ("56103", "Warung Makan"), ("56107", "Pedagang Bakso"), ("47112", "Toko Kelontong / Warung Tradisional"),
            ("47111", "Minimarket / Supermarket"), ("01111", "Pertanian Padi"), ("01115", "Pertanian Kacang Hijau"),
            ("03211", "Budidaya Ikan Air Tawar"), ("64991", "Agen Brilink / Agen Perbankan"),
            ("96011", "Laundry / Binatu"), ("96021", "Pangkas Rambut"), ("95301", "Bengkel Sepeda Motor"),
            ("49313", "Ojek Online"), ("56191", "Jasa Katering"), ("10710", "Industri Roti dan Kue"),
            ("85412", "Bimbingan Belajar / Les Privat"), ("74200", "Fotografer"), ("95120", "Reparasi HP"),
        ]
        umum_df = pd.DataFrame(umum, columns=["Kode KBLI", "Deskripsi"])
        st.dataframe(umum_df, use_container_width=True, hide_index=True)

# --- TAB 4: GUIDELINES ---
with tab_guidelines:

    st.subheader("Aturan Batasan Logika Sensus Ekonomi BPS")
    
    col_g1, col_g2 = st.columns(2)
    with col_g1:
        st.markdown("""
        ### Aturan Pengeluaran Domestik (Rumah Tangga):
        1. **Makan Seminggu per Kepala (ART)**: Wajib berada di rentang **Rp 70.000 - Rp 140.000**.
           * *Rumus*: `makan_seminggu / art`
        2. **Non-Makanan Bulanan**: Wajib berada di rentang **Rp 500.000 - Rp 1.500.000**.
           * *Korelasi Listrik*: Rumah dengan listrik 450VA biasanya berkisar Rp 500rb - Rp 900rb, sedangkan 900VA berkisar Rp 800rb - Rp 1.5jt.
        """)
        
        st.markdown("""
        ### Aturan Usaha Dagang (Retail/Jasa):
        1. **Biaya Kulakan**: **65% - 75%** dari Omzet Usaha.
        2. **Biaya Operasional**: **10% - 25%** dari Omzet Usaha.
        3. **Laba Bersih Usaha**: **10% - 40%** dari Omzet Usaha.
        """)
        
    with col_g2:
        st.markdown("""
        ### Panduan Estimasi Hasil Pertanian Padi (Skala 1/4 Bahu = 1750 m²):
        *Dalam 3 Kali Siklus Panen Setahun pada Harga Standard Rp 6.500/kg*
        
        | Kualitas Panen | Berat Hasil Panen (per Panen) | Estimasi Omzet (per Panen) | Estimasi Omzet (1 Tahun / 3x) |
        | :--- | :--- | :--- | :--- |
        | **Bagus** | 1,138 kg - 1,400 kg | Rp 7.397.000 - Rp 9.100.000 | Rp 22.191.000 - Rp 27.300.000 |
        | **Sedang** | 875 kg - 1,050 kg | Rp 5.687.000 - Rp 6.825.000 | Rp 17.061.000 - Rp 20.475.000 |
        | **Jelek** | 525 kg - 700 kg | Rp 3.412.000 - Rp 4.550.000 | Rp 10.236.000 - Rp 13.650.000 |
        """)
        
        st.markdown("""
        ### Panduan Estimasi Pertanian Kacang Hijau (Skala 1/4 Bahu = 1750 m²):
        *Dalam 3 Kali Siklus Panen Setahun pada Harga Standard Rp 28.000/kg*
        
        | Kualitas Panen | Berat Hasil Panen (per Panen) | Estimasi Omzet (per Panen) | Estimasi Omzet (1 Tahun / 3x) |
        | :--- | :--- | :--- | :--- |
        | **Bagus** | 230 kg - 280 kg | Rp 6.440.000 - Rp 7.840.000 | Rp 19.320.000 - Rp 23.520.000 |
        | **Sedang** | 170 kg - 210 kg | Rp 4.760.000 - Rp 5.880.000 | Rp 14.280.000 - Rp 17.640.000 |
        | **Jelek** | 100 kg - 140 kg | Rp 2.800.000 - Rp 3.920.000 | Rp 8.400.000 - Rp 11.760.000 |
        """)