import streamlit as st
import pandas as pd
import numpy as np
from html import escape
from pathlib import Path
from algoritma import (
    ordo_matriks, akses_elemen, transpose_matriks,
    penjumlahan_matriks, perkalian_skalar, perkalian_matriks,
    cosine_similarity, gauss_jordan, fitur_kandidat,
    determinan, kovarians_sampel, verifikasi_eigen
)

st.set_page_config(page_title='MatchReel | Rekomendasi Film', page_icon='🎬', layout='wide')
# CSS hanya untuk tampilan; tidak memengaruhi algoritma.
st.markdown("""
<style>
.stApp {background: radial-gradient(ellipse at 90% 0%, #1A2740 0%, #0F131B 48%);}
[data-testid="stSidebar"] {background: #151B27; border-right: 1px solid #34445D;}
.block-container {max-width: 1320px; padding-top: 3.2rem;}
[data-testid="stSidebar"] h1 {color:#9DC3F5 !important;}
[data-testid="stSidebar"] label:has(input:checked) {background:#2D3D59; border-radius:9px; padding:7px 10px; border-left:3px solid #9DC3F5;}
[data-testid="stSidebar"] label:has(input:checked) p {color:#F3F5F9; font-weight:700;}
.stApp h2, .stApp h3 {color:#9DC3F5;}
.cinema-hero {position:relative; overflow:hidden; border:1px solid #3F5881; border-radius:24px; padding:42px 34px; background:radial-gradient(circle at 92% 20%,#3F5881 0%,transparent 42%),linear-gradient(120deg,#1A2740,#2D3D59 65%,#171C27); margin-bottom:22px; box-shadow:0 12px 32px #0004;}
.cinema-kicker {color:#9DC3F5; font-size:.78rem; font-weight:800; letter-spacing:.18em; text-transform:uppercase;}
.cinema-hero h1 {color:#F3F5F9; font-size:clamp(2.3rem,6vw,4rem); margin:8px 0; padding:0; line-height:1.12;}
.cinema-hero p {color:#F3F5F9; max-width:620px; margin:8px 0 0;}
.film-card {box-sizing:border-box; min-height:330px; padding:24px; border:1px solid var(--edge); border-radius:22px; background:linear-gradient(155deg,var(--tint),#171C27 84%),#171C27; margin-bottom:14px; box-shadow:0 10px 24px #0005;}
.film-rank {font-size:.8rem; letter-spacing:.12em; font-weight:800; color:var(--accent);}
.film-icon {font-size:2.8rem; margin:14px 0 4px; line-height:1.2;}
.film-card h3 {font-size:1.55rem; color:#F3F5F9; margin:12px 0 8px; padding:0; overflow-wrap:anywhere; min-height:3.6rem;}
.film-genre {color:#CFD9E8; font-size:.9rem;}
.genre-pill {display:inline-block; background:#ffffff18; border:1px solid #ffffff30; border-radius:20px; padding:4px 10px; color:#F3F5F9; font-size:.82rem;}
.film-score {font-size:2.1rem; font-weight:800; color:var(--accent); margin-top:14px; font-variant-numeric:tabular-nums;}
.film-track {height:10px; background:#ffffff22; border-radius:8px; overflow:hidden; margin-top:12px;}
.film-fill {height:100%; background:var(--accent); border-radius:8px;}
[data-testid="stMetric"] {background:#171C27; border:1px solid #34445D; border-radius:16px; padding:15px;}
[data-testid="stExpander"] {border-radius:12px;}
.matrix-scroll {overflow-x:auto; margin:8px 0; border:1px solid #34445D; border-radius:12px;}
.matrix-heat {border-collapse:separate; border-spacing:4px; width:100%; font-variant-numeric:tabular-nums; background:#151B27; padding:6px;}
.matrix-heat th {font-size:.82rem; color:#F3F5F9; text-align:center; padding:8px; white-space:nowrap;}
.matrix-heat td {text-align:center; padding:10px 12px; border-radius:5px; font-weight:650; white-space:nowrap;}
.matrix-legend {display:flex; flex-wrap:wrap; gap:7px; align-items:center; color:#CFD9E8; font-size:.78rem; margin:5px 0 8px;}
.matrix-chip {display:inline-block; padding:3px 8px; border-radius:5px; color:#F3F5F9;}
/* Warna status bawaan: tetap mempertahankan jenis dan pesan alert. */
[data-testid="stAlert"] [data-baseweb="notification"] {background-color:#222C3D !important; color:#F3F5F9 !important;}
[data-testid="stAlert"] [data-baseweb="notification"] p,
[data-testid="stAlert"] [data-baseweb="notification"] svg {color:#9DC3F5 !important;}
[data-testid="stAlert"] [data-baseweb="notification"] svg {fill:currentColor !important;}
[data-testid="stAlert"] [kind="positive"], [data-testid="stAlert"] [kind="info"] {background-color:#222C3D !important; color:#9DC3F5 !important;}
[data-testid="stAlert"] [kind="warning"] {background-color:#2D3D59 !important; color:#F6DFB3 !important;}
[data-testid="stAlert"] [kind="negative"], [data-testid="stAlert"] [kind="error"] {background-color:#222C3D !important; color:#F4ACA0 !important;}
</style>
""", unsafe_allow_html=True)


