from copy import deepcopy
from riwayat import catat_riwayat


class Stack:
    def __init__(self):
        self._items = []

    def is_empty(self):
        return len(self._items) == 0

    def push(self, item):
        self._items.append(item)

    def pop(self):
        if self.is_empty():
            return None
        return self._items.pop()

    def peek(self):
        if self.is_empty():
            return None
        return self._items[-1]

    def size(self):
        return len(self._items)

    def clear(self):
        """Mengosongkan seluruh stack undo menggunakan pop() berulang."""
        while not self.is_empty():
            self.pop()


def kosongkan_undo(stack_undo):
    """Helper untuk mengosongkan stack undo saat pemesan waiting list dinaikkan (Q4)."""
    if stack_undo is not None:
        stack_undo.clear()


def _ringkasan(reservasi):
    return (
        f"{reservasi.get('jenis_reservasi', '-')}; "
        f"{reservasi.get('tanggal_reservasi', '-')}"
    )


def rekam_undo(stack_undo, aksi, data_sebelum=None, data_sesudah=None, posisi=None):
    """Fungsi tunggal untuk merekam aksi ke Stack Undo."""
    sumber = data_sesudah if data_sesudah is not None else (data_sebelum or {})
    entri = {
        "aksi": aksi,
        "kode": sumber.get("kode", "-"),
        "nama_pemesan": sumber.get("nama_pemesan", "-"),
        "data_sebelum": deepcopy(data_sebelum) if data_sebelum is not None else None,
        "data_sesudah": deepcopy(data_sesudah) if data_sesudah is not None else None,
        "posisi": posisi,
    }
    stack_undo.push(entri)
    return entri


def undo_terakhir(data_reservasi, data_riwayat, stack_undo):
    """U3: Membatalkan aksi terakhir (LIFO) tanpa memanggil F1/F4/F6."""
    if stack_undo.is_empty():
        print("Tidak ada aksi yang dapat di-undo (stack kosong).")
        return False

    entri = stack_undo.pop()
    aksi = entri["aksi"]
    kode = entri["kode"]
    nama = entri["nama_pemesan"]
    sebelum = entri["data_sebelum"]
    sesudah = entri["data_sesudah"]
    posisi = entri["posisi"]

    if aksi == "TAMBAH":
        for i, item in enumerate(data_reservasi):
            if item.get("kode") == kode:
                data_reservasi.pop(i)
                break
        catat_riwayat(
            data_riwayat,
            "UNDO",
            kode,
            nama,
            _ringkasan(sesudah),
            "-",
            aksi_dibatalkan="TAMBAH",
        )
        print(f"Undo berhasil: penambahan reservasi '{kode}' dibatalkan.")
        return True

    if aksi == "UBAH_STATUS":
        for item in data_reservasi:
            if item.get("kode") == kode:
                item["status"] = sebelum["status"]
                break
        catat_riwayat(
            data_riwayat,
            "UNDO",
            kode,
            nama,
            sesudah["status"],
            sebelum["status"],
            aksi_dibatalkan="UBAH_STATUS",
        )
        print(
            f"Undo berhasil: status reservasi '{kode}' dikembalikan "
            f"dari '{sesudah['status']}' ke '{sebelum['status']}'."
        )
        return True

    if aksi == "HAPUS":
        data_pulih = deepcopy(sebelum)
        if posisi is not None and 0 <= posisi <= len(data_reservasi):
            data_reservasi.insert(posisi, data_pulih)
        else:
            data_reservasi.append(data_pulih)
        catat_riwayat(
            data_riwayat,
            "UNDO",
            kode,
            nama,
            "-",
            _ringkasan(sebelum),
            aksi_dibatalkan="HAPUS",
        )
        print(f"Undo berhasil: reservasi '{kode}' dikembalikan ke daftar.")
        return True

    print(f"Aksi '{aksi}' tidak dikenali.")
    return False