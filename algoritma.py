from math import sqrt

EPS = 1e-10


def ordo_matriks(A):
    return len(A), len(A[0])


def akses_elemen(A, i, j):
    return A[i][j]


def transpose_matriks(A):
    baris, kolom = ordo_matriks(A)
    hasil = []
    for j in range(kolom):
        baris_baru = []
        for i in range(baris):
            baris_baru.append(A[i][j])
        hasil.append(baris_baru)
    return hasil


def penjumlahan_matriks(A, B):
    if ordo_matriks(A) != ordo_matriks(B):
        raise ValueError('Ordo kedua matriks harus sama.')
    baris, kolom = ordo_matriks(A)
    hasil = []
    for i in range(baris):
        baris_baru = []
        for j in range(kolom):
            baris_baru.append(A[i][j] + B[i][j])
        hasil.append(baris_baru)
    return hasil


def perkalian_skalar(A, k):
    hasil = []
    for baris in A:
        baris_baru = []
        for nilai in baris:
            baris_baru.append(k * nilai)
        hasil.append(baris_baru)
    return hasil


def perkalian_matriks(A, B):
    m, n = ordo_matriks(A)
    q, p = ordo_matriks(B)
    if n != q:
        raise ValueError('Jumlah kolom A harus sama dengan jumlah baris B.')
    hasil = []
    for i in range(m):
        baris_baru = []
        for j in range(p):
            total = 0
            for k in range(n):
                total += A[i][k] * B[k][j]
            baris_baru.append(total)
        hasil.append(baris_baru)
    return hasil


def cosine_similarity(u, v):
    """Hitung hanya pada indeks yang sama-sama dirating; kembalikan detail."""
    if len(u) != len(v):
        raise ValueError('Dimensi vektor harus sama.')
    irisan = []
    dot = kuadrat_u = kuadrat_v = 0
    for i in range(len(u)):
        if u[i] == -1 or v[i] == -1:
            continue
        irisan.append(i)
        dot += u[i] * v[i]
        kuadrat_u += u[i] ** 2
        kuadrat_v += v[i] ** 2
    norm_u = sqrt(kuadrat_u)
    norm_v = sqrt(kuadrat_v)
    # Nol adalah konvensi: pasangan tanpa informasi tidak diberi pengaruh.
    terdefinisi = bool(irisan) and norm_u > 0 and norm_v > 0
    sim = dot / (norm_u * norm_v) if terdefinisi else 0.0
    return {'irisan': irisan, 'dot': dot, 'norm_u': norm_u,
            'norm_v': norm_v, 'similarity': sim, 'terdefinisi': terdefinisi}


def gauss_jordan(A, b):
    """RREF augmented [A|b], dengan pivot parsial dan riwayat OBE."""
    m, n = ordo_matriks(A)
    if len(b) != m:
        raise ValueError('Panjang b harus sama dengan jumlah baris A.')
    M = [[float(x) for x in A[i]] + [float(b[i])] for i in range(m)]
    langkah = []

    def catat(teks):
        # Salin setiap baris agar riwayat tidak berubah oleh OBE berikutnya.
        langkah.append((teks, [row[:] for row in M]))

    catat('Matriks augmented awal')
    r = 0
    pivot_koef = []
    # Termasuk kolom augmented agar sistem inkonsisten juga mencapai RREF.
    for c in range(n + 1):
        if r == m:
            break
        p = max(range(r, m), key=lambda i: abs(M[i][c]))
        if abs(M[p][c]) < EPS:
            continue
        if p != r:
            M[r], M[p] = M[p], M[r]
            catat(f'R{r+1} <-> R{p+1}')
        pivot = M[r][c]
        if abs(pivot - 1) > EPS:
            M[r] = [x / pivot for x in M[r]]
            catat(f'R{r+1} <- R{r+1} / ({pivot:.8g})')
        for i in range(m):
            if i == r:
                continue
            faktor = M[i][c]
            if abs(faktor) < EPS:
                continue
            for j in range(n + 1):
                M[i][j] -= faktor * M[r][j]
            catat(f'R{i+1} <- R{i+1} - ({faktor:.8g}) R{r+1}')
        if c < n:
            pivot_koef.append(c)
        r += 1
    M = [[0.0 if abs(x) < EPS else x for x in row] for row in M]
    catat('RREF akhir (residu numerik kecil dibulatkan ke nol)')
    inkonsisten = any(all(abs(x) < EPS for x in row[:n])
                      and abs(row[n]) >= EPS for row in M)
    if inkonsisten:
        jenis, solusi = 'Tidak ada solusi', None
    elif len(pivot_koef) < n:
        jenis, solusi = 'Tak hingga banyak solusi', None
    else:
        jenis = 'Solusi tunggal'
        solusi = [0.0] * n
        for i, c in enumerate(pivot_koef):
            solusi[c] = M[i][n]
    return {'rref': M, 'langkah': langkah, 'jenis': jenis, 'solusi': solusi}


