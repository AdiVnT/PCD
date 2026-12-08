from PIL import Image
import matplotlib.pyplot as plt
from matplotlib.widgets import Button
import textwrap


def kompresi_rle_manual(piksel):
    """Menghitung Run Length Encoding (RLE) secara manual dari deretan piksel 1D."""
    if not piksel:
        return []

    hasil_rle = []
    nilai_sekarang = piksel[0]
    jumlah = 1

    for i in range(1, len(piksel)):
        if piksel[i] == nilai_sekarang and jumlah < 255:
            jumlah += 1
        else:
            hasil_rle.append(nilai_sekarang)
            hasil_rle.append(jumlah)
            nilai_sekarang = piksel[i]
            jumlah = 1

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


def proses_data_gambar(nama_gambar, label, file_kompresi, gambar_rekonstruksi, cetak_detail_rle=False):
    """Memproses kompresi & dekompresi satu gambar lalu mengembalikan dictionary hasilnya."""
    print("=" * 65)
    print(f"MEMPROSES GAMBAR: {label}")
    print("=" * 65)

    img_rgb = Image.open(nama_gambar).convert("RGB")
    img_gray = img_rgb.convert("L")

    lebar, tinggi = img_rgb.size
    piksel_rgb = list(img_rgb.getdata())
    piksel_gray = list(img_gray.getdata())

    data_rle = kompresi_rle_manual(piksel_gray)
    simpan_file_rle(file_kompresi, lebar, tinggi, data_rle)

    ukuran_rgb = lebar * tinggi * 3
    ukuran_gray = len(piksel_gray)
    ukuran_rle = len(data_rle) + 8
    rasio_dari_gray = 100 - (ukuran_rle / ukuran_gray * 100)
    rasio_dari_rgb = 100 - (ukuran_rle / ukuran_rgb * 100)

    print(f"Dimensi gambar              : {lebar} x {tinggi} piksel")
    print(f"Ukuran data asli RGB        : {ukuran_rgb:,} byte")
    print(f"Ukuran data Grayscale       : {ukuran_gray:,} byte")
    print(f"Ukuran setelah RLE          : {ukuran_rle:,} byte (tersimpan di '{file_kompresi}')")
    print(f"Penghematan (vs Grayscale)  : {rasio_dari_gray:.2f}%")
    print(f"Penghematan (vs RGB asli)   : {rasio_dari_rgb:.2f}%")

    lebar_baca, tinggi_baca, data_rle_baca = baca_file_rle(file_kompresi)
    piksel_hasil = dekompresi_rle_manual(data_rle_baca)

    img_hasil = Image.new("L", (lebar_baca, tinggi_baca))
    img_hasil.putdata(piksel_hasil)
    img_hasil.save(gambar_rekonstruksi)

    print(f"Verifikasi lossless (Gray)  : {piksel_gray == piksel_hasil}")
    print(f"Gambar rekonstruksi         : tersimpan di '{gambar_rekonstruksi}'")

    if cetak_detail_rle:
        matriks = [piksel_gray[i * lebar : (i + 1) * lebar] for i in range(tinggi)]
        barisan_str = " ".join(str(p) for p in piksel_gray)
        pasangan_str = " ".join(f"({data_rle[i]},{data_rle[i+1]})" for i in range(0, len(data_rle), 2))
        hasil_kode_str = " ".join(str(x) for x in data_rle)
        selisih = len(piksel_gray) - len(data_rle)
        ket_selisih = (
            f"jadi berkurang {selisih} nilai" if selisih > 0
            else f"jadi bertambah {abs(selisih)} nilai" if selisih < 0
            else "jumlah nilai tetap sama"
        )

        print("\n--- MATRIKS NILAI PIKSEL (GRAYSCALE) ---")
        for baris in matriks:
            print(" | ".join(f"{val:3d}" for val in baris))
        print("\n--- PROSES RUN-LENGTH ENCODING (RLE) ---")
        print(f"- Barisan derajat keabuan ({len(piksel_gray)} nilai):\n  {barisan_str}")
        print(f"- Pasangan run-length:\n  {pasangan_str}")
        print(f"- Hasil pengkodean ({len(data_rle)} nilai, {ket_selisih}):\n  {hasil_kode_str}\n")

    return {
        "label": label,
        "img_rgb": img_rgb,
        "img_gray": img_gray,
        "img_hasil": img_hasil,
        "lebar": lebar,
        "tinggi": tinggi,
        "piksel_rgb": piksel_rgb,
        "piksel_gray": piksel_gray,
        "piksel_hasil": piksel_hasil,
        "data_rle": data_rle,
        "ukuran_gray": ukuran_gray,
        "ukuran_rle": ukuran_rle,
        "rasio": rasio_dari_gray,
    }


