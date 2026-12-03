import os
import cv2
import numpy as np
import matplotlib.pyplot as plt

class SimpulHuffman:
    def __init__(self, nilai_keabuan, frekuensi, kiri=None, kanan=None):
        self.nilai_keabuan = nilai_keabuan
        self.frekuensi = frekuensi
        self.kiri = kiri
        self.kanan = kanan

def urutkan_simpul_menaik(daftar_simpul):
    n = len(daftar_simpul)
    for i in range(n - 1):
        indeks_min = i
        for j in range(i + 1, n):
            if daftar_simpul[j].frekuensi < daftar_simpul[indeks_min].frekuensi:
                indeks_min = j
        if indeks_min != i:
            daftar_simpul[i], daftar_simpul[indeks_min] = (
                daftar_simpul[indeks_min],
                daftar_simpul[i],
            )

def bangun_pohon_huffman(tabel_frekuensi):
    daftar_pohon = []

    for nilai, frek in tabel_frekuensi.items():
        if frek > 0:
            daftar_pohon.append(SimpulHuffman(nilai, frek))

    while len(daftar_pohon) > 1:
        urutkan_simpul_menaik(daftar_pohon)

        # Frekuensi paling kecil diletakkan di sisi kiri (sesuai buku)
        simpul_kiri = daftar_pohon[0]
        simpul_kanan = daftar_pohon[1]

        frek_gabungan = simpul_kiri.frekuensi + simpul_kanan.frekuensi
        akar_baru = SimpulHuffman(
            nilai_keabuan=None,
            frekuensi=frek_gabungan,
            kiri=simpul_kiri,
            kanan=simpul_kanan,
        )

        daftar_pohon = [akar_baru] + daftar_pohon[2:]

    return daftar_pohon[0]

def telusuri_kode_huffman(simpul, kode_sekarang="", tabel_kode=None):
    if tabel_kode is None:
        tabel_kode = {}

    if simpul is None:
        return tabel_kode

    if simpul.kiri is None and simpul.kanan is None:
        tabel_kode[simpul.nilai_keabuan] = kode_sekarang if kode_sekarang != "" else "0"
        return tabel_kode

    telusuri_kode_huffman(simpul.kiri, kode_sekarang + "0", tabel_kode)
    telusuri_kode_huffman(simpul.kanan, kode_sekarang + "1", tabel_kode)

    return tabel_kode

def encode_citra(img, tabel_kode):
    tinggi, lebar = img.shape
    bitstream = []
    for y in range(tinggi):
        for x in range(lebar):
            bitstream.append(tabel_kode[int(img[y, x])])
    return "".join(bitstream)


def decode_citra(bitstream, akar_pohon, tinggi, lebar):
    hasil_piksel = []

    if akar_pohon.kiri is None and akar_pohon.kanan is None:
        hasil_piksel = [akar_pohon.nilai_keabuan] * (tinggi * lebar)
    else:
        simpul_aktif = akar_pohon
        for bit in bitstream:
            if bit == "0":
                simpul_aktif = simpul_aktif.kiri
            else:
                simpul_aktif = simpul_aktif.kanan

            if simpul_aktif.kiri is None and simpul_aktif.kanan is None:
                hasil_piksel.append(simpul_aktif.nilai_keabuan)
                simpul_aktif = akar_pohon

    # Susun kembali list 1D menjadi matriks citra 2D menggunakan numpy
    citra_dekompresi = np.zeros((tinggi, lebar), dtype=np.uint8)
    idx = 0
    for y in range(tinggi):
        for x in range(lebar):
            citra_dekompresi[y, x] = hasil_piksel[idx]
            idx += 1

    return citra_dekompresi


print("=== KOMPRESI HUFFMAN  ===")

path_gambar = r"D:\Tugas\Semester 3\PCD\PCD\Citra\citra_rgb.png"
img = cv2.imread(path_gambar, cv2.IMREAD_GRAYSCALE)

if img is None:
        print("Gambar tidak ditemukan!")
        exit()