def kartu_film(rank, film_id, nama, genre, skor):
    # Escape data CSV agar tidak ditafsirkan sebagai HTML.
    palet = [('#9DC3F55C', '#9DC3F5', '#9DC3F5'),
             ('#F6DFB34D', '#F6DFB3', '#F6DFB3'),
             ('#F4ACA04D', '#F4ACA0', '#F4ACA0')]
    tint, accent, edge = palet[min(rank-1, 2)]
    ikon = {'action':'💥', 'sci-fi':'🚀', 'horror':'👻',
            'romance':'🎀', 'animation':'🎨', 'comedy':'😂',
            'drama':'🎭', 'thriller':'🕵️', 'adventure':'🧭'}
    emoji = ikon.get(str(genre).strip().lower(), '🎬')
    lebar = max(0.0, min(100.0, skor * 100))  # hanya lebar visual
    st.markdown(f"""
    <div class="film-card" style="--tint:{tint};--accent:{accent};--edge:{edge}">
      <div class="film-rank">#{rank:02d} &nbsp; / &nbsp; {escape(str(film_id))}</div>
      <div class="film-icon" aria-hidden="true">{emoji}</div>
      <h3>{escape(str(nama))}</h3>
      <div class="genre-pill">{escape(str(genre))}</div>
      <div class="film-score">{skor:.6f}</div>
      <div class="film-genre">Skor rekomendasi · 0–1</div>
      <div class="film-track" role="progressbar" aria-label="Skor rekomendasi" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{lebar:.3f}"><div class="film-fill" style="width:{lebar:.3f}%"></div></div>
    </div>
    """, unsafe_allow_html=True)


BASE_DIR = Path(__file__).resolve().parent
films = pd.read_csv(BASE_DIR / 'data' / 'films.csv')
ratings = pd.read_csv(BASE_DIR / 'data' / 'ratings.csv')
rating_matrix = ratings.set_index('user_id')
user_ids = rating_matrix.index.tolist()
film_ids = rating_matrix.columns.tolist()
selected_films = ['F01', 'F02', 'F03']
submatrix = rating_matrix[selected_films]
if not rating_matrix.isin([-1, 1, 2, 3, 4, 5]).all().all():
    st.error('Rating harus -1 atau bilangan bulat 1–5.')
    st.stop()
if (submatrix == -1).any().any():
    st.error('Submatriks tidak boleh mengandung rating -1.')
    st.stop()
R = rating_matrix.values.tolist()
A = submatrix.values.tolist()
master = films.set_index('film_id').loc[film_ids]
genres = master['genre'].tolist()
judul = master['judul'].tolist()
KRITERIA = ['Genre', 'Rating similarity', 'Popularitas']
A_b = [[1, 1, 0], [0, 1, 1], [1, 0, 1]]
b = [0.8, 0.7, 0.5]


