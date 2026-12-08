import os
import cv2
import numpy as np
import matplotlib.pyplot as plt


class SimpulHuffman:
    def __init__(self, nilai_keabuan, frekuensi, peluang, urutan, kiri=None, kanan=None):
        self.nilai_keabuan = nilai_keabuan
        self.frekuensi = frekuensi  
        self.peluang = peluang      
        self.urutan = urutan        
        self.kiri = kiri
        self.kanan = kanan


def urutkan_simpul_menaik(daftar_simpul):

    n = len(daftar_simpul)
    for i in range(n - 1):
        indeks_min = i
        for j in range(i + 1, n):
           
            if (daftar_simpul[j].frekuensi < daftar_simpul[indeks_min].frekuensi) or (
                daftar_simpul[j].frekuensi == daftar_simpul[indeks_min].frekuensi
                and daftar_simpul[j].urutan < daftar_simpul[indeks_min].urutan
            ):
                indeks_min = j
        if indeks_min != i:
            daftar_simpul[i], daftar_simpul[indeks_min] = (
                daftar_simpul[indeks_min],
                daftar_simpul[i],
            )


def bangun_pohon_huffman(tabel_frekuensi, total_piksel):
    
    daftar_pohon = []
    urutan_simpul = 0

    for nilai in sorted(tabel_frekuensi.keys()):
        frek = tabel_frekuensi[nilai]
        if frek > 0:
            peluang = frek / total_piksel  # pk = nk / n
            daftar_pohon.append(
                SimpulHuffman(nilai, frek, peluang, urutan_simpul)
            )
            urutan_simpul += 1

    while len(daftar_pohon) > 1:
        urutkan_simpul_menaik(daftar_pohon)

        simpul_kiri = daftar_pohon[0]
        simpul_kanan = daftar_pohon[1]

        frek_gabungan = simpul_kiri.frekuensi + simpul_kanan.frekuensi
        peluang_gabungan = simpul_kiri.peluang + simpul_kanan.peluang

        akar_baru = SimpulHuffman(
            nilai_keabuan=None,
            frekuensi=frek_gabungan,
            peluang=peluang_gabungan,
            urutan=urutan_simpul,
            kiri=simpul_kiri,
            kanan=simpul_kanan,
        )
        urutan_simpul += 1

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

    citra_dekompresi = np.zeros((tinggi, lebar), dtype=np.uint8)
    idx = 0
    for y in range(tinggi):
        for x in range(lebar):
            citra_dekompresi[y, x] = hasil_piksel[idx]
            idx += 1

    return citra_dekompresi


def hitung_rms_dan_psnr(citra_asli, citra_hasil, b=255):
    
    tinggi, lebar = citra_asli.shape
    selisih_kuadrat = (citra_asli.astype(np.float64) - citra_hasil.astype(np.float64)) ** 2
    rms = np.sqrt(np.sum(selisih_kuadrat) / (tinggi * lebar))

    if rms == 0:
        psnr = float("inf")
    else:
        psnr = 20.0 * np.log10(b / rms)

    return rms, psnr


