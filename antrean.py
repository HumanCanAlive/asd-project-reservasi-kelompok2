from collections import deque
from datetime import datetime
from riwayat import catat_riwayat
from undo import kosongkan_undo

# Penampung utama waiting list per slot:
# Key   : tuple (str_nomor_kamar, tanggal)
# Value : objek Queue()
waiting_list = {}

JENIS_KAMAR_VALID = ("Standard", "Deluxe", "Suite")


class Queue:
    """Implementasi struktur data antrean FIFO."""

    def __init__(self):
        self._data = deque()

    def enqueue(self, item):
        """Menambahkan elemen baru ke belakang antrean."""
        self._data.append(item)

    def dequeue(self):
        """Mengeluarkan dan mengembalikan elemen paling depan.
        Mengembalikan None jika antrean kosong agar tidak error.
        """
        if self.is_empty():
            return None
        return self._data.popleft()

    def front(self):
        """Melihat elemen paling depan tanpa menghapusnya.
        Mengembalikan None jika antrean kosong.
        """
        if self.is_empty():
            return None
        return self._data[0]

    def is_empty(self):
        """Mengembalikan True jika antrean kosong."""
        return len(self._data) == 0

    def size(self):
        """Mengembalikan jumlah elemen di dalam antrean."""
        return len(self._data)

    def to_list(self):
        """Mengembalikan salinan isi antrean (depan ke belakang)
        tanpa mengubah isi asli Queue.
        """
        return list(self._data)


# =====================================================================
# FUNGSI BANTU MANAJEMEN KUNCI & KETERSEDIAAN SLOT (Q1)
# =====================================================================

def buat_kunci_slot(nomor_kamar, tanggal):
    """Membentuk kunci tuple standar (nomor_kamar_str, tanggal)."""
    return (str(nomor_kamar).strip().lower(), str(tanggal).strip())


def ambil_antrean_slot(nomor_kamar, tanggal, buat_baru=False):
    """Mengambil objek Queue untuk slot (nomor kamar + tanggal) tertentu.
    Jika buat_baru=True dan slot belum punya antrean, dibuatkan Queue baru.
    """
    kunci = buat_kunci_slot(nomor_kamar, tanggal)
    if kunci not in waiting_list and buat_baru:
        waiting_list[kunci] = Queue()
    return waiting_list.get(kunci)


def ada_waiting_list(nomor_kamar, tanggal):
    """Mengecek apakah slot kamar pada tanggal tersebut memiliki antrean."""
    antrean = ambil_antrean_slot(nomor_kamar, tanggal, buat_baru=False)
    return antrean is not None and not antrean.is_empty()


def hitung_slot_terisi(daftar_reservasi, nomor_kamar, tanggal):
    """Menghitung jumlah reservasi yang menempati nomor kamar & tanggal tertentu.
    Status 'Aktif' dan 'Selesai' dihitung menempati slot; 'Dibatalkan' tidak dihitung.
    """
    target_kamar = str(nomor_kamar).strip().lower()
    target_tanggal = str(tanggal).strip()
    jumlah = 0

    for item in daftar_reservasi:
        kamar_item = str(item.get("nomor_kamar", "")).strip().lower()
        tanggal_item = str(
            item.get("tanggal_reservasi") or item.get("tanggal") or ""
        ).strip()
        status_item = str(item.get("status", "")).strip().lower()

        if (
            kamar_item == target_kamar
            and tanggal_item == target_tanggal
            and status_item in ("aktif", "selesai")
        ):
            jumlah += 1
    return jumlah


def is_slot_tersedia(daftar_reservasi, nomor_kamar, tanggal, kuota_slot=1):
    """Mengecek apakah kamar pada tanggal tersebut tersedia untuk reservasi langsung (F1):
    1. Jumlah reservasi Aktif/Selesai masih kurang dari kuota_slot.
    2. Tidak ada waiting list aktif pada slot tersebut.
    """
    terisi = hitung_slot_terisi(daftar_reservasi, nomor_kamar, tanggal)
    if terisi >= kuota_slot:
        return False
    if ada_waiting_list(nomor_kamar, tanggal):
        return False
    return True