def tampilkan_matriks(matriks, index, columns, rating=False):
    # Hanya format tampilan. Nilai asli matriks tidak dimodifikasi.
    angka = [float(x) for row in matriks for x in row
             if np.isfinite(float(x)) and not (rating and x == -1)]
    minimum, maksimum = (1, 5) if rating else (min(angka, default=0), max(angka, default=0))
    warna = ['#222C3D', '#2D3D59', '#3F5881', '#6386BC', '#9DC3F5']
    def sel(x):
        if rating and x == -1:
            return '<td style="background:#262A33;color:#AEB6C3" title="Belum dirating (-1)">–</td>'
        v = float(x)
        if not np.isfinite(v):
            return '<td style="background:#262A33">' + escape(str(x)) + '</td>'
        t = (v-minimum)/(maksimum-minimum) if maksimum != minimum else .5
        level = max(0, min(4, int(t*4 + .5)))
        teks = f'{v:.8g}'
        warna_teks = "#0F131B" if level >= 3 else "#F3F5F9"
        return f'<td style="background:{warna[level]};color:{warna_teks}" title="{escape(str(x), quote=True)}">{teks}</td>'
    kepala = '<tr><th scope="col"></th>' + ''.join(f'<th scope="col">{escape(str(c))}</th>' for c in columns) + '</tr>'
    isi = ''.join(f'<tr><th scope="row">{escape(str(nama))}</th>' + ''.join(sel(x) for x in row) + '</tr>' for nama, row in zip(index, matriks))
    st.markdown('<div class="matrix-scroll"><table class="matrix-heat"><thead>' + kepala + '</thead><tbody>' + isi + '</tbody></table></div>', unsafe_allow_html=True)
    warna_legenda = ['#F3F5F9'] * 3 + ['#0F131B'] * 2
    legenda = ''.join(f'<span class="matrix-chip" style="background:{c};color:{warna_legenda[i]}">{i+1 if rating else "&nbsp;"}</span>' for i,c in enumerate(warna))
    if rating:
        legenda += '<span class="matrix-chip" style="background:#262A33;color:#AEB6C3">–</span> Belum dirating (-1)'
        legenda = 'Rating: ' + legenda
    else:
        legenda = f'{minimum:.6g} &nbsp;' + legenda + f'&nbsp; {maksimum:.6g} (skala per matriks)'
    st.markdown('<div class="matrix-legend">' + legenda + '</div>', unsafe_allow_html=True)
    m, n = ordo_matriks(matriks)
    st.caption(f'Ordo matriks: {m} × {n}')


def tampilkan_obe(hasil, label, key):
    # Slider membaca snapshot OBE yang sudah dihasilkan algoritma lama.
    langkah = hasil['langkah']
    akhir = len(langkah) - 1
    if akhir > 0:
        no = st.slider('Pilih langkah OBE', 0, akhir, 0, key=key)
    else:
        no = 0
    teks, M = langkah[no]
    st.progress((no+1)/len(langkah))
    st.caption(f'Langkah {no} dari {akhir} · 0 = matriks awal')
    st.markdown(f'**{teks}**')
    tampilkan_matriks(M, list(range(1, len(M)+1)), label + ['b'])
    if no == akhir:
        st.success('Langkah terakhir — RREF.')
    else:
        st.caption('Geser ke langkah terakhir untuk melihat RREF.')


def detail_perkalian(kiri, kanan, hasil, i, j):
    suku = [rf'({kiri[i][k]:.6g} \times {kanan[k][j]:.6g})'
            for k in range(len(kiri[0]))]
    antara = [f'{kiri[i][k] * kanan[k][j]:.6g}' for k in range(len(kiri[0]))]
    st.latex(f'c_{{{i+1},{j+1}}} = ' + ' + '.join(suku))
    st.latex('= ' + ' + '.join(antara) + f' = {hasil[i][j]:.6g}')


st.sidebar.title('🎬 MatchReel')
st.sidebar.caption('Proyek Akhir Aljabar Matriks')
kategori = st.sidebar.radio('Kategori', ['Fitur Utama', 'Modul Eksplorasi'])
if kategori == 'Fitur Utama':
    pilihan_menu = ['Rekomendasi Film', 'Dataset Film',
                    'Ruang Vektor dan Similarity', 'OBE dan SPL Bobot']
else:
    pilihan_menu = ['Dasar dan Operasi Matriks', 'Determinan',
                    'Nilai Eigen dan Vektor Eigen', 'Demo SPL Tiga Jenis Solusi']
menu = st.sidebar.radio('Navigasi', pilihan_menu, key=f'menu_{kategori}')
st.sidebar.caption('Eksplorasi tidak mengubah skor rekomendasi.')
if menu == 'Rekomendasi Film':
    st.markdown("""
<div class="cinema-hero">
  <div class="cinema-kicker">MatchReel / Proyek Akhir Aljabar Matriks</div>
  <h1>MatchReel 🎬</h1>
  <p>Temukan film berikutnya melalui matriks rating, kemiripan pengguna, dan transformasi linier.</p>
</div>
""", unsafe_allow_html=True)
st.caption(kategori + ' | ' + menu)

