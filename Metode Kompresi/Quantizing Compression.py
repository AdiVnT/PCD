from PIL import Image
import matplotlib.pyplot as plt


def quantizing_manual(piksel):
    hasil_quantizing = []

    for nilai in piksel:
        nilai_quant = round(nilai / 17)
        nilai_quant = min(15, nilai_quant)

        hasil_quantizing.append(nilai_quant)

    return hasil_quantizing


def dequantizing_manual(data_quant):
    piksel_kembali = []

    for nilai in data_quant:
        nilai_asli = nilai * 17
        piksel_kembali.append(nilai_asli)

    return piksel_kembali


def packing_quantizing(data_quant):
    hasil_byte = []

    for i in range(0, len(data_quant), 2):
        nilai_1 = data_quant[i]

        if i + 1 < len(data_quant):
            nilai_2 = data_quant[i + 1]
        else:
            nilai_2 = 0

        byte_gabung = (nilai_1 << 4) | nilai_2
        hasil_byte.append(byte_gabung)

    return hasil_byte


def unpacking_quantizing(data_byte, jumlah_piksel):
    hasil_quant = []

    for nilai in data_byte:
        nilai_1 = (nilai >> 4) & 15
        nilai_2 = nilai & 15

        hasil_quant.append(nilai_1)
        hasil_quant.append(nilai_2)

    return hasil_quant[:jumlah_piksel]


def simpan_file_quant(nama_file, lebar, tinggi, data_byte):
    with open(nama_file, "wb") as f:
        f.write(lebar.to_bytes(4, "big"))
        f.write(tinggi.to_bytes(4, "big"))
        f.write(bytes(data_byte))


def baca_file_quant(nama_file):
    with open(nama_file, "rb") as f:
        lebar = int.from_bytes(f.read(4), "big")
        tinggi = int.from_bytes(f.read(4), "big")
        data_byte = list(f.read())

    return lebar, tinggi, data_byte


def hitung_histogram_manual(piksel):
    histogram = [0] * 256

    for nilai in piksel:
        histogram[nilai] += 1

    return histogram


def tampilkan_perbandingan(
    img_asli,
    img_hasil,
    piksel_asli,
    piksel_hasil,
    ukuran_asli,
    ukuran_quant,
    rasio
):
    hist_asli = hitung_histogram_manual(piksel_asli)
    hist_hasil = hitung_histogram_manual(piksel_hasil)

    intensitas = list(range(256))

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))

    fig.suptitle(
        f"Perbandingan Quantizing Compression\n"
        f"Data Asli: {ukuran_asli:,} byte | "
        f"Setelah Quantizing: {ukuran_quant:,} byte | "
        f"Rasio: {rasio:.2f}%",
        fontsize=12,
        fontweight="bold"
    )

    axes[0, 0].imshow(img_asli, cmap="gray", vmin=0, vmax=255)
    axes[0, 0].set_title("Citra Asli Grayscale")
    axes[0, 0].axis("off")

    axes[0, 1].imshow(img_hasil, cmap="gray", vmin=0, vmax=255)
    axes[0, 1].set_title("Citra Hasil Quantizing")
    axes[0, 1].axis("off")

    axes[1, 0].plot(
        intensitas,
        hist_asli,
        color="blue"
    )
    axes[1, 0].set_title("Histogram Citra Asli")
    axes[1, 0].set_xlabel("Intensitas Keabuan")
    axes[1, 0].set_ylabel("Jumlah Piksel")
    axes[1, 0].set_xlim(0, 255)
    axes[1, 0].grid(axis="y", linestyle="--", alpha=0.5)

    axes[1, 1].bar(
        intensitas,
        hist_hasil,
        color="gray",
        width=1.0
    )
    axes[1, 1].set_title("Histogram Citra Hasil Quantizing")
    axes[1, 1].set_xlabel("Intensitas Keabuan")
    axes[1, 1].set_ylabel("Jumlah Piksel")
    axes[1, 1].set_xlim(0, 255)
    axes[1, 1].grid(axis="y", linestyle="--", alpha=0.5)

    plt.tight_layout(rect=[0, 0, 1, 0.92])
    plt.show()


nama_gambar = r"C:\Users\adi\Pictures\Screenshots\Screenshot 2026-12-07 234359.png"

img = Image.open(nama_gambar).convert("L")

lebar, tinggi = img.size
piksel_asli = list(img.getdata())

print("===== QUANTIZING COMPRESSION =====")
print("Ukuran gambar:", lebar, "x", tinggi)

data_quant = quantizing_manual(piksel_asli)

data_byte = packing_quantizing(data_quant)

nama_file = "hasil_quant.qnt"

simpan_file_quant(
    nama_file,
    lebar,
    tinggi,
    data_byte
)

jumlah_piksel = lebar * tinggi

ukuran_asli = jumlah_piksel
ukuran_quant = 8 + len(data_byte)

rasio = (ukuran_quant / ukuran_asli) * 100
penghematan = 100 - rasio

lebar_baca, tinggi_baca, data_baca = baca_file_quant(
    nama_file
)

data_unpack = unpacking_quantizing(
    data_baca,
    lebar_baca * tinggi_baca
)

piksel_hasil = dequantizing_manual(data_unpack)

img_hasil = Image.new(
    "L",
    (lebar_baca, tinggi_baca)
)

img_hasil.putdata(piksel_hasil)

img_hasil.save("hasil_dequantizing.png")

print("\n===== HASIL KOMPRESI =====")
print("Ukuran asli       :", ukuran_asli, "byte")
print("Ukuran setelah RLE:", ukuran_quant, "byte")
print(f"Rasio ukuran      : {rasio:.2f}%")
print(f"Penghematan       : {penghematan:.2f}%")

print("\nFile kompresi berhasil disimpan:", nama_file)
print("Gambar hasil disimpan: hasil_dequantizing.png")

tampilkan_perbandingan(
    img,
    img_hasil,
    piksel_asli,
    piksel_hasil,
    ukuran_asli,
    ukuran_quant,
    rasio
)