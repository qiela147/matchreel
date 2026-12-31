# MatchReel — Sistem Rekomendasi Film

**Nama:** Aqila Rafifa

**Kelas:** 2TIB

**NIM:** 2555301024

Proyek akhir mata kuliah Aljabar Matriks, Program Studi Teknologi Informasi, Politeknik Caltex Riau. Dikerjakan secara individu menggunakan Python dan Streamlit.

**Link aplikasi:** https://matchreel-aqila.streamlit.app/

**Link repository:** https://github.com/qiela147/matchreel

## Deskripsi

MatchReel merekomendasikan tiga film yang belum dirating oleh pengguna terpilih, berdasarkan preferensi genre, cosine similarity antar pengguna, dan popularitas. Bobot diperoleh dari SPL yang diselesaikan dengan Gauss-Jordan, lalu skor dihitung dengan transformasi linier `s = Fw`.

Dataset sintetis berisi 5 pengguna dan 8 film (24 rating terisi, 16 belum). Rating bernilai 1–5, sedangkan `-1` berarti belum dirating.

## Struktur folder

```text
matchreel/
├── .streamlit/
│   └── config.toml
├── data/
│   ├── films.csv
│   └── ratings.csv
├── algoritma.py
├── app.py
├── requirements.txt
└── README.md
```

## Cara menjalankan (Windows)

Prasyarat: Python 3.13 dan koneksi internet untuk instalasi. Buka terminal di folder proyek, lalu jalankan:

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py
```

Aplikasi terbuka di http://localhost:8501.

## Fitur utama

- **Dataset Film:** daftar film dan matriks rating.
- **Ruang Vektor dan Similarity:** vektor rating dan cosine similarity.
- **OBE dan SPL Bobot:** langkah Gauss-Jordan hingga RREF.
- **Rekomendasi Film:** Top 3 film beserta skor dan langkah hitung.

## Modul eksplorasi

- **Dasar dan Operasi Matriks:** akses elemen, transpose, penjumlahan, perkalian skalar, dan perkalian matriks.
- **Determinan:** matriks 2×2 dan 3×3, termasuk contoh singular.
- **Nilai dan Vektor Eigen:** verifikasi Av ≈ λv.
- **Demo SPL:** solusi tunggal, tak hingga, dan tidak ada solusi.

Cosine similarity, perkalian matriks, Gauss-Jordan, dan determinan ditulis manual. NumPy dipakai untuk mencari eigen.

## Keterbatasan

- Dataset kecil dan sintetis, sehingga akurasinya belum teruji pada pengguna nyata.
- Bobot kriteria berasal dari skenario asumsi, bukan hasil pelatihan atau survei.
- Skor 0–1 adalah indeks gabungan, bukan probabilitas.