if menu == 'Dataset Film':
    st.header('Informasi Dataset')
    c1, c2, c3 = st.columns(3)
    c1.metric('Jumlah Pengguna', len(R))
    c2.metric('Jumlah Film', len(film_ids))
    c3.metric('Rating Terisi', int((rating_matrix != -1).sum().sum()))
    st.subheader('Daftar Film')
    st.dataframe(films, hide_index=True)
    st.subheader('Matriks Rating Utama (R)')
    tampilkan_matriks(R, user_ids, film_ids, rating=True)
    st.info('Tanda – berarti belum diberi rating (nilai asli tetap -1).')
    st.subheader('Jumlah kandidat per pengguna')
    st.dataframe((rating_matrix == -1).sum(axis=1).rename('Kandidat'))
    st.subheader('Submatriks Rating (A)')
    tampilkan_matriks(A, user_ids, selected_films, rating=True)
    st.success('Submatriks F01–F03 tidak mengandung nilai -1.')

elif menu == 'Dasar dan Operasi Matriks':
    st.header('Dasar dan Operasi Matriks')
    tampilkan_matriks(A, user_ids, selected_films, rating=True)
    st.info('Operasi aritmetika memakai A agar -1 tidak ikut dihitung.')
    t1, t2, t3, t4, t5 = st.tabs([
        'Akses Elemen', 'Transpose', 'Penjumlahan', 'Perkalian Skalar', 'Perkalian Matriks'])
    with t1:
        sumber = st.selectbox('Pilih matriks', ['R', 'A'])
        M, label = (R, film_ids) if sumber == 'R' else (A, selected_films)
        m, n = ordo_matriks(M)
        c1, c2 = st.columns(2)
        i = c1.number_input('Nomor baris (i)', 1, m, 1, key=f'akses_i_{sumber}')
        j = c2.number_input('Nomor kolom (j)', 1, n, 1, key=f'akses_j_{sumber}')
        nilai = akses_elemen(M, i-1, j-1)
        st.write(f'Pengguna: {user_ids[i-1]} | Film: {label[j-1]}')
        st.latex(f'{sumber}_{{{i},{j}}}={nilai}')
        st.code(f'{sumber}[{i-1}][{j-1}] = {nilai}', language='python')
        if nilai == -1:
            st.warning('Film belum diberi rating.')
        else:
            st.success(f'Nilai rating: {nilai}')
    with t2:
        sumber = st.selectbox('Matriks untuk transpose', ['A', 'R'])
        M, label = (R, film_ids) if sumber == 'R' else (A, selected_films)
        st.latex(r'(A^T)_{ij}=A_{ji}')
        c1, c2 = st.columns(2)
        with c1:
            st.write(f'Matriks {sumber}')
            tampilkan_matriks(M, user_ids, label, rating=True)
        with c2:
            st.write(f'Transpose {sumber}')
            tampilkan_matriks(transpose_matriks(M), label, user_ids, rating=True)
    with t3:
        st.latex('C=A+A')
        hasil = penjumlahan_matriks(A, A)
        c1, c2, c3 = st.columns(3)
        for col, nama, M in [(c1, 'A', A), (c2, 'A', A), (c3, 'A + A', hasil)]:
            with col:
                st.write(nama)
                tampilkan_matriks(M, user_ids, selected_films, rating=nama == "A")
        st.latex(f'c_{{11}}={A[0][0]}+{A[0][0]}={hasil[0][0]}')
    with t4:
        st.latex('C=kA')
        k = st.number_input('Nilai skalar', value=2.0, step=0.5)
        hasil = perkalian_skalar(A, k)
        c1, c2 = st.columns(2)
        with c1:
            tampilkan_matriks(A, user_ids, selected_films, rating=True)
        with c2:
            tampilkan_matriks(hasil, user_ids, selected_films)
        st.latex(rf'c_{{11}}={k:g}\times {A[0][0]}={hasil[0][0]:g}')
        st.caption('Hasil operasi bukan rating baru.')
    with t5:
        st.latex(r'c_{ij}=\sum_{k=1}^{n}a_{ik}b_{kj}')
        AT = transpose_matriks(A)
        pilihan = st.radio('Operasi', ['A × Aᵀ', 'Aᵀ × A'], horizontal=True)
        if pilihan == 'A × Aᵀ':
            kiri, kanan = A, AT
            label, tengah = user_ids, selected_films
            st.write('Dot product antar pengguna pada F01–F03.')
        else:
            kiri, kanan = AT, A
            label, tengah = selected_films, user_ids
            st.write('Dot product antar film F01–F03.')
        c1, c2 = st.columns(2)
        with c1:
            tampilkan_matriks(kiri, label, tengah, rating=True)
        with c2:
            tampilkan_matriks(kanan, tengah, label, rating=True)
        hasil = perkalian_matriks(kiri, kanan)
        tampilkan_matriks(hasil, label, label)
        m, n = ordo_matriks(hasil)
        i = st.number_input('Baris hasil', 1, m, 1, key=f'kali_i_{pilihan}')
        j = st.number_input('Kolom hasil', 1, n, 1, key=f'kali_j_{pilihan}')
        st.subheader('Langkah perhitungan manual')
        detail_perkalian(kiri, kanan, hasil, i-1, j-1)
        with st.expander('Lihat algoritma perkalian'):
            st.code('''for i in range(m):
    baris_baru = []
    for j in range(p):
        total = 0
        for k in range(n):
            total += A[i][k] * B[k][j]
        baris_baru.append(total)
    hasil.append(baris_baru)''', language='python')