def gambar_slide_detail_rle(fig, data):
    """Menggambar halaman detail matriks nilai piksel & proses RLE."""
    lebar, tinggi = data["lebar"], data["tinggi"]
    piksel_gray, data_rle = data["piksel_gray"], data["data_rle"]
    matriks = [piksel_gray[i * lebar : (i + 1) * lebar] for i in range(tinggi)]

    barisan_str = " ".join(str(p) for p in piksel_gray)
    pasangan_str = " ".join(f"({data_rle[i]},{data_rle[i+1]})" for i in range(0, len(data_rle), 2))
    hasil_kode_str = " ".join(str(x) for x in data_rle)

    selisih = len(piksel_gray) - len(data_rle)
    ket_selisih = (
        f"jadi berkurang {selisih} nilai" if selisih > 0
        else f"jadi bertambah {abs(selisih)} nilai" if selisih < 0
        else "jumlah nilai tetap sama"
    )

    gs = fig.add_gridspec(2, 1, height_ratios=[1.3, 1], top=0.88, bottom=0.12, left=0.06, right=0.96, hspace=0.25)
    ax_grid = fig.add_subplot(gs[0])
    ax_teks = fig.add_subplot(gs[1])

    fig.suptitle(
        f"Visualisasi Nilai Piksel & Proses RLE ({data['label']}: {lebar} x {tinggi})",
        fontsize=12, fontweight="bold"
    )

    ax_grid.imshow(data["img_gray"], cmap="gray", vmin=0, vmax=255)
    ukuran_font = max(5, min(11, int(90 / max(lebar, tinggi))))

    for y in range(tinggi):
        for x in range(lebar):
            nilai = matriks[y][x]
            warna_teks = "white" if nilai < 128 else "black"
            ax_grid.text(
                x, y, str(nilai),
                ha="center", va="center",
                color=warna_teks, fontsize=ukuran_font, fontweight="bold"
            )

    ax_grid.set_xticks([x - 0.5 for x in range(lebar + 1)], minor=True)
    ax_grid.set_yticks([y - 0.5 for y in range(tinggi + 1)], minor=True)
    ax_grid.grid(which="minor", color="red", linestyle="-", linewidth=0.5, alpha=0.6)
    ax_grid.tick_params(which="both", bottom=False, left=False, labelbottom=False, labelleft=False)
    ax_grid.set_title("Matriks Nilai Derajat Keabuan Tiap Piksel")

    teks_rle = (
        f"- Dinyatakan dalam barisan nilai derajat keabuan (ada {len(piksel_gray)} nilai):\n"
        f"  {textwrap.fill(barisan_str, width=95)}\n\n"
        f"- Hitung run-length (nilai, jumlah kemunculan berurutan):\n"
        f"  {textwrap.fill(pasangan_str, width=95)}\n\n"
        f"- Hasil pengkodean (ada {len(data_rle)} nilai, {ket_selisih}):\n"
        f"  {textwrap.fill(hasil_kode_str, width=95)}"
    )

    ax_teks.axis("off")
    ax_teks.text(
        0.01, 0.98, teks_rle,
        va="top", ha="left", fontsize=8.5, family="monospace",
        bbox=dict(boxstyle="round,pad=0.6", facecolor="#f8f9fa", edgecolor="#cccccc")
    )


