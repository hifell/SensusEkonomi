# KBLI 2025 - Klasifikasi Baku Lapangan Usaha Indonesia
# Peraturan BPS Nomor 7 Tahun 2025

KBLI_DATA = {
    # === A: PERTANIAN, KEHUTANAN, DAN PERIKANAN ===
    "01111": ("A", "Pertanian Padi"),
    "01112": ("A", "Pertanian Jagung"),
    "01113": ("A", "Pertanian Kedelai"),
    "01114": ("A", "Pertanian Kacang Tanah"),
    "01115": ("A", "Pertanian Kacang Hijau"),
    "01116": ("A", "Pertanian Ubi Kayu"),
    "01117": ("A", "Pertanian Ubi Jalar"),
    "01119": ("A", "Pertanian Tanaman Pangan Lainnya"),
    "01121": ("A", "Pertanian Sayuran Buah"),
    "01122": ("A", "Pertanian Sayuran Daun"),
    "01123": ("A", "Pertanian Jamur"),
    "01131": ("A", "Pertanian Jeruk"),
    "01132": ("A", "Pertanian Pisang"),
    "01133": ("A", "Pertanian Mangga"),
    "01139": ("A", "Pertanian Buah-buahan Lainnya"),
    "01150": ("A", "Pertanian Tanaman Tembakau"),
    "01270": ("A", "Pertanian Tanaman Rempah-rempah"),
    "01280": ("A", "Pertanian Tanaman Obat"),
    "01411": ("A", "Pembibitan dan Budidaya Sapi Potong"),
    "01421": ("A", "Pembibitan dan Budidaya Kambing"),
    "01493": ("A", "Pembibitan dan Budidaya Ayam Kampung"),
    "01494": ("A", "Pembibitan dan Budidaya Ayam Ras Pedaging"),
    "01495": ("A", "Pembibitan dan Budidaya Ayam Ras Petelur"),
    "03211": ("A", "Budidaya Ikan Air Tawar"),
    "03221": ("A", "Budidaya Udang"),

    # === B: PERTAMBANGAN DAN PENGGALIAN ===
    "08101": ("B", "Penggalian Batu Gunung"),
    "08102": ("B", "Penggalian Batu Kali"),
    "08103": ("B", "Penggalian Batu Kapur"),
    "08104": ("B", "Penggalian Pasir"),

    # === C: INDUSTRI PENGOLAHAN ===
    "10110": ("C", "Industri Pengolahan dan Pengawetan Daging"),
    "10120": ("C", "Industri Pengolahan dan Pengawetan Daging Unggas"),
    "10211": ("C", "Industri Penggaraman/Pengeringan Ikan"),
    "10310": ("C", "Industri Pengolahan dan Pengawetan Buah-buahan"),
    "10410": ("C", "Industri Minyak Mentah Kelapa Sawit"),
    "10510": ("C", "Industri Pengolahan Susu Segar dan Krim"),
    "10611": ("C", "Industri Penggilingan Padi"),
    "10612": ("C", "Industri Penggilingan Jagung"),
    "10613": ("C", "Industri Tepung Terigu"),
    "10614": ("C", "Industri Pati Ubi Kayu"),
    "10710": ("C", "Industri Produk Roti dan Kue"),
    "10720": ("C", "Industri Gula Pasir"),
    "10730": ("C", "Industri Kembang Gula"),
    "10740": ("C", "Industri Makaroni, Mie, dan Produk Sejenisnya"),
    "10750": ("C", "Industri Makanan dari Kedele dan Kacang-kacangan Lainnya"),
    "10790": ("C", "Industri Produk Makanan Lainnya"),
    "10810": ("C", "Industri Kopi"),
    "10820": ("C", "Industri Teh"),
    "10911": ("C", "Industri Pakan Ternak Ruminansia"),
    "11010": ("C", "Industri Minuman Keras"),
    "11031": ("C", "Industri Air Mineral Alami"),
    "11032": ("C", "Industri Air Minum Dalam Kemasan"),
    "13111": ("C", "Industri Pemintalan Benang"),
    "14110": ("C", "Industri Pakaian Jadi dari Tekstil"),
    "16211": ("C", "Industri Barang Bangunan dari Kayu"),
    "20111": ("C", "Industri Kimia Dasar"),
    "23910": ("C", "Industri Produk Abrasif"),
    "25110": ("C", "Industri Barang Logam Siap Pasang"),
    "31001": ("C", "Industri Furnitur dari Kayu"),
    "31002": ("C", "Industri Furnitur dari Rotan"),

    # === F: KONSTRUKSI ===
    "41011": ("F", "Konstruksi Gedung Hunian"),
    "41012": ("F", "Konstruksi Gedung Komersial"),
    "42101": ("F", "Konstruksi Jalan Raya"),
    "43211": ("F", "Instalasi Listrik"),
    "43221": ("F", "Instalasi Pipa Air"),
    "43291": ("F", "Pekerjaan Pengecatan"),
    "43292": ("F", "Pekerjaan Plumbing"),
    "43300": ("F", "Penyelesaian Konstruksi Gedung"),
    "43901": ("F", "Konstruksi Khusus Lainnya"),

    # === G: PERDAGANGAN BESAR DAN ECERAN ===
    "46311": ("G", "Perdagangan Besar Beras"),
    "46312": ("G", "Perdagangan Besar Buah-buahan"),
    "46313": ("G", "Perdagangan Besar Sayuran"),
    "46319": ("G", "Perdagangan Besar Bahan Makanan Hasil Pertanian Lainnya"),
    "46321": ("G", "Perdagangan Besar Daging Sapi dan Daging Sapi Olahan"),
    "46322": ("G", "Perdagangan Besar Daging Ayam dan Daging Ayam Olahan"),
    "46331": ("G", "Perdagangan Besar Gula, Coklat, dan Kembang Gula"),
    "46332": ("G", "Perdagangan Besar Minyak dan Lemak Nabati"),
    "46339": ("G", "Perdagangan Besar Makanan dan Minuman Lainnya"),
    "47111": ("G", "Perdagangan Eceran Berbagai Macam Barang - Minimarket/Supermarket"),
    "47112": ("G", "Perdagangan Eceran Berbagai Macam Barang - Warung/Toko Tradisional"),
    "47211": ("G", "Perdagangan Eceran Padi dan Palawija"),
    "47212": ("G", "Perdagangan Eceran Buah-buahan"),
    "47213": ("G", "Perdagangan Eceran Sayuran"),
    "47214": ("G", "Perdagangan Eceran Hasil Peternakan"),
    "47215": ("G", "Perdagangan Eceran Hasil Perikanan"),
    "47219": ("G", "Perdagangan Eceran Hasil Pertanian Lainnya"),
    "47220": ("G", "Perdagangan Eceran Minuman"),
    "47231": ("G", "Perdagangan Eceran Rokok dan Tembakau"),
    "47240": ("G", "Perdagangan Eceran Makanan Hasil Industri Pengolahan"),
    "47251": ("G", "Perdagangan Eceran Gas LPG"),
    "47252": ("G", "Perdagangan Eceran Bahan Bakar Minyak"),
    "47311": ("G", "Perdagangan Eceran Peralatan Komputer"),
    "47411": ("G", "Perdagangan Eceran Alat Telekomunikasi"),
    "47521": ("G", "Perdagangan Eceran Bahan Bangunan"),
    "47591": ("G", "Perdagangan Eceran Perabotan Rumah Tangga"),
    "47711": ("G", "Perdagangan Eceran Pakaian"),
    "47721": ("G", "Perdagangan Eceran Alas Kaki"),
    "47731": ("G", "Perdagangan Eceran Obat-obatan"),
    "47741": ("G", "Perdagangan Eceran Peralatan Medis"),
    "47751": ("G", "Perdagangan Eceran Kosmetik dan Alat Kecantikan"),
    "47811": ("G", "Perdagangan Eceran Berbagai Makanan - Kaki Lima/Pasar"),
    "47812": ("G", "Perdagangan Eceran Berbagai Minuman - Kaki Lima/Pasar"),
    "47819": ("G", "Perdagangan Eceran Lainnya - Kaki Lima/Pasar"),
    "47911": ("G", "Perdagangan Eceran Melalui Internet"),
    "47912": ("G", "Perdagangan Eceran Melalui Media Sosial"),

    # === H: TRANSPORTASI DAN PERGUDANGAN ===
    "49211": ("H", "Angkutan Bus Umum Antar Kota"),
    "49311": ("H", "Angkutan Taksi"),
    "49312": ("H", "Angkutan Ojek"),
    "49313": ("H", "Angkutan Ojek Online"),
    "49410": ("H", "Angkutan Barang Umum"),
    "53100": ("H", "Pos"),
    "53200": ("H", "Kurir"),

    # === I: PENYEDIAAN AKOMODASI DAN MAKAN MINUM ===
    "55101": ("I", "Hotel Bintang"),
    "55102": ("I", "Hotel Melati / Penginapan"),
    "55103": ("I", "Homestay / Guest House"),
    "55900": ("I", "Penyediaan Akomodasi Lainnya"),
    "56101": ("I", "Restoran"),
    "56102": ("I", "Rumah Makan"),
    "56103": ("I", "Warung Makan"),
    "56104": ("I", "Kafetaria"),
    "56105": ("I", "Warung Kopi / Kedai Kopi"),
    "56106": ("I", "Pujasera / Food Court"),
    "56107": ("I", "Pedagang Bakso"),
    "56108": ("I", "Pedagang Mie Ayam"),
    "56109": ("I", "Pedagang Makanan Lainnya (Soto, Nasi Uduk, dll)"),
    "56191": ("I", "Jasa Katering"),
    "56192": ("I", "Industri Jasa Makanan dan Minuman Lainnya"),
    "56210": ("I", "Jasa Katering untuk Suatu Event"),
    "56301": ("I", "Bar"),
    "56302": ("I", "Kedai Minuman"),

    # === J: INFORMASI DAN KOMUNIKASI ===
    "60100": ("J", "Penyiaran Radio"),
    "60200": ("J", "Penyiaran Televisi"),
    "61100": ("J", "Aktivitas Telekomunikasi dengan Kabel"),
    "61200": ("J", "Aktivitas Telekomunikasi Tanpa Kabel"),
    "62010": ("J", "Aktivitas Pemrograman Komputer"),
    "62020": ("J", "Aktivitas Konsultasi Komputer"),
    "63120": ("J", "Aktivitas Portal Web dan/atau Platform Digital"),

    # === K: AKTIVITAS KEUANGAN DAN ASURANSI ===
    "64110": ("K", "Bank Sentral"),
    "64120": ("K", "Bank Umum"),
    "64141": ("K", "Koperasi Simpan Pinjam"),
    "64142": ("K", "Koperasi Unit Desa (KUD)"),
    "64191": ("K", "BPR / Bank Perkreditan Rakyat"),
    "64921": ("K", "Pegadaian"),
    "64922": ("K", "Lembaga Keuangan Mikro"),
    "64991": ("K", "Agen Brilink / Agen Perbankan"),
    "64992": ("K", "Agen PPOB / Payment Point Online Bank"),
    "65111": ("K", "Asuransi Jiwa"),
    "65121": ("K", "Asuransi Umum"),

    # === L: REAL ESTAT ===
    "68110": ("L", "Real Estat yang Dimiliki Sendiri atau Disewa"),
    "68120": ("L", "Real Estat atas Dasar Balas Jasa / Kontrak"),
    "68200": ("L", "Kawasan Industri dan Pergudangan"),

    # === M: AKTIVITAS PROFESIONAL, ILMIAH, DAN TEKNIS ===
    "69101": ("M", "Aktivitas Hukum"),
    "69102": ("M", "Aktivitas Kenotariatan"),
    "70101": ("M", "Aktivitas Konsultasi Manajemen"),
    "71101": ("M", "Aktivitas Arsitektur"),
    "72101": ("M", "Penelitian dan Pengembangan Ilmu Pengetahuan Alam"),
    "74100": ("M", "Aktivitas Desain Khusus"),
    "74200": ("M", "Aktivitas Fotografi"),
    "74901": ("M", "Aktivitas Konsultasi Pertanian"),

    # === N: AKTIVITAS PENYEWAAN DAN SEWA GUNA USAHA ===
    "77110": ("N", "Sewa Guna Usaha Kendaraan Bermotor Roda Empat"),
    "77210": ("N", "Sewa Guna Usaha Peralatan Rekreasi dan Olahraga"),
    "77310": ("N", "Sewa Guna Usaha Mesin Pertanian"),
    "77390": ("N", "Sewa Guna Usaha Mesin dan Peralatan Lainnya"),
    "78101": ("N", "Aktivitas Jasa Tenaga Kerja"),

    # === P: PENDIDIKAN ===
    "85101": ("P", "Pendidikan Dasar - SD"),
    "85102": ("P", "Pendidikan Dasar - SMP"),
    "85201": ("P", "Pendidikan Menengah - SMA/SMK"),
    "85300": ("P", "Pendidikan Tinggi"),
    "85411": ("P", "Pendidikan Keterampilan / Kursus"),
    "85412": ("P", "Bimbingan Belajar / Les Privat"),
    "85420": ("P", "Pendidikan Keagamaan"),

    # === Q: AKTIVITAS KESEHATAN DAN SOSIAL ===
    "86101": ("Q", "Rumah Sakit Umum"),
    "86102": ("Q", "Rumah Sakit Khusus"),
    "86201": ("Q", "Aktivitas Dokter Umum"),
    "86202": ("Q", "Aktivitas Dokter Spesialis"),
    "86301": ("Q", "Aktivitas Dokter Gigi"),
    "86401": ("Q", "Aktivitas Paramedis / Bidan"),
    "86501": ("Q", "Aktivitas Puskesmas"),
    "86909": ("Q", "Aktivitas Kesehatan Manusia Lainnya"),
    "87101": ("Q", "Aktivitas Panti Jompo"),
    "88901": ("Q", "Aktivitas Organisasi Sosial Kemasyarakatan"),

    # === R: KESENIAN, HIBURAN, DAN REKREASI ===
    "90001": ("R", "Seni Pertunjukan"),
    "90002": ("R", "Aktivitas Pemusik / Seniman"),
    "93111": ("R", "Fasilitas Olahraga"),
    "93121": ("R", "Klub Olahraga"),
    "93191": ("R", "Aktivitas Olahraga Lainnya"),
    "93211": ("R", "Taman Hiburan"),

    # === S: AKTIVITAS JASA LAINNYA ===
    "95110": ("S", "Reparasi Komputer dan Peralatan Komputer"),
    "95120": ("S", "Reparasi Peralatan Komunikasi / HP"),
    "95210": ("S", "Reparasi Peralatan Elektronik Rumah Tangga"),
    "95220": ("S", "Reparasi Peralatan Rumah Tangga"),
    "95291": ("S", "Reparasi Sepatu / Jasa Sol Sepatu"),
    "95292": ("S", "Reparasi Jam dan Perhiasan"),
    "95301": ("S", "Reparasi Sepeda Motor"),
    "95302": ("S", "Reparasi Mobil"),
    "96011": ("S", "Jasa Binatu / Laundry"),
    "96012": ("S", "Jasa Penatu / Dry Cleaning"),
    "96021": ("S", "Jasa Potong Rambut / Pangkas Rambut"),
    "96022": ("S", "Salon Kecantikan"),
    "96023": ("S", "Spa"),
    "96030": ("S", "Jasa Pemakaman"),
    "96091": ("S", "Jasa Pijat / Refleksi"),
    "96099": ("S", "Aktivitas Jasa Perseorangan Lainnya"),

    # === T: AKTIVITAS RUMAH TANGGA ===
    "97000": ("T", "Aktivitas Rumah Tangga Sebagai Pemberi Kerja"),
    "98100": ("T", "Aktivitas Rumah Tangga Penghasil Barang"),
    "98200": ("T", "Aktivitas Rumah Tangga Penghasil Jasa"),
}