elif menu == 'Ruang Vektor dan Similarity':
    st.header('Ruang Vektor dan Cosine Similarity')
    u = st.selectbox('Pengguna pertama', user_ids)
    v = st.selectbox('Pengguna pembanding', [x for x in user_ids if x != u])
    i, j = user_ids.index(u), user_ids.index(v)
    d = cosine_similarity(R[i], R[j])
    st.latex(r'\cos\theta=\frac{u\cdot v}{\|u\|\|v\|}')
    tampilkan_matriks([[R[i][k], R[j][k]] for k in range(len(film_ids))], film_ids, [u, v], rating=True)
    st.dataframe(pd.DataFrame({'Film': film_ids, 'Dipakai': [k in d['irisan'] for k in range(len(film_ids))]}), hide_index=True)
    x = [R[i][k] for k in d['irisan']]
    y = [R[j][k] for k in d['irisan']]
    st.write(f'Vektor pada irisan: {x} dan {y}')
    if d['terdefinisi']:
        suku = ' + '.join(rf'({a}\times {b})' for a, b in zip(x, y))
        st.latex(r'u\cdot v=' + suku + f"={d['dot']}")
        st.latex(r'\|u\|=\sqrt{' + ' + '.join(f'{a}^2' for a in x) + '}')
        st.latex(r'\|v\|=\sqrt{' + ' + '.join(f'{a}^2' for a in y) + '}')
        st.latex(rf"\frac{{{d['dot']}}}{{{d['norm_u']:.6f}\times {d['norm_v']:.6f}}}\approx {d['similarity']:.6f}")
    else:
        st.warning('Cosine tidak terdefinisi; kontribusi ditetapkan nol.')
    st.metric('Cosine similarity', f"{d['similarity']:.6f}")
    st.subheader('Matriks similarity antar pengguna')
    S = [[cosine_similarity(a, b)['similarity'] for b in R] for a in R]
    tampilkan_matriks(S, user_ids, user_ids)

elif menu == 'OBE dan SPL Bobot':
    st.header('OBE dan SPL Pembobotan')
    st.caption('Perhitungan bobot adalah Core Engine; kasus uji alternatif adalah eksplorasi.')
    st.write('A_b dan b berasal dari skenario kalibrasi hipotetis, bukan pelatihan atau survei.')
    st.latex(r'A_b w=b')
    tampilkan_matriks([row + [b[i]] for i, row in enumerate(A_b)], list(range(1, len(A_b)+1)), KRITERIA + ['Target b'])
    mode = st.radio('Kasus SPL', ['Bobot rekomendasi', 'Tak hingga solusi (uji)', 'Tidak ada solusi (uji)'])
    if mode == 'Bobot rekomendasi':
        koef, target_b = A_b, b
    else:
        koef = [[1, 1], [2, 2]]
        target_b = [1, 2] if mode.startswith('Tak') else [1, 3]
        st.caption('Kasus uji terpisah; tidak mengubah bobot mesin rekomendasi.')
    hasil = gauss_jordan(koef, target_b)
    label = KRITERIA if mode == 'Bobot rekomendasi' else ['x1', 'x2']
    with st.expander('Langkah OBE hingga RREF', expanded=True):
        tampilkan_obe(hasil, label, key=f'obe_bobot_{mode}')
    st.write('Jenis solusi:', hasil['jenis'])
    if hasil['solusi'] is not None:
        w = hasil['solusi']
        st.dataframe(pd.DataFrame({'Variabel': label, 'Solusi': w}), hide_index=True)
        cek = perkalian_matriks(koef, [[x] for x in w])
        st.write('Validasi A_b w:', [round(row[0], 8) for row in cek], 'Target:', target_b)
        st.write(f'Jumlah bobot: {sum(w):.6f} | Nonnegatif: {all(x >= -1e-10 for x in w)}')

