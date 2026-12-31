# MatchReel — Sistem Rekomendasi Film

Proyek akhir mata kuliah Aljabar Matriks, Program Studi Teknologi Informasi, Politeknik Caltex Riau. Dikerjakan secara individu menggunakan Python dan Streamlit dengan tema gelap bernuansa bioskop.

**Link aplikasi (Streamlit Community Cloud):** [isi URL setelah deployment]

**Link repository GitHub:** [isi URL repository]

## Deskripsi

MatchReel merekomendasikan tiga film yang belum dirating oleh pengguna terpilih. Sistem menggabungkan preferensi genre, prediksi rating tertimbang cosine similarity, dan popularitas dalam dataset. Bobot diperoleh melalui SPL yang diselesaikan dengan Gauss-Jordan manual; skor dihitung melalui transformasi linier `s = Fw` menggunakan perkalian matriks manual.

Dataset sintetis berisi 5 pengguna dan 8 film (24 rating terisi dan 16 belum terisi). Rating valid adalah bilangan bulat 1–5; `-1` menandai rating yang belum tersedia, bukan rating negatif. F01–F03 terisi lengkap untuk semua pengguna. Data rating bukan hasil survei pengguna nyata.

## Struktur folder

```text
rekomendasi-film/
├── .streamlit/
│   └── config.toml       # Tema gelap
├── data/
│   ├── films.csv         # ID, judul, genre
│   └── ratings.csv       # Matriks rating pengguna
├── app.py                # Antarmuka Streamlit
├── algoritma.py          # Fungsi matematika
├── requirements.txt      # Dependensi (sudah tersedia)
├── README.md             # Dokumentasi ini
└── dokumen-pengujian.pdf # Validasi dan kasus uji
```

Folder `.venv/` dibuat secara lokal dan tidak perlu diunggah ke GitHub. Jangan unggah `__pycache__/` atau informasi rahasia.

## Instalasi dan menjalankan di Windows

Prasyarat: Python 3.11 atau 3.12 (pilihan yang disarankan), VS Code, dan koneksi internet untuk instalasi dependensi. Unduh atau clone repository, lalu buka folder proyek melalui VS Code. Pada terminal PowerShell:

```powershell
cd D:\rekomendasi-film
```

Jika `.venv` belum tersedia, buat sekali menggunakan Python yang sudah terinstal:

```powershell
py -m venv .venv
```

Instal dependensi dari file yang sudah tersedia:

```powershell
.venv\Scripts\python -m pip install -r requirements.txt
```

Jalankan aplikasi:

```powershell
.venv\Scripts\python -m streamlit run app.py
```

Buka http://localhost:8501 pada browser (atau URL lokal yang tercetak di terminal). Hentikan server dengan `Ctrl+C`. Tidak perlu menjalankan `Activate.ps1` atau mengubah Execution Policy. Jika `.venv` dan dependensi sudah siap, langsung jalankan perintah Streamlit.

## Fitur utama (Core Engine)

| Menu | Fungsi |
|---|---|
| Dataset Film | Daftar film, matriks rating R (5 × 8), jumlah kandidat, dan submatriks F01–F03. |
| Ruang Vektor dan Similarity | Vektor rating, irisan film yang sama-sama dirating, dot product, norma, cosine similarity manual. |
| OBE dan SPL Bobot | Matriks augmented, pivot parsial, langkah OBE sampai RREF dan validasi bobot. Kasus uji alternatif di menu ini hanya eksplorasi. |
| Rekomendasi Film | Pemilihan pengguna, kartu Top 3 (judul, genre, skor), matriks fitur, dan expander langkah hitung setiap kandidat. |

### Alur perhitungan