# =====================================================================
# [BAGIAN Q3] FITUR Q3: DAFTAR WAITING LIST
# =====================================================================

_nomor_waiting_berikutnya = 1


def _kuota_default():
    from reservasi import KUOTA_SLOT

    return KUOTA_SLOT


def _validasi_tanggal(tanggal_str):
    """Memvalidasi format tanggal YYYY-MM-DD (ketat 4-2-2 digit)."""
    bagian = tanggal_str.strip().split("-")
    if len(bagian) != 3 or any(
        len(b) != p or not b.isdigit() for b, p in zip(bagian, (4, 2, 2))
    ):
        return False
    try:
        datetime.strptime(tanggal_str.strip(), "%Y-%m-%d")
        return True
    except ValueError:
        return False


def _normalisasi_jenis(jenis_input):
    """Mencocokkan jenis kamar dengan pilihan valid (Standard/Deluxe/Suite)."""
    for pilihan in JENIS_KAMAR_VALID:
        if jenis_input.strip().casefold() == pilihan.casefold():
            return pilihan
    return None


def daftar_waiting_list(daftar_reservasi, kuota_slot=None):
    """Q3: Mendaftarkan pemesan ke waiting list untuk kamar yang penuh/sedang mengantre."""
    global _nomor_waiting_berikutnya
    if kuota_slot is None:
        kuota_slot = _kuota_default()

    print("\n=== DAFTAR WAITING LIST KAMAR HOTEL ===")

    # 1. Input & validasi nama pemesan (sama seperti F1)
    nama_pemesan = input("Masukkan nama pemesan: ").strip()
    if not nama_pemesan:
        print("Error: Nama pemesan tidak boleh kosong.")
        return False
    if not nama_pemesan.replace(" ", "").isalpha():
        print("Error: Nama hanya boleh berisi huruf dan spasi, tanpa angka atau simbol.")
        return False

    # 2. Input & validasi jenis kamar (Standard / Deluxe / Suite)
    jenis_input = input("Masukkan jenis kamar (Standard/Deluxe/Suite): ").strip()
    jenis = _normalisasi_jenis(jenis_input)
    if jenis is None:
        print("Error: Jenis kamar harus Standard, Deluxe, atau Suite.")
        return False

    # 3. Input & validasi nomor kamar (bilangan bulat > 0)
    try:
        nomor_kamar = int(input("Masukkan nomor kamar: ").strip())
    except ValueError:
        print("Error: Nomor kamar harus berupa angka bulat, misalnya 101.")
        return False
    if nomor_kamar <= 0:
        print("Error: Nomor kamar harus lebih besar dari 0.")
        return False

    # 4. Input & validasi tanggal (YYYY-MM-DD)
    tanggal = input("Masukkan tanggal reservasi (YYYY-MM-DD): ").strip()
    if not _validasi_tanggal(tanggal):
        print("Error: Format tanggal tidak valid. Gunakan format YYYY-MM-DD.")
        return False

    # 5. Input & validasi lama menginap (bilangan bulat > 0)
    try:
        lama_menginap = int(input("Masukkan lama menginap (hari): ").strip())
    except ValueError:
        print("Error: Lama menginap harus berupa angka bulat, misalnya 2.")
        return False
    if lama_menginap <= 0:
        print("Error: Lama menginap harus lebih dari 0 hari.")
        return False

    # 6. Pastikan slot memang TIDAK tersedia (penuh atau sudah ada antrean)
    if is_slot_tersedia(daftar_reservasi, nomor_kamar, tanggal, kuota_slot=kuota_slot):
        print(
            f"Kamar {nomor_kamar} pada tanggal {tanggal} masih tersedia! "
            "Silakan lakukan reservasi langsung melalui menu F1 (Tambah Reservasi)."
        )
        return False

    # 7. Masukkan ke Queue slot terkait
    no_waiting = _nomor_waiting_berikutnya
    waktu_daftar = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    data_antrean = {
        "no_waiting": no_waiting,
        "nama_pemesan": nama_pemesan,
        "jenis_reservasi": jenis,
        "nomor_kamar": nomor_kamar,
        "tanggal_reservasi": tanggal,
        "lama_menginap": lama_menginap,
        "waktu_daftar": waktu_daftar,
    }

    antrean_slot = ambil_antrean_slot(nomor_kamar, tanggal, buat_baru=True)
    antrean_slot.enqueue(data_antrean)

    # Nomor urut hanya naik jika berhasil masuk antrean
    _nomor_waiting_berikutnya += 1

    print(
        f"Berhasil masuk waiting list! No. Waiting: {no_waiting} | "
        f"Posisi antrean ke-{antrean_slot.size()} untuk Kamar {nomor_kamar} ({tanggal})."
    )
    return True