# Mapping kategori ke nama lengkap
KATEGORI_KBLI = {
    "A": "Pertanian, Kehutanan, dan Perikanan",
    "B": "Pertambangan dan Penggalian",
    "C": "Industri Pengolahan",
    "D": "Pengadaan Listrik, Gas, Uap/Air Panas dan Udara Dingin",
    "E": "Pengelolaan Air, Pengelolaan Air Limbah, Pengelolaan dan Daur Ulang Sampah",
    "F": "Konstruksi",
    "G": "Perdagangan Besar dan Eceran; Reparasi Mobil dan Sepeda Motor",
    "H": "Transportasi dan Pergudangan",
    "I": "Penyediaan Akomodasi dan Makan Minum",
    "J": "Informasi dan Komunikasi",
    "K": "Aktivitas Keuangan dan Asuransi",
    "L": "Real Estat",
    "M": "Aktivitas Profesional, Ilmiah, dan Teknis",
    "N": "Aktivitas Penyewaan dan Sewa Guna Usaha Tanpa Hak Opsi",
    "O": "Administrasi Pemerintahan, Pertahanan dan Jaminan Sosial Wajib",
    "P": "Pendidikan",
    "Q": "Aktivitas Kesehatan Manusia dan Aktivitas Sosial",
    "R": "Kesenian, Hiburan, dan Rekreasi",
    "S": "Aktivitas Jasa Lainnya",
    "T": "Aktivitas Rumah Tangga sebagai Pemberi Kerja",
    "U": "Aktivitas Badan Internasional dan Badan Ekstra Internasional Lainnya",
}

