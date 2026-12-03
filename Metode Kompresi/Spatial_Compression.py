from PIL import Image
import matplotlib.pyplot as plt


def kompresi_rle_manual(piksel):
    """Menghitung Run Length Encoding (RLE) secara manual dari deretan piksel 1D."""
    if not piksel:
        return []

    hasil_rle = []
    nilai_sekarang = piksel[0]
    jumlah = 1

    for i in range(1, len(piksel)):
        # Batasi maksimal 255 agar jumlah kemunculan muat dalam 1 byte (0-255)
        if piksel[i] == nilai_sekarang and jumlah < 255:
            jumlah += 1
        else:
            hasil_rle.append(nilai_sekarang)
            hasil_rle.append(jumlah)
            nilai_sekarang = piksel[i]
            jumlah = 1

    # Simpan pasangan terakhir
    hasil_rle.append(nilai_sekarang)
    hasil_rle.append(jumlah)

    return hasil_rle


def dekompresi_rle_manual(data_rle):
    """Mengembalikan deretan kode RLE menjadi deretan piksel asli secara manual."""
    piksel_kembali = []

    for i in range(0, len(data_rle), 2):
        nilai = data_rle[i]
        jumlah = data_rle[i + 1]
        for _ in range(jumlah):
            piksel_kembali.append(nilai)

    return piksel_kembali


def hitung_histogram_rgb_manual(piksel_rgb):
    """Menghitung histogram frekuensi intensitas (0-255) untuk kanal R, G, dan B."""
    hist_r = [0] * 256
    hist_g = [0] * 256
    hist_b = [0] * 256

    for r, g, b in piksel_rgb:
        hist_r[r] += 1
        hist_g[g] += 1
        hist_b[b] += 1

    return hist_r, hist_g, hist_b


def hitung_histogram_gray_manual(piksel_gray):
    """Menghitung histogram frekuensi derajat keabuan (0-255) secara manual."""
    hist = [0] * 256
    for nilai in piksel_gray:
        hist[nilai] += 1
    return hist


def simpan_file_rle(nama_file, lebar, tinggi, data_rle):
    """Menyimpan hasil kompresi ke file biner (.rle) dengan header ukuran gambar."""
    with open(nama_file, "wb") as f:
        f.write(lebar.to_bytes(4, "big"))
        f.write(tinggi.to_bytes(4, "big"))
        f.write(bytes(data_rle))


def baca_file_rle(nama_file):
    """Membaca kembali file biner (.rle) menjadi ukuran dan deretan kode RLE."""
    with open(nama_file, "rb") as f:
        lebar = int.from_bytes(f.read(4), "big")
        tinggi = int.from_bytes(f.read(4), "big")
        data_rle = list(f.read())
    return lebar, tinggi, data_rle