# =====================================================================
# [BAGIAN Q4] FITUR Q4: NAIKKAN DARI WAITING LIST
# =====================================================================

def _kode_reservasi_sudah_dipakai(daftar_reservasi, kode):
    """Mengecek apakah kode reservasi sudah ada di daftar_reservasi (case-insensitive)."""
    target = kode.strip().casefold()
    return any(
        str(item.get("kode") or item.get("kode_reservasi") or "").strip().casefold() == target
        for item in daftar_reservasi
    )


def naikkan_dari_waiting_list(
    daftar_reservasi,
    data_riwayat,
    stack_undo,
    buat_reservasi,
    kuota_slot=None,
):
    """Q4: Promosikan, hapus, atau tunda pemesan terdepan waiting list."""
    if kuota_slot is None:
        kuota_slot = _kuota_default()

    print("\n=== NAIKKAN DARI WAITING LIST ===")

    # 1. Input & validasi slot tujuan (nomor kamar + tanggal)
    try:
        nomor_kamar = int(input("Masukkan nomor kamar: ").strip())
    except ValueError:
        print("Error: Nomor kamar harus berupa angka bulat, misalnya 101.")
        return False
    if nomor_kamar <= 0:
        print("Error: Nomor kamar harus lebih besar dari 0.")
        return False

    tanggal = input("Masukkan tanggal reservasi (YYYY-MM-DD): ").strip()
    if not _validasi_tanggal(tanggal):
        print("Error: Format tanggal tidak valid. Gunakan format YYYY-MM-DD.")
        return False

    # 2. Cek keberadaan antrean pada slot
    kunci_slot = buat_kunci_slot(nomor_kamar, tanggal)
    antrean_slot = waiting_list.get(kunci_slot)
    if antrean_slot is None or antrean_slot.is_empty():
        print(f"Tidak ada waiting list untuk Kamar {nomor_kamar} pada tanggal {tanggal}.")
        return False

    # 3. Cek kapasitas kuota slot (Aktif + Selesai)
    if hitung_slot_terisi(daftar_reservasi, nomor_kamar, tanggal) >= kuota_slot:
        print(f"Kamar {nomor_kamar} pada tanggal {tanggal} masih penuh, pemesan belum bisa dinaikkan.")
        return False

    # 4. Tampilkan pemesan terdepan menggunakan front() TANPA dequeue()
    pemesan = antrean_slot.front()
    jenis_pemesan = pemesan.get("jenis_reservasi", "-")
    kamar_pemesan = pemesan.get("nomor_kamar", nomor_kamar)
    tanggal_pemesan = pemesan.get("tanggal_reservasi", tanggal)
    lama_pemesan = pemesan.get("lama_menginap", 1)

    print("\nPemesan terdepan:")
    print(f"No. Waiting   : {pemesan.get('no_waiting', '-')}")
    print(f"Nama          : {pemesan.get('nama_pemesan', '-')}")
    print(f"Jenis Kamar   : {jenis_pemesan}")
    print(f"Nomor Kamar   : {kamar_pemesan}")
    print(f"Tanggal       : {tanggal_pemesan}")
    print(f"Lama Menginap : {lama_pemesan} hari")

    # 5. Konfirmasi operator (y / t / n)
    while True:
        pilihan = input("\nNaikkan (y), tidak jadi/hapus dari antrean (t), atau kembali (n)? ").strip().casefold()
        if pilihan in ("y", "t", "n"):
            break
        print("Pilihan tidak valid. Masukkan y, t, atau n.")

    if pilihan == "n":
        print("Proses dibatalkan; pemesan tetap berada di waiting list.")
        return False

    if pilihan == "t":
        antrean_slot.dequeue()
        print("Pemesan telah dihapus dari waiting list.")
        return True

    # 6. Opsi 'y': Validasi kode reservasi baru SEBELUM memanggil dequeue()
    while True:
        kode = input("Masukkan kode reservasi baru (atau ketik 'batal'): ").strip()
        if kode.casefold() == "batal":
            print("Kenaikan dibatalkan; pemesan tetap berada di waiting list.")
            return False
        if len(kode) < 3:
            print("Kode reservasi minimal 3 karakter.")
        elif _kode_reservasi_sudah_dipakai(daftar_reservasi, kode):
            print("Kode reservasi sudah digunakan. Silakan coba lagi.")
        else:
            break

    # Keluarkan dari antrean setelah kode dinyatakan valid
    pemesan_dikeluarkan = antrean_slot.dequeue()
    nama_pemesan = pemesan_dikeluarkan.get("nama_pemesan", "-")

    # Buat reservasi berstatus 'Aktif' via fungsi inti di reservasi.py
    reservasi_baru = buat_reservasi(
        daftar_reservasi,
        kode,
        nama_pemesan,
        jenis_pemesan,
        kamar_pemesan,
        tanggal_pemesan,
        lama_pemesan,
    )
    if reservasi_baru is None:
        print("Gagal membuat reservasi baru.")
        return False

    # Catat riwayat khusus WAITING_NAIK & kosongkan stack undo
    catat_riwayat(
        data_riwayat,
        "WAITING_NAIK",
        reservasi_baru.get("kode", kode),
        nama_pemesan,
        f"Waiting #{pemesan_dikeluarkan.get('no_waiting', '-')}",
        f"{jenis_pemesan}; Kamar {kamar_pemesan}; {tanggal_pemesan}",
    )
    kosongkan_undo(stack_undo)

    print(
        f"Pemesan '{nama_pemesan}' berhasil dinaikkan menjadi reservasi aktif "
        f"(Kode: {kode}, Kamar {kamar_pemesan})."
    )
    return True