1. Pilih pengguna target. Hitung cosine similarity dengan pengguna lain hanya pada film yang sama-sama dirating. Pasangan tanpa irisan atau norma nol tidak diberi pengaruh.
2. Bentuk fitur kandidat yang belum dirating: `g` = rata-rata rating genre / 5 (atau rata-rata profil / 5 jika genre belum dirating; profil kosong menggunakan 2,5); `r` = jumlah similarity × rating dibagi jumlah similarity, lalu dibagi 5; `p` = jumlah pengguna lain yang merating film dibagi jumlah pengguna lain. Kandidat tanpa dukungan similarity yang memadai dilewati.
3. Selesaikan SPL `A_b w = b` dengan Gauss-Jordan manual. Koefisien `[[1,1,0],[0,1,1],[1,0,1]]` dan target `[0.8,0.7,0.5]` adalah skenario hipotetis, bukan hasil pelatihan/survei. Bobot solusi adalah `[0.3,0.5,0.2]` (genre, rating similarity, popularitas).
4. Hitung `s = Fw` dengan tiga loop perkalian matriks. Urutkan skor sebelum pembulatan secara menurun; jika sama, ID film terkecil didahulukan. Tampilkan maksimal tiga kandidat teratas.

## Modul eksplorasi (tidak mengubah skor)

| Menu | Fungsi |
|---|---|
| Dasar dan Operasi Matriks | Akses elemen, transpose R/A, A+A, kA, AAᵀ, AᵀA. A adalah submatriks lengkap F01–F03 sehingga -1 tidak ikut operasi aritmetika. |
| Determinan | Rumus manual 2×2 dan ekspansi kofaktor 3×3, termasuk SPL bobot dan contoh singular. Determinan bukan skor rekomendasi. |
| Nilai Eigen dan Vektor Eigen | Kovarians sampel manual atau matriks kemiripan kecil, pencarian eigen dengan NumPy `eigh`, verifikasi manual Mv ≈ λv melalui norma residu. |
| Demo SPL Tiga Jenis Solusi | Solusi tunggal, tak hingga, dan tidak ada solusi; langkah OBE hingga RREF dan interpretasi. |

Algoritma perkalian matriks, cosine similarity, Gauss-Jordan, determinan, pembentukan kovarians, dan verifikasi eigen diimplementasikan sendiri. NumPy digunakan untuk pencarian pasangan eigen; Pandas untuk pembacaan dan penyajian data; Streamlit untuk antarmuka.

## Validasi

Lihat `dokumen-pengujian.pdf` untuk tiga kasus uji: rekomendasi normal, matriks singular, serta perbandingan perhitungan manual dengan keluaran fungsi program. Jalankan ulang di aplikasi dan simpan screenshot sebagai bukti pengujian lokal.

## Deployment Streamlit Community Cloud

1. Unggah file proyek, termasuk `.streamlit/config.toml`, `data/`, `requirements.txt`, `app.py` dan `algoritma.py`, ke repository GitHub. Jangan unggah `.venv`.
2. Buka https://share.streamlit.io/ dan masuk dengan akun yang sesuai.
3. Buat aplikasi dari repository, pilih branch yang memuat proyek dan tetapkan entry point `app.py` (sesuaikan path jika proyek berada dalam subfolder).
4. Deploy, lalu uji seluruh menu pada URL publik. Tempel URL tersebut pada bagian link aplikasi di atas.

Aplikasi menggunakan path dataset relatif terhadap file Python, tanpa API key atau database eksternal. Deployment belum diverifikasi dalam penyusunan dokumentasi ini.

## Keterbatasan

- Dataset kecil dan sintetis; hasil tidak membuktikan akurasi rekomendasi bagi pengguna nyata.
- Cosine similarity pada rating positif cenderung tinggi dan tidak mengoreksi bias skala rating antar pengguna.
- Bobot berasal dari asumsi skenario, bukan hasil optimasi; popularitas hanya proporsi pemberi rating, bukan popularitas film sesungguhnya.
- Genre tunggal per film dan fallback rata-rata profil menyederhanakan preferensi; sejumlah kandidat hanya didukung satu pemberi rating.
- Kandidat tanpa dukungan similarity dilewati sehingga pada dataset lain Top 3 belum tentu tersedia. Skor 0–1 merupakan indeks gabungan, bukan probabilitas atau rating aktual.
- Eigen dan determinan merupakan analisis tambahan; matriks kemiripan berdasarkan irisan berbeda tidak selalu positif semidefinit.
- CSS kustom dapat tampil sedikit berbeda antarversi Streamlit.

## Acuan

Modul Penugasan Proyek Pemrograman Penerapan Aljabar Matriks untuk Mahasiswa Teknologi Informasi, Politeknik Caltex Riau, Proyek 1 (hal. 3–4), aturan teknis (hal. 2), dan ketentuan pengujian (hal. 7–9).