def proses_kompresi_huffman(path_gambar, judul_citra="Citra"):
    print("\n" + "=" * 78)
    print(f"PROSES KOMPRESI HUFFMAN - {judul_citra.upper()}")
    print("=" * 78)

    img = cv2.imread(path_gambar, cv2.IMREAD_GRAYSCALE)
    if img is None:
        print(f"[{judul_citra}] Gambar tidak ditemukan di: {path_gambar}")
        return None

    tinggi, lebar = img.shape
    bit_per_piksel_awal = 8  # 2^8 = 256 derajat keabuan
    total_piksel = tinggi * lebar  # n = tinggi x lebar

    hist = np.zeros(256, dtype=np.int32)
    for y in range(tinggi):
        for x in range(lebar):
            hist[int(img[y, x])] += 1

    tabel_frekuensi = {i: int(hist[i]) for i in range(256) if hist[i] > 0}

    akar = bangun_pohon_huffman(tabel_frekuensi, total_piksel)
    tabel_kode = telusuri_kode_huffman(akar)

    print(f"\nTabel Kode Huffman ({os.path.basename(path_gambar)}):")
    print("Derajat Keabuan (k) | Frekuensi (nk) | Peluang P(k) | Kode Huffman | Ukuran")
    print("-" * 78)

    ukuran_setelah_kompresi = 0
    for nilai in sorted(tabel_kode.keys()):
        frek = tabel_frekuensi[nilai]
        peluang = frek / total_piksel  # P(k) = nk / n
        kode = tabel_kode[nilai]
        panjang = len(kode)
        ukuran_setelah_kompresi += frek * panjang
        print(f"{nilai:19d} | {frek:14d} | {peluang:12.4f} | {kode:12s} | {panjang} bit")

    # Rumus Ukuran & Ratio Kompresi (Buku hal. 34 & 37)
    ukuran_sebelum_kompresi = total_piksel * bit_per_piksel_awal
    ratio_kompresi = 100.0 - ((ukuran_setelah_kompresi / ukuran_sebelum_kompresi) * 100.0)

    # Proses Encode & Decode
    hasil_bitstream = encode_citra(img, tabel_kode)
    citra_dekompresi = decode_citra(hasil_bitstream, akar, tinggi, lebar)

    rms, psnr = hitung_rms_dan_psnr(img, citra_dekompresi, b=255)

    print(f"\n=== HASIL PERHITUNGAN ({judul_citra}) ===")
    print(f"File                        : {os.path.basename(path_gambar)}")
    print(f"Dimensi citra               : {lebar} x {tinggi} piksel")
    print(f"Total piksel (n)            : {total_piksel}")
    print(f"Ukuran sebelum kompresi     : {ukuran_sebelum_kompresi} bit")
    print(f"Ukuran setelah kompresi     : {ukuran_setelah_kompresi} bit")
    print(f"Ratio kompresi              : {ratio_kompresi:.2f}%")
    print(f"Nilai RMS                   : {rms:.4f}")
    print(f"Nilai PSNR                  : {psnr} dB (Lossless)")
    print(f"Panjang bitstream aktual    : {len(hasil_bitstream)} bit")
    print(f"Identik dengan citra asli?  : {np.array_equal(img, citra_dekompresi)}")

    folder_skrip = os.path.dirname(os.path.abspath(__file__))
    nama_dasar = os.path.splitext(os.path.basename(path_gambar))[0]
    path_output = os.path.join(folder_skrip, f"hasil_dekompresi_{nama_dasar}.png")
    cv2.imwrite(path_output, citra_dekompresi)
    print(f"Citra hasil dekompresi disimpan di: {path_output}")

    return {
        "judul": judul_citra,
        "nama_file": os.path.basename(path_gambar),
        "img": img,
        "citra_dekompresi": citra_dekompresi,
        "hist": hist,
        "tabel_kode": tabel_kode,
        "ratio": ratio_kompresi,
        "ukuran_awal": ukuran_sebelum_kompresi,
        "ukuran_akhir": ukuran_setelah_kompresi,
    }

print("=== KOMPRESI HUFFMAN 2 CITRA (SESUAI BUKU PENGOLAHAN CITRA) ===")

daftar_input = [
    (r"D:\Tugas\Semester 3\PCD\30 x 30.bmp", "Citra 1"),
    (r"D:\Tugas\Semester 3\PCD\sample_1280x853.bmp", "Citra 2"),
]

hasil_semua = []
for path, label in daftar_input:
    hasil = proses_kompresi_huffman(path, judul_citra=label)
    if hasil is not None:
        hasil_semua.append(hasil)


if hasil_semua:
    print("\n" + "=" * 78)
    print("RINGKASAN PERBANDINGAN")
    print("=" * 78)
    for item in hasil_semua:
        print(
            f"{item['judul']} ({item['nama_file']}): "
            f"{item['ukuran_awal']} bit -> {item['ukuran_akhir']} bit "
            f"(Ratio Kompresi: {item['ratio']:.2f}%)"
        )

    jumlah = len(hasil_semua)
    fig, axes = plt.subplots(jumlah, 4, figsize=(16, 4 * jumlah))
    if jumlah == 1:
        axes = np.expand_dims(axes, axis=0)

    for idx, item in enumerate(hasil_semua):
        axes[idx, 0].imshow(item["img"], cmap="gray", vmin=0, vmax=255)
        axes[idx, 0].set_title(f"{item['judul']}: Asli\n({item['nama_file']})")
        axes[idx, 0].axis("off")

        axes[idx, 1].imshow(item["citra_dekompresi"], cmap="gray", vmin=0, vmax=255)
        axes[idx, 1].set_title(f"{item['judul']}: Dekompresi\n(Ratio {item['ratio']:.2f}%)")
        axes[idx, 1].axis("off")

        axes[idx, 2].bar(range(256), item["hist"], width=1, color="steelblue")
        axes[idx, 2].set_title(f"{item['judul']}: Histogram")
        axes[idx, 2].set_xlabel("Derajat Keabuan")
        axes[idx, 2].set_ylabel("Frekuensi")
        axes[idx, 2].set_xlim(0, 255)

        panjang_bit = [
            len(item["tabel_kode"][i]) if i in item["tabel_kode"] else 0
            for i in range(256)
        ]
        axes[idx, 3].bar(range(256), panjang_bit, width=1, color="darkorange")
        axes[idx, 3].set_title(f"{item['judul']}: Panjang Kode Bit")
        axes[idx, 3].set_xlabel("Derajat Keabuan")
        axes[idx, 3].set_ylabel("Jumlah Bit")
        axes[idx, 3].set_xlim(0, 255)

    plt.tight_layout()
    plt.show()