# Kata kunci cepat untuk auto-suggest
KEYWORD_MAP = {
    "bakso": ["56107", "56103"],
    "mie ayam": ["56108", "56103"],
    "warung makan": ["56103", "47112"],
    "warung": ["47112", "56103"],
    "kelontong": ["47112", "47111"],
    "toko": ["47112"],
    "serabi": ["56109", "47812"],
    "soto": ["56109"],
    "nasi uduk": ["56109"],
    "laundry": ["96011"],
    "cuci baju": ["96011"],
    "pangkas rambut": ["96021"],
    "barber": ["96021"],
    "salon": ["96022"],
    "potong rambut": ["96021"],
    "padi": ["01111"],
    "sawah": ["01111"],
    "jagung": ["01112"],
    "kedelai": ["01113"],
    "kacang hijau": ["01115"],
    "ubi": ["01116"],
    "sayuran": ["01122"],
    "buah": ["01133"],
    "ternak": ["01411"],
    "sapi": ["01411"],
    "kambing": ["01421"],
    "ayam": ["01494"],
    "ikan": ["03211"],
    "lele": ["03211"],
    "ojek": ["49312"],
    "gojek": ["49313"],
    "grab": ["49313"],
    "ojek online": ["49313"],
    "angkutan": ["49410"],
    "pickup": ["49410"],
    "brilink": ["64991"],
    "agen bank": ["64991"],
    "ppob": ["64992"],
    "transfer uang": ["64991"],
    "reparasi hp": ["95120"],
    "service hp": ["95120"],
    "bengkel motor": ["95301"],
    "bengkel": ["95302"],
    "les privat": ["85412"],
    "bimbel": ["85412"],
    "guru les": ["85412"],
    "jahit": ["14110"],
    "konveksi": ["14110"],
    "menjahit": ["14110"],
    "foto": ["74200"],
    "fotografer": ["74200"],
    "jual sembako": ["47112"],
    "sembako": ["47112"],
    "kios": ["47112"],
    "tukang bangunan": ["43300"],
    "bangunan": ["41011"],
    "cor": ["43300"],
    "cat": ["43291"],
    "katering": ["56191"],
    "catering": ["56191"],
    "roti": ["10710"],
    "kue": ["10710"],
    "tempe": ["10750"],
    "tahu": ["10750"],
    "kerupuk": ["10790"],
}