elif menu == 'Rekomendasi Film':
    st.header('Rekomendasi Film')
    user = st.selectbox('Pilih pengguna', user_ids)
    target = user_ids.index(user)
    sims = {i: cosine_similarity(R[target], R[i]) for i in range(len(R)) if i != target}
    solusi = gauss_jordan(A_b, b)
    w = solusi['solusi']
    if w is None or any(x < -1e-10 for x in w) or abs(sum(w)-1) > 1e-9:
        st.error('Bobot SPL tidak valid.')
        st.stop()
    F, kandidat = fitur_kandidat(R, genres, target, sims)
    if not F:
        st.warning('Tidak ada kandidat dengan dukungan rating tetangga.')
        st.stop()
    if len(F) < 3:
        st.warning('Kandidat dengan dukungan rating kurang dari tiga; skor tidak direkayasa.')
    ids = [film_ids[d['kolom']] for d in kandidat]
    skor = perkalian_matriks(F, [[x] for x in w])
    urutan = sorted(range(len(kandidat)), key=lambda i: (-skor[i][0], ids[i]))
    st.subheader('Top 3 rekomendasi')
    st.caption(f'Pilihan untuk {user} · {len(kandidat)} kandidat dengan dukungan rating')
    kolom_kartu = st.columns(min(3, len(urutan)))
    for rank, i in enumerate(urutan[:3], 1):
        with kolom_kartu[rank-1]:
            kartu_film(rank, ids[i], judul[kandidat[i]['kolom']],
                       genres[kandidat[i]['kolom']], skor[i][0])
    with st.expander('Lihat tabel peringkat Top 3'):
        st.dataframe(pd.DataFrame([
            {'Peringkat': rank, 'ID': ids[i], 'Judul': judul[kandidat[i]['kolom']],
             'Genre': genres[kandidat[i]['kolom']], 'Skor (0–1)': round(skor[i][0], 6)}
            for rank, i in enumerate(urutan[:3], 1)]), hide_index=True)
        st.caption('Pengurutan memakai skor sebelum pembulatan; jika sama, ID film terkecil lebih dahulu.')
    with st.expander('Langkah hitung 1–5: profil, similarity, bobot, matriks F dan skor'):
        st.subheader('1. Profil pengguna')
        tampilkan_matriks([R[target]], [user], film_ids, rating=True)
        st.subheader('2. Kemiripan pengguna')
        st.dataframe(pd.DataFrame([
            {'Pengguna': user_ids[i], 'Film bersama': ', '.join(film_ids[k] for k in d['irisan']),
             'Dot product': d['dot'], 'Norm target': d['norm_u'], 'Norm pembanding': d['norm_v'],
             'Similarity': d['similarity']} for i, d in sims.items()]), hide_index=True)
        st.subheader('3. Bobot hasil SPL')
        st.dataframe(pd.DataFrame({'Kriteria': KRITERIA, 'Bobot': w}), hide_index=True)
        st.caption('Bobot dihitung dari skenario hipotetis. Lihat menu OBE dan SPL Bobot untuk langkah RREF.')
        st.subheader('4. Matriks fitur F')
        tampilkan_matriks(F, ids, KRITERIA)
        st.caption('Genre: rata-rata genre/5 atau rata-rata profil/5; rating: prediksi tertimbang/5; popularitas: jumlah perating lain/jumlah pengguna lain.')
        st.subheader('5. Transformasi linier dan skor')
        st.latex(r's=Fw')
        st.write(f'F: {len(F)} × 3 | w: 3 × 1 | s: {len(F)} × 1')
        tampilkan_matriks(skor, ids, ['Skor'])
    st.subheader('Detail hitung setiap kandidat')
    for i in urutan:
        d = kandidat[i]
        j = d['kolom']
        g, r, p = F[i]
        with st.expander(f'{ids[i]} — {judul[j]} | Skor {skor[i][0]:.6f}'):
            if d['fallback_genre']:
                st.write('Genre belum dirating; memakai rata-rata profil:', d['rata_user'])
            else:
                st.write('Rating genre yang sama:', d['rating_genre'])
            st.latex(rf'g={g*5:.6f}/5\approx {g:.6f}')
            st.dataframe(pd.DataFrame([
                {'Pengguna': user_ids[v], 'Rating': nilai, 'Similarity': sim, 'Similarity × rating': prod}
                for v, nilai, sim, prod in d['kontribusi']]), hide_index=True)
            st.latex(rf'\hat r=\frac{{{d["pembilang"]:.6f}}}{{{d["penyebut"]:.6f}}}\approx {d["prediksi_rating"]:.6f}')
            st.latex(rf'r={d["prediksi_rating"]:.6f}/5\approx {r:.6f}')
            st.latex(rf'p=\frac{{{len(d["kontribusi"])}}}{{{len(R)-1}}}={p:.6f}')
            st.latex(rf's=({g:.6f}\times {w[0]:.6f})+({r:.6f}\times {w[1]:.6f})+({p:.6f}\times {w[2]:.6f})\approx {skor[i][0]:.6f}')
    st.info('Skor gabungan adalah indeks rekomendasi 0–1, bukan probabilitas atau rating aktual.')

