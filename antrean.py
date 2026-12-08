from collections import deque

# Penampung utama waiting list per slot:
# Key   : tuple (detail_lowercase_strip, tanggal)
# Value : objek Queue()
waiting_list = {}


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

def buat_kunci_slot(detail, tanggal):
    """Membentuk kunci tuple standar (detail_lowercase_strip, tanggal)."""
    return (detail.strip().lower(), tanggal.strip())


def ambil_antrean_slot(detail, tanggal, buat_baru=False):
    """Mengambil objek Queue untuk slot tertentu.
    Jika buat_baru=True dan slot belum punya antrean, dibuatkan Queue baru.
    """
    kunci = buat_kunci_slot(detail, tanggal)
    if kunci not in waiting_list and buat_baru:
        waiting_list[kunci] = Queue()
    return waiting_list.get(kunci)


def ada_waiting_list(detail, tanggal):
    """Mengecek apakah slot memiliki pemesan yang sedang mengantre."""
    antrean = ambil_antrean_slot(detail, tanggal, buat_baru=False)
    return antrean is not None and not antrean.is_empty()


def hitung_slot_terisi(daftar_reservasi, detail, tanggal):
    """Menghitung jumlah reservasi yang menempati slot pada detail & tanggal tertentu.
    Status 'Aktif' dan 'Selesai' dihitung menempati slot; 'Dibatalkan' tidak dihitung.
    """
    target_detail = detail.strip().lower()
    target_tanggal = tanggal.strip()
    jumlah = 0

    for item in daftar_reservasi:
        if (
            item.get("detail", "").strip().lower() == target_detail
            and item.get("tanggal", "").strip() == target_tanggal
            and item.get("status", "").strip().lower() in ("aktif", "selesai")
        ):
            jumlah += 1
    return jumlah


def is_slot_tersedia(daftar_reservasi, detail, tanggal, kuota_slot=1):
    """Mengecek apakah slot tersedia untuk reservasi langsung (F1):
    1. Jumlah reservasi Aktif/Selesai masih kurang dari kuota_slot.
    2. Tidak ada waiting list aktif pada slot tersebut.
    """
    terisi = hitung_slot_terisi(daftar_reservasi, detail, tanggal)
    if terisi >= kuota_slot:
        return False
    if ada_waiting_list(detail, tanggal):
        return False
    return True

# =====================================================================
# [BAGIAN Q3] FITUR Q3: DAFTAR WAITING LIST
# =====================================================================
from datetime import datetime

_nomor_waiting_berikutnya = 1


def _kuota_default():
    from reservasi import KUOTA_SLOT

    return KUOTA_SLOT


def _validasi_tanggal(tanggal_str):
    """Memvalidasi format tanggal YYYY-MM-DD."""
    try:
        datetime.strptime(tanggal_str.strip(), "%Y-%m-%d")
        return True
    except ValueError:
        return False


def daftar_waiting_list(daftar_reservasi, kuota_slot=None):
    """Q3: Mendaftarkan pemesan ke waiting list untuk slot yang penuh/sedang mengantre."""
    global _nomor_waiting_berikutnya
    if kuota_slot is None:
        kuota_slot = _kuota_default()

    print("\n=== DAFTAR WAITING LIST ===")

    # 1. Input & validasi nama pemesan
    nama_pemesan = input("Masukkan nama pemesan: ").strip()
    if not nama_pemesan:
        print("Error: Nama pemesan tidak boleh kosong.")
        return False

    # 2. Input & validasi jenis reservasi (Ruangan / Tiket)
    jenis_input = input("Masukkan jenis reservasi (Ruangan/Tiket): ").strip()
    jenis_lower = jenis_input.lower()
    if jenis_lower == "ruangan":
        jenis = "Ruangan"
    elif jenis_lower == "tiket":
        jenis = "Tiket"
    else:
        print("Error: Jenis reservasi harus 'Ruangan' atau 'Tiket'.")
        return False

    # 3. Input & validasi detail
    detail = input("Masukkan detail reservasi (misal Ruang Meeting A / Jenis Tiket): ").strip()
    if not detail:
        print("Error: Detail reservasi tidak boleh kosong.")
        return False

    # 4. Input & validasi tanggal (format YYYY-MM-DD seperti F1)
    tanggal = input("Masukkan tanggal reservasi (YYYY-MM-DD): ").strip()
    if not _validasi_tanggal(tanggal):
        print("Error: Format tanggal tidak valid. Gunakan format YYYY-MM-DD.")
        return False

    # 5. Pastikan slot memang TIDAK tersedia (penuh atau sudah ada antrean)
    if is_slot_tersedia(daftar_reservasi, detail, tanggal, kuota_slot=kuota_slot):
        print(
            f"Slot '{detail}' pada tanggal {tanggal} masih tersedia! "
            "Silakan lakukan reservasi langsung melalui menu F1 (Tambah Reservasi)."
        )
        return False

    # 6. Masukkan ke Queue slot terkait (kunci tuple dibuat otomatis oleh ambil_antrean_slot)
    no_waiting = _nomor_waiting_berikutnya
    waktu_daftar = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    data_antrean = {
        "no_waiting": no_waiting,
        "nama_pemesan": nama_pemesan,
        "jenis": jenis,
        "jenis_reservasi": jenis,
        "detail": detail,
        "tanggal": tanggal,
        "tanggal_reservasi": tanggal,
        "waktu_daftar": waktu_daftar,
    }

    antrean_slot = ambil_antrean_slot(detail, tanggal, buat_baru=True)
    antrean_slot.enqueue(data_antrean)

    # Nomor urut hanya naik jika berhasil masuk antrean
    _nomor_waiting_berikutnya += 1

    print(
        f"Berhasil masuk waiting list! No. Waiting: {no_waiting} | "
        f"Posisi antrean ke-{antrean_slot.size()} untuk slot '{detail}' ({tanggal})."
    )
    return True

