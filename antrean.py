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