elif menu == 'Determinan':
    st.header('Eksplorasi Determinan Manual')
    st.info('Determinan digunakan untuk analisis matriks persegi, bukan skor atau kualitas rekomendasi.')
    kasus = st.selectbox('Pilih matriks', [
        'SPL bobot (3×3)', 'Submatriks rating U01–U03, F01–F03 (3×3)',
        'Submatriks rating U01–U02, F01–F02 (2×2)',
        'Contoh singular (2×2)', 'Contoh singular (3×3)'])
    if kasus == 'SPL bobot (3×3)':
        M = A_b
        st.write('Koefisien skenario hipotetis pembobotan; kolom b tidak termasuk determinan.')
    elif kasus.startswith('Submatriks rating U01–U03'):
        M = [row[:3] for row in A[:3]]
    elif kasus.startswith('Submatriks rating U01–U02'):
        M = [row[:2] for row in A[:2]]
    elif kasus == 'Contoh singular (2×2)':
        M = [[1, 2], [2, 4]]
    else:
        M = [[1, 2, 3], [2, 4, 6], [0, 1, 1]]
    n = len(M)
    tampilkan_matriks(M, list(range(1, n+1)), list(range(1, n+1)), rating=kasus.startswith("Submatriks rating"))
    if n == 2:
        a, bb = M[0]
        c, d = M[1]
        st.latex(r'\det(M)=ad-bc')
        st.latex(rf'=({a}\times {d})-({bb}\times {c})={determinan(M):g}')
    else:
        st.latex(r'\det(M)=\sum_{j=1}^{3}(-1)^{1+j}m_{1j}\det(M_{1j})')
        terms = []
        for j in range(3):
            minor = [[M[i][k] for k in range(3) if k != j] for i in range(1, 3)]
            nilai_minor = determinan(minor)
            tanda = (-1)**j
            terms.append(tanda * M[0][j] * nilai_minor)
            st.write(f'Kofaktor kolom {j+1} (minor setelah menghapus baris pertama dan kolom {j+1})')
            tampilkan_matriks(minor, [1, 2], [1, 2])
            st.latex(rf'(-1)^{{1+{j+1}}}\cdot {M[0][j]}\cdot ({minor[0][0]}\times {minor[1][1]}-{minor[0][1]}\times {minor[1][0]})={terms[-1]:g}')
        st.latex(r'\det(M)=' + '+'.join(f'({t:g})' for t in terms) + f'={determinan(M):g}')
    det = determinan(M)
    st.metric('Determinan', f'{det:g}')
    if det == 0:
        st.warning('Singular: matriks tidak memiliki invers; kolom/baris bergantung linier. SPL persegi dengan koefisien ini bisa tak hingga solusi atau tidak ada solusi, bergantung pada b.')
    else:
        st.success('Non-singular: matriks memiliki invers; SPL persegi memiliki solusi tunggal untuk setiap b.')
    if kasus == 'SPL bobot (3×3)':
        st.write('Det ≠ 0 memastikan bobot unik. Tidak memastikan bobot nonnegatif, jumlahnya satu, atau rekomendasi akurat.')