# =====================================================================
# [BAGIAN Q4] FITUR Q4: NAIKKAN DARI WAITING LIST
# =====================================================================
from riwayat import catat_riwayat
from undo import kosongkan_undo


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

    # 1. Input & validasi slot tujuan
    jenis_input = input("Masukkan jenis reservasi (Ruangan/Tiket): ").strip().casefold()
    if jenis_input == "ruangan":
        jenis = "Ruangan"
    elif jenis_input == "tiket":
        jenis = "Tiket"
    else:
        print("Error: Jenis reservasi harus 'Ruangan' atau 'Tiket'.")
        return False

    detail = input("Masukkan detail reservasi: ").strip()
    if not detail:
        print("Error: Detail reservasi tidak boleh kosong.")
        return False

    tanggal = input("Masukkan tanggal reservasi (YYYY-MM-DD): ").strip()
    if not _validasi_tanggal(tanggal):
        print("Error: Format tanggal tidak valid. Gunakan format YYYY-MM-DD.")
        return False

    # 2. Cek keberadaan antrean pada slot
    kunci_slot = buat_kunci_slot(detail, tanggal)
    antrean_slot = waiting_list.get(kunci_slot)
    if antrean_slot is None or antrean_slot.is_empty():
        print("Tidak ada waiting list pada slot tersebut.")
        return False

    # 3. Cek kapasitas kuota slot (Aktif + Selesai)
    if hitung_slot_terisi(daftar_reservasi, detail, tanggal) >= kuota_slot:
        print("Slot masih penuh, pemesan belum bisa dinaikkan.")
        return False

    # 4. Tampilkan pemesan terdepan menggunakan front() TANPA dequeue()
    pemesan = antrean_slot.front()
    jenis_pemesan = pemesan.get("jenis") or pemesan.get("jenis_reservasi") or jenis
    detail_pemesan = pemesan.get("detail", detail)
    tanggal_pemesan = pemesan.get("tanggal") or pemesan.get("tanggal_reservasi") or tanggal

    print("\nPemesan terdepan:")
    print(f"No. Waiting : {pemesan.get('no_waiting', '-')}")
    print(f"Nama        : {pemesan.get('nama_pemesan', '-')}")
    print(f"Jenis       : {jenis_pemesan}")
    print(f"Detail      : {detail_pemesan}")
    print(f"Tanggal     : {tanggal_pemesan}")

    # 5. Konfirmasi operator (y / t / n)
    while True:
        pilihan = input("\nNaikkan (y), hapus dari antrean (t), atau tunda (n)? ").strip().casefold()
        if pilihan in ("y", "t", "n"):
            break
        print("Pilihan tidak valid. Masukkan y, t, atau n.")

    if pilihan == "n":
        print("Proses ditunda; pemesan tetap berada di waiting list.")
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
        detail_pemesan,
        tanggal_pemesan,
    )
    if reservasi_baru is None:
        print("Gagal membuat reservasi baru.")
        return False

    # Catat riwayat khusus WAITING_NAIK & kosongkan stack undo
    catat_riwayat(
        data_riwayat,
        "WAITING_NAIK",
        reservasi_baru.get("kode_reservasi", kode),
        nama_pemesan,
        "Waiting List",
        f"{jenis_pemesan}; {tanggal_pemesan}",
    )
    kosongkan_undo(stack_undo)

    print(f"Pemesan '{nama_pemesan}' berhasil dinaikkan menjadi reservasi aktif dengan kode {kode}.")
    return True

# =====================================================================
# [BAGIAN Q6] FITUR Q6: LIHAT WAITING LIST
# =====================================================================

def lihat_waiting_list():
    """Q6: Menampilkan daftar waiting list yang dikelompokkan per slot aktif."""
    slot_aktif = [
        (kunci, antrean)
        for kunci, antrean in waiting_list.items()
        if antrean is not None and not antrean.is_empty()
    ]

    if not slot_aktif:
        print("Belum ada waiting list.")
        return

    print("\n=== DAFTAR WAITING LIST AKTIF ===")
    garis = "=" * 92

    for (detail_key, tanggal), antrean in slot_aktif:
        daftar_item = antrean.to_list()
        label_detail = daftar_item[0].get("detail", detail_key) if daftar_item else detail_key

        print(f"\nSlot: {label_detail} | Tanggal: {tanggal} (Total antrean: {antrean.size()})")
        print(garis)
        print(
            f"{'Posisi':<8}{'No.Wait':<9}{'Nama Pemesan':<22}"
            f"{'Jenis':<12}{'Waktu Daftar':<22}"
        )
        print(garis)

        for posisi, item in enumerate(daftar_item, start=1):
            print(
                f"{posisi:<8}"
                f"{item.get('no_waiting', '-'):<9}"
                f"{item.get('nama_pemesan', '-'):<22}"
                f"{item.get('jenis', '-'):<12}"
                f"{item.get('waktu_daftar', '-'):<22}"
            )

        print(garis)
        if not antrean.is_empty():
            terdepan = antrean.front()
            print(f"Berikutnya: {terdepan.get('nama_pemesan', '-')}.")