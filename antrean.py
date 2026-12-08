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
from reservasi import KUOTA_SLOT

_nomor_waiting_berikutnya = 1


def _validasi_tanggal(tanggal_str):
    """Memvalidasi format tanggal YYYY-MM-DD."""
    try:
        datetime.strptime(tanggal_str.strip(), "%Y-%m-%d")
        return True
    except ValueError:
        return False


def daftar_waiting_list(daftar_reservasi, kuota_slot=KUOTA_SLOT):
    """Q3: Mendaftarkan pemesan ke waiting list untuk slot yang penuh/sedang mengantre."""
    global _nomor_waiting_berikutnya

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