def fitur_kandidat(R, genres, target, similarities):
    """Bentuk F dan detail perhitungan untuk semua film belum dirating."""
    kandidat = []
    F = []
    profil = R[target]
    rating_valid = [x for x in profil if x != -1]
    rata_user = sum(rating_valid) / len(rating_valid) if rating_valid else 2.5
    for j, nilai in enumerate(profil):
        if nilai != -1:
            continue
        rating_genre = [profil[k] for k in range(len(profil))
                        if genres[k] == genres[j] and profil[k] != -1]
        fallback_genre = not rating_genre
        g = (sum(rating_genre) / len(rating_genre) if rating_genre else rata_user) / 5
        pembilang = penyebut = 0.0
        kontribusi = []
        for i, row in enumerate(R):
            if i == target or row[j] == -1:
                continue
            sim = similarities[i]['similarity']
            produk = sim * row[j]
            pembilang += produk
            penyebut += sim
            kontribusi.append((i, row[j], sim, produk))
        # Jangan mengarang skor berbasis tetangga jika tidak ada dukungan.
        if penyebut <= EPS:
            continue
        r = pembilang / penyebut / 5
        p = len(kontribusi) / (len(R) - 1)
        F.append([g, r, p])
        kandidat.append({'kolom': j, 'rating_genre': rating_genre,
                         'fallback_genre': fallback_genre, 'rata_user': rata_user,
                         'kontribusi': kontribusi, 'pembilang': pembilang,
                         'penyebut': penyebut, 'prediksi_rating': pembilang / penyebut})
    return F, kandidat


def determinan(M):
    """Determinan manual dengan ekspansi kofaktor baris pertama."""
    n = len(M)
    if n not in (2, 3) or any(len(row) != n for row in M):
        raise ValueError('Matriks harus persegi 2×2 atau 3×3.')
    if n == 2:
        return M[0][0] * M[1][1] - M[0][1] * M[1][0]
    total = 0
    for j in range(3):
        minor = [[M[i][k] for k in range(3) if k != j]
                 for i in range(1, 3)]
        total += (-1) ** j * M[0][j] * determinan(minor)
    return total


def kovarians_sampel(X):
    """Baris = observasi, kolom = fitur; S = Xc^T Xc / (n-1)."""
    n, p = ordo_matriks(X)
    if n < 2 or any(len(row) != p for row in X):
        raise ValueError('Perlu minimal dua observasi dan matriks persegi panjang.')
    rata = [sum(row[j] for row in X) / n for j in range(p)]
    Xc = [[row[j] - rata[j] for j in range(p)] for row in X]
    S = perkalian_skalar(perkalian_matriks(transpose_matriks(Xc), Xc), 1 / (n-1))
    return rata, Xc, S


def verifikasi_eigen(M, nilai, v, atol=1e-8, rtol=1e-8):
    """Verifikasi manual Mv dan lambda*v dengan norma residu Euclidean."""
    m, n = ordo_matriks(M)
    if m != n or len(v) != n:
        raise ValueError('Dimensi matriks dan vektor tidak sesuai.')
    mv = [row[0] for row in perkalian_matriks(M, [[x] for x in v])]
    lv = [nilai * x for x in v]
    residu = [a - b for a, b in zip(mv, lv)]
    norma = sqrt(sum(x*x for x in residu))
    batas = atol + rtol * max(sqrt(sum(x*x for x in mv)), sqrt(sum(x*x for x in lv)))
    return {'Mv': mv, 'lv': lv, 'residu': residu, 'norma': norma,
            'batas': batas, 'valid': norma <= batas and any(x != 0 for x in v)}