elif menu == 'Nilai Eigen dan Vektor Eigen':
    st.header('Eksplorasi Nilai Eigen dan Vektor Eigen')
    st.info('Analisis spektral ini tidak digunakan untuk menghitung skor rekomendasi.')
    mode = st.radio('Matriks eksplorasi', ['Kovarians film F01–F03 (3×3)', 'Kemiripan U01–U03 (3×3)'])
    if mode.startswith('Kovarians'):
        rata, Xc, M = kovarians_sampel(A)
        labels = selected_films
        st.write('Lima pengguna sebagai observasi, tiga film dengan rating lengkap sebagai fitur.')
        st.latex(r'S=\frac{X_c^T X_c}{n-1}')
        st.write('Rata-rata setiap film:', rata)
        st.write('Data terpusat Xc (rating dikurangi rata-rata kolom):')
        tampilkan_matriks(Xc, user_ids, labels)
        st.caption('Eigenvalue kovarians menyatakan varians pada arah eigenvector; bukan skor film.')
    else:
        labels = user_ids[:3]
        M = [[cosine_similarity(x, y)['similarity'] for y in R[:3]] for x in R[:3]]
        st.write('Kemiripan dihitung pada irisan rating masing-masing pasangan, memakai fungsi manual sebelumnya.')
        st.caption('Matriks similarity ini simetris, tetapi irisan yang berbeda antar pasangan tidak menjamin positive semidefinite. Eigenvalue negatif dimungkinkan; bukan varians atau skor rekomendasi.')
    st.subheader('Matriks yang dianalisis (M)')
    tampilkan_matriks(M, labels, labels)
    st.latex(r'Mv=\lambda v')
    st.write('NumPy eigh digunakan karena M simetris real. Setiap kolom eigenvector berpasangan dengan satu eigenvalue.')
    nilai, vektor = np.linalg.eigh(np.array(M, dtype=float))
    urutan = np.argsort(nilai)[::-1]
    nilai, vektor = nilai[urutan], vektor[:, urutan]
    st.dataframe(pd.DataFrame({'Pasangan': list(range(1, len(nilai)+1)), 'Eigenvalue': nilai}), hide_index=True)
    tampilkan_matriks(vektor.tolist(), labels, [f'v{i+1}' for i in range(len(nilai))])
    hasil_cek = []
    for i, lam in enumerate(nilai):
        v = vektor[:, i].tolist()
        cek = verifikasi_eigen(M, float(lam), v)
        hasil_cek.append(cek)
        with st.expander(f'Verifikasi pasangan {i+1} | λ = {lam:.8g}', expanded=i == 0):
            st.dataframe(pd.DataFrame({'Komponen': labels, 'v': v, 'Mv (manual)': cek['Mv'],
                                       'λv (manual)': cek['lv'], 'Selisih': cek['residu']}), hide_index=True)
            st.write(f"Norma residu = {cek['norma']:.3e}; batas toleransi = {cek['batas']:.3e}")
            if cek['valid']:
                st.success('Lolos: Mv ≈ λv.')
            else:
                st.error('Verifikasi tidak lolos.')
    st.write(f"Pasangan lolos: {sum(c['valid'] for c in hasil_cek)}/{len(hasil_cek)}")
    st.caption('Perhitungan memakai presisi penuh; pembulatan tampilan saja. Tanda eigenvector boleh terbalik tanpa mengubah persamaan eigen.')

elif menu == 'Demo SPL Tiga Jenis Solusi':
    st.header('Eksplorasi SPL: Tiga Jenis Solusi')
    st.info('Kasus ini independen dari pembobotan rekomendasi dan tidak mengubah w.')
    kasus = st.radio('Pilih jenis kasus', ['Solusi tunggal', 'Tak hingga banyak solusi', 'Tidak ada solusi'])
    if kasus == 'Solusi tunggal':
        M, rhs = [[1, 1], [1, -1]], [3, 1]
        st.latex(r'x+y=3,\quad x-y=1')
    else:
        M = [[1, 1], [2, 2]]
        rhs = [1, 2] if kasus == 'Tak hingga banyak solusi' else [1, 3]
        st.latex(r'x+y=1,\quad 2x+2y=' + str(rhs[1]))
    st.write('Determinan koefisien:', determinan(M))
    hasil = gauss_jordan(M, rhs)
    with st.expander('Langkah OBE hingga RREF', expanded=True):
        tampilkan_obe(hasil, ['x', 'y'], key=f'obe_demo_{kasus}')
    st.subheader('Kesimpulan: ' + hasil['jenis'])
    if hasil['solusi'] is not None:
        x, y = hasil['solusi']
        st.latex(rf'x={x:g},\quad y={y:g}')
        cek = perkalian_matriks(M, [[x], [y]])
        st.write('Validasi Mx:', [row[0] for row in cek], 'Target:', rhs)
    elif hasil['jenis'] == 'Tak hingga banyak solusi':
        st.latex(r'y=t,\quad x=1-t,\quad t\in\mathbb{R}')
        t = st.number_input('Pilih nilai parameter bebas t', value=0.0, step=0.5)
        st.write('Contoh solusi:', [1-t, t])
        cek = perkalian_matriks(M, [[1-t], [t]])
        st.write('Validasi Mx:', [row[0] for row in cek], 'Target:', rhs)
    else:
        st.latex(r'0x+0y=1\implies 0=1')
        st.error('Kontradiksi pada RREF: tidak ada pasangan x dan y yang memenuhi kedua persamaan.')