# =====================================================================
# [BAGIAN Q6] FITUR Q6: LIHAT WAITING LIST
# =====================================================================

def lihat_waiting_list():
    """Q6: Menampilkan daftar waiting list yang dikelompokkan per slot kamar aktif."""
    slot_aktif = [
        (kunci, antrean)
        for kunci, antrean in waiting_list.items()
        if antrean is not None and not antrean.is_empty()
    ]

    if not slot_aktif:
        print("Belum ada waiting list.")
        return

    print("\n=== DAFTAR WAITING LIST AKTIF ===")
    garis = "=" * 96

    for (kamar_key, tanggal), antrean in slot_aktif:
        daftar_item = antrean.to_list()
        label_kamar = daftar_item[0].get("nomor_kamar", kamar_key) if daftar_item else kamar_key

        print(f"\nSlot: Kamar {label_kamar} | Tanggal: {tanggal} (Total antrean: {antrean.size()})")
        print(garis)
        print(
            f"{'Posisi':<8}{'No.Wait':<9}{'Nama Pemesan':<22}"
            f"{'Jenis':<12}{'Lama':<10}{'Waktu Daftar':<22}"
        )
        print(garis)

        for posisi, item in enumerate(daftar_item, start=1):
            lama_str = f"{item.get('lama_menginap', '-')} hari"
            print(
                f"{posisi:<8}"
                f"{item.get('no_waiting', '-'):<9}"
                f"{item.get('nama_pemesan', '-'):<22}"
                f"{item.get('jenis_reservasi', '-'):<12}"
                f"{lama_str:<10}"
                f"{item.get('waktu_daftar', '-'):<22}"
            )

        print(garis)
        if not antrean.is_empty():
            terdepan = antrean.front()
            print(f"Berikutnya: {terdepan.get('nama_pemesan', '-')}.")