def tampilkan_perbandingan(img_rgb, img_hasil, piksel_rgb, piksel_hasil, ukuran_gray, ukuran_rle, rasio):
    """Menampilkan citra asli RGB vs hasil RLE grayscale beserta histogram masing-masing."""
    hr, hg, hb = hitung_histogram_rgb_manual(piksel_rgb)
    hist_hasil = hitung_histogram_gray_manual(piksel_hasil)
    intensitas = list(range(256))

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle(
        f"Perbandingan Spatial Compression (RLE)\n"
        f"Data Grayscale: {ukuran_gray:,} byte | Setelah RLE: {ukuran_rle:,} byte | Rasio RLE: {rasio:.2f}%",
        fontsize=12,
        fontweight="bold",
    )

    # Baris 1: Gambar Sebelum (RGB) & Sesudah (Grayscale)
    axes[0, 0].imshow(img_rgb)
    axes[0, 0].set_title("Citra Asli RGB (Sebelum Kompresi)")
    axes[0, 0].axis("off")

    axes[0, 1].imshow(img_hasil, cmap="gray", vmin=0, vmax=255)
    axes[0, 1].set_title("Citra Hasil Dekompresi RLE (Grayscale)")
    axes[0, 1].axis("off")

    # Baris 2: Histogram Sebelum (RGB) & Sesudah (Grayscale)
    axes[1, 0].plot(intensitas, hr, color="red", alpha=0.8, label="Red")
    axes[1, 0].plot(intensitas, hg, color="green", alpha=0.8, label="Green")
    axes[1, 0].plot(intensitas, hb, color="blue", alpha=0.8, label="Blue")
    axes[1, 0].set_title("Histogram RGB Citra Asli (Sebelum)")
    axes[1, 0].set_xlabel("Intensitas Warna (0-255)")
    axes[1, 0].set_ylabel("Jumlah Piksel")
    axes[1, 0].set_xlim(0, 255)
    axes[1, 0].legend()
    axes[1, 0].grid(axis="y", linestyle="--", alpha=0.5)

    axes[1, 1].bar(intensitas, hist_hasil, color="gray", width=1.0)
    axes[1, 1].set_title("Histogram Grayscale Hasil RLE (Sesudah)")
    axes[1, 1].set_xlabel("Derajat Keabuan (0-255)")
    axes[1, 1].set_ylabel("Jumlah Piksel")
    axes[1, 1].set_xlim(0, 255)
    axes[1, 1].grid(axis="y", linestyle="--", alpha=0.5)

    plt.tight_layout(rect=[0, 0, 1, 0.92])
    plt.show()


# --- PROGRAM UTAMA ---
nama_gambar = r"PCD\Image Compression\Screenshot 2026-12-03 091747.png"
file_kompresi = "hasil.rle"
gambar_rekonstruksi = "hasil_dekompresi.png"

# 1. Baca gambar asli sebagai RGB untuk tampilan, lalu buat salinan Grayscale untuk RLE
img_rgb = Image.open(nama_gambar).convert("RGB")
img_gray = img_rgb.convert("L")

lebar, tinggi = img_rgb.size
piksel_rgb = list(img_rgb.getdata())
piksel_gray = list(img_gray.getdata())

# 2. Kompresi RLE secara manual pada data derajat keabuan (grayscale)
data_rle = kompresi_rle_manual(piksel_gray)
simpan_file_rle(file_kompresi, lebar, tinggi, data_rle)

# 3. Hitung perbandingan ukuran data
ukuran_rgb = lebar * tinggi * 3       # Data mentah RGB (3 byte/piksel)
ukuran_gray = len(piksel_gray)        # Data mentah Grayscale (1 byte/piksel)
ukuran_rle = len(data_rle) + 8        # +8 byte header lebar & tinggi
rasio_dari_gray = (1 - (ukuran_rle / ukuran_gray)) * 100
rasio_dari_rgb = (1 - (ukuran_rle / ukuran_rgb)) * 100

print(f"Dimensi gambar              : {lebar} x {tinggi} piksel")
print(f"Ukuran data asli RGB        : {ukuran_rgb:,} byte")
print(f"Ukuran data Grayscale       : {ukuran_gray:,} byte")
print(f"Ukuran setelah RLE          : {ukuran_rle:,} byte (tersimpan di '{file_kompresi}')")
print(f"Penghematan (vs Grayscale)  : {rasio_dari_gray:.2f}%")
print(f"Penghematan (vs RGB asli)   : {rasio_dari_rgb:.2f}%")

# 4. Dekompresi kembali dari file .rle
lebar_baca, tinggi_baca, data_rle_baca = baca_file_rle(file_kompresi)
piksel_hasil = dekompresi_rle_manual(data_rle_baca)

img_hasil = Image.new("L", (lebar_baca, tinggi_baca))
img_hasil.putdata(piksel_hasil)
img_hasil.save(gambar_rekonstruksi)

print(f"Verifikasi lossless (Gray)  : {piksel_gray == piksel_hasil}")
print(f"Gambar rekonstruksi         : tersimpan di '{gambar_rekonstruksi}'")

# 5. Tampilkan perbandingan di jendela Matplotlib
tampilkan_perbandingan(img_rgb, img_hasil, piksel_rgb, piksel_hasil, ukuran_gray, ukuran_rle, rasio_dari_gray)