def search_kbli(query: str, max_results: int = 10):
    """Cari KBLI berdasarkan kata kunci atau kode."""
    query = query.strip().lower()
    results = []

    # Cek kalau input adalah kode KBLI (5 digit angka)
    if query.isdigit() and len(query) == 5:
        if query in KBLI_DATA:
            kat, desc = KBLI_DATA[query]
            return [{"kode": query, "kategori": kat, "nama_kategori": KATEGORI_KBLI.get(kat, ""), "deskripsi": desc}]
        return []

    # Cek keyword map dulu
    matched_codes = set()
    for kw, codes in KEYWORD_MAP.items():
        if kw in query:
            for c in codes:
                matched_codes.add(c)

    for code in matched_codes:
        if code in KBLI_DATA:
            kat, desc = KBLI_DATA[code]
            results.append({"kode": code, "kategori": kat, "nama_kategori": KATEGORI_KBLI.get(kat, ""), "deskripsi": desc})

    # Fallback: cari di deskripsi
    if len(results) < max_results:
        for kode, (kat, desc) in KBLI_DATA.items():
            if query in desc.lower() and kode not in matched_codes:
                results.append({"kode": kode, "kategori": kat, "nama_kategori": KATEGORI_KBLI.get(kat, ""), "deskripsi": desc})
                if len(results) >= max_results:
                    break

    return results[:max_results]


def suggest_kbli(usaha: str):
    """Auto-suggest KBLI terbaik berdasarkan deskripsi usaha."""
    return search_kbli(usaha, max_results=5)