tinggi, lebar = img.shape
bit_per_piksel_awal = 8
total_piksel = tinggi * lebar

    # Hitung histogram manual memakai array numpy
hist = np.zeros(256, dtype=np.int32)
for y in range(tinggi):
    for x in range(lebar):
            hist[int(img[y, x])] += 1

    tabel_frekuensi = {i: int(hist[i]) for i in range(256) if hist[i] > 0}

# Bangun pohon & buat tabel kode Huffman
akar = bangun_pohon_huffman(tabel_frekuensi)
tabel_kode = telusuri_kode_huffman(akar)

# Tampilkan tabel kode Huffman
print("\nDerajat Keabuan | Frekuensi | Peluang | Kode Huffman | Panjang Bit")
print("-" * 70)

ukuran_setelah_kompresi = 0
for nilai in sorted(tabel_kode.keys()):
    frek = tabel_frekuensi[nilai]
    peluang = frek / total_piksel
    kode = tabel_kode[nilai]
    panjang = len(kode)
    ukuran_setelah_kompresi += frek * panjang
    print(f"{nilai:15d} | {frek:9d} | {peluang:7.4f} | {kode:12s} | {panjang} bit")

# Hitung ukuran & ratio kompresi (rumus buku hal. 37)
ukuran_sebelum_kompresi = total_piksel * bit_per_piksel_awal
ratio_kompresi = 100.0 - ((ukuran_setelah_kompresi / ukuran_sebelum_kompresi) * 100.0)

print("\n=== HASIL PERHITUNGAN ===")
print(f"Total piksel                : {total_piksel}")
print(f"Ukuran sebelum kompresi     : {ukuran_sebelum_kompresi} bit")
print(f"Ukuran setelah kompresi     : {ukuran_setelah_kompresi} bit")
print(f"Ratio kompresi              : {ratio_kompresi:.2f}%")

# Jika mode citra asli: encode, decode, simpan, dan tampilkan visualisasi
if img is not None:
    hasil_bitstream = encode_citra(img, tabel_kode)
    citra_dekompresi = decode_citra(hasil_bitstream, akar, tinggi, lebar)

    print(f"Panjang bitstream aktual    : {len(hasil_bitstream)} bit")
    print(f"Identik dengan citra asli?  : {np.array_equal(img, citra_dekompresi)}")

    folder_skrip = os.path.dirname(os.path.abspath(__file__))
    path_output = os.path.join(folder_skrip, "hasil_dekompresi_huffman.png")
    cv2.imwrite(path_output, citra_dekompresi)
    print(f"Citra hasil dekompresi disimpan di: {path_output}")

    # Visualisasi perbandingan
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))

    axes[0, 0].imshow(img, cmap="gray", vmin=0, vmax=255)
    axes[0, 0].set_title("Citra Asli (Grayscale)")
    axes[0, 0].axis("off")

    axes[0, 1].imshow(citra_dekompresi, cmap="gray", vmin=0, vmax=255)
    axes[0, 1].set_title(f"Hasil Dekompresi Huffman (Ratio {ratio_kompresi:.2f}%)")
    axes[0, 1].axis("off")

    axes[1, 0].bar(range(256), hist, width=1, color="steelblue")
    axes[1, 0].set_title("Histogram Citra Asli")
    axes[1, 0].set_xlabel("Derajat Keabuan")
    axes[1, 0].set_ylabel("Frekuensi")
    axes[1, 0].set_xlim(0, 255)

    panjang_bit_per_level = [len(tabel_kode[i]) if i in tabel_kode else 0 for i in range(256)]
    axes[1, 1].bar(range(256), panjang_bit_per_level, width=1, color="darkorange")
    axes[1, 1].set_title("Panjang Kode Huffman per Derajat Keabuan")
    axes[1, 1].set_xlabel("Derajat Keabuan")
    axes[1, 1].set_ylabel("Jumlah Bit")
    axes[1, 1].set_xlim(0, 255)

    plt.tight_layout()
    plt.show()