def gambar_slide_perbandingan(fig, data):
    """Menggambar halaman perbandingan citra asli RGB vs hasil RLE grayscale beserta histogram."""
    hr, hg, hb = hitung_histogram_rgb_manual(data["piksel_rgb"])
    hist_hasil = hitung_histogram_gray_manual(data["piksel_hasil"])
    intensitas = list(range(256))

    gs = fig.add_gridspec(2, 2, top=0.86, bottom=0.14, left=0.08, right=0.96, hspace=0.35, wspace=0.22)
    ax00 = fig.add_subplot(gs[0, 0])
    ax01 = fig.add_subplot(gs[0, 1])
    ax10 = fig.add_subplot(gs[1, 0])
    ax11 = fig.add_subplot(gs[1, 1])

    fig.suptitle(
        f"Perbandingan Spatial Compression (RLE) - {data['label']}\n"
        f"Data Grayscale: {data['ukuran_gray']:,} byte | Setelah RLE: {data['ukuran_rle']:,} byte | Rasio RLE: {data['rasio']:.2f}%",
        fontsize=12, fontweight="bold"
    )

    ax00.imshow(data["img_rgb"])
    ax00.set_title("Citra Asli RGB (Sebelum Kompresi)")
    ax00.axis("off")

    ax01.imshow(data["img_hasil"], cmap="gray", vmin=0, vmax=255)
    ax01.set_title("Citra Hasil Dekompresi RLE (Grayscale)")
    ax01.axis("off")

    ax10.plot(intensitas, hr, color="red", alpha=0.8, label="Red")
    ax10.plot(intensitas, hg, color="green", alpha=0.8, label="Green")
    ax10.plot(intensitas, hb, color="blue", alpha=0.8, label="Blue")
    ax10.set_title("Histogram RGB Citra Asli (Sebelum)")
    ax10.set_xlabel("Intensitas Warna (0-255)")
    ax10.set_ylabel("Jumlah Piksel")
    ax10.set_xlim(0, 255)
    ax10.legend()
    ax10.grid(axis="y", linestyle="--", alpha=0.5)

    ax11.bar(intensitas, hist_hasil, color="gray", width=1.0)
    ax11.set_title("Histogram Grayscale Hasil RLE (Sesudah)")
    ax11.set_xlabel("Derajat Keabuan (0-255)")
    ax11.set_ylabel("Jumlah Piksel")
    ax11.set_xlim(0, 255)
    ax11.grid(axis="y", linestyle="--", alpha=0.5)


def tampilkan_dalam_satu_window(daftar_slide):
    """Menampilkan semua slide dalam 1 jendela Matplotlib dengan tombol Previous & Next di pojok kiri bawah."""
    fig = plt.figure(figsize=(12, 8))
    state = {"idx": 0, "btn_prev": None, "btn_next": None}

    def render_slide():
        fig.clf()
        fungsi_gambar, data_slide = daftar_slide[state["idx"]]
        fungsi_gambar(fig, data_slide)

        # Tambahkan tombol Previous & Next di pojok kiri bawah
        ax_prev = fig.add_axes([0.02, 0.015, 0.11, 0.045])
        ax_next = fig.add_axes([0.14, 0.015, 0.11, 0.045])

        btn_prev = Button(ax_prev, "< Previous", color="#e9ecef", hovercolor="#ced4da")
        btn_next = Button(ax_next, "Next >", color="#e9ecef", hovercolor="#ced4da")

        btn_prev.on_clicked(ke_sebelumnya)
        btn_next.on_clicked(ke_berikutnya)

        # Simpan referensi tombol agar tetap aktif saat diklik
        state["btn_prev"] = btn_prev
        state["btn_next"] = btn_next

        fig.text(
            0.27, 0.03,
            f"Halaman {state['idx'] + 1} / {len(daftar_slide)}   (Gunakan tombol atau panah keyboard ← / →)",
            fontsize=9.5, color="#333333"
        )

        fig.canvas.draw_idle()

    def ke_sebelumnya(event=None):
        state["idx"] = (state["idx"] - 1) % len(daftar_slide)
        render_slide()

    def ke_berikutnya(event=None):
        state["idx"] = (state["idx"] + 1) % len(daftar_slide)
        render_slide()

    def on_key(event):
        if event.key == "left":
            ke_sebelumnya()
        elif event.key == "right":
            ke_berikutnya()

    fig.canvas.mpl_connect("key_press_event", on_key)
    render_slide()
    plt.show()


# ==================== PROGRAM UTAMA ====================
gambar_kecil = r"PCD\Image Compression\uji_rle_10x10.png"
gambar_besar = r"PCD\Image Compression\Screenshot 2026-12-03 091747.png"

# 1. Proses kedua gambar terlebih dahulu
data_kecil = proses_data_gambar(
    nama_gambar=gambar_kecil,
    label="Resolusi Kecil",
    file_kompresi="hasil_kecil.rle",
    gambar_rekonstruksi="hasil_dekompresi_kecil.png",
    cetak_detail_rle=True,
)

data_besar = proses_data_gambar(
    nama_gambar=gambar_besar,
    label="Resolusi Besar",
    file_kompresi="hasil_besar.rle",
    gambar_rekonstruksi="hasil_dekompresi_besar.png",
    cetak_detail_rle=False,
)

# 2. Susun urutan halaman untuk ditampilkan dalam 1 jendela
daftar_slide = [
    (gambar_slide_detail_rle, data_kecil),
    (gambar_slide_perbandingan, data_kecil),
    (gambar_slide_perbandingan, data_besar),
]

tampilkan_dalam_satu_window(daftar_slide)