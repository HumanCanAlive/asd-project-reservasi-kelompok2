"""Entry point dan menu utama Sistem Manajemen Reservasi.

Tahap 1 : F1-F6 (list + dictionary)
Tahap 2 : R1-R4 (riwayat booking dengan Doubly Linked List)
Tahap 3 : U1-U5 (fitur Undo dengan Stack)
Tahap 4 : Q1-Q6 (waiting list dengan Queue)
"""

from antrean import (
    daftar_waiting_list,
    naikkan_dari_waiting_list,
    lihat_waiting_list,
)
from features.tampilkan_reservasi import tampilkan_semua_reservasi
from features.cari_reservasi import cari_reservasi
from features.filter_reservasi import filter_reservasi
from reservasi import (
    KUOTA_SLOT,
    proses_tambah_reservasi,
    proses_update_status_reservasi,
    proses_hapus_reservasi,
    tambah_reservasi_dari_waiting_list,
)
from riwayat import (
    LinkedList,
    catat_riwayat,
    tampilkan_riwayat,
    cari_riwayat_reservasi,
    tampilkan_riwayat_terbaru,
)
from undo import Stack, undo_terakhir


# ---------------------------------------------------------------------------
# R1 - Pencatatan riwayat otomatis (mencegah duplikasi jika modul sudah mencatat)
# ---------------------------------------------------------------------------

def _catat(data_riwayat, tail_sebelum, aksi, kode, nama, nilai_lama, nilai_baru):
    """Catat riwayat, kecuali fitur sudah mencatatnya sendiri."""
    if data_riwayat.tail is not tail_sebelum:
        return
    catat_riwayat(data_riwayat, aksi, kode, nama, nilai_lama, nilai_baru)
    print("Riwayat tercatat.")


def _ringkasan(reservasi):
    """Ringkasan 'jenis; tanggal' untuk kolom nilai riwayat."""
    return (
        f"{reservasi.get('jenis_reservasi', '-')}; "
        f"{reservasi.get('tanggal_reservasi', '-')}"
    )


# ---------------------------------------------------------------------------
# F1 - F6: Fitur Reservasi (terintegrasi R1, U2, & Q2 lewat reservasi.py)
# ---------------------------------------------------------------------------

def jalankan_f1(data_reservasi, data_riwayat, undo_stack):
    """F1 Tambah Reservasi + R1 (TAMBAH) + U2 (rekam undo) + Q2 (cek slot)."""
    tail_sebelum = data_riwayat.tail

    berhasil = proses_tambah_reservasi(data_reservasi, data_riwayat, undo_stack)

    # Pengaman: jika F1 ditolak validasi slot (Q2), pastikan riwayat tidak ikut tercatat
    if not berhasil:
        if data_riwayat.tail is not tail_sebelum:
            data_riwayat.tail = tail_sebelum
            if tail_sebelum is None:
                data_riwayat.head = None
            else:
                tail_sebelum.next = None
        return

    if data_reservasi:
        baru = data_reservasi[-1]
        _catat(
            data_riwayat,
            tail_sebelum,
            "TAMBAH",
            baru["kode"],
            baru["nama_pemesan"],
            "-",
            _ringkasan(baru),
        )


def jalankan_f2(data_reservasi, data_riwayat, undo_stack):
    """F2 Tampilkan Semua Reservasi."""
    tampilkan_semua_reservasi(data_reservasi)


def jalankan_f3(data_reservasi, data_riwayat, undo_stack):
    """F3 Cari Reservasi."""
    cari_reservasi(data_reservasi)


def jalankan_f4(data_reservasi, data_riwayat, undo_stack):
    """F4 Update Status + R1 (UBAH_STATUS) + U2 (rekam undo)."""
    status_sebelum = {r.get("kode"): r.get("status") for r in data_reservasi}
    tail_sebelum = data_riwayat.tail

    berhasil = proses_update_status_reservasi(data_reservasi, data_riwayat, undo_stack)

    if berhasil:
        for r in data_reservasi:
            status_lama = status_sebelum.get(r.get("kode"))
            if status_lama is not None and status_lama != r.get("status"):
                _catat(
                    data_riwayat,
                    tail_sebelum,
                    "UBAH_STATUS",
                    r["kode"],
                    r["nama_pemesan"],
                    status_lama,
                    r["status"],
                )
                break


def jalankan_f5(data_reservasi, data_riwayat, undo_stack):
    """F5 Filter Reservasi."""
    filter_reservasi(data_reservasi)


def jalankan_f6(data_reservasi, data_riwayat, undo_stack):
    """F6 Hapus Reservasi + R1 (HAPUS) + U2 (rekam undo setelah konfirmasi y)."""
    sebelum = list(data_reservasi)
    tail_sebelum = data_riwayat.tail

    berhasil = proses_hapus_reservasi(data_reservasi, data_riwayat, undo_stack)

    if berhasil:
        kode_tersisa = {r.get("kode") for r in data_reservasi}
        for r in sebelum:
            if r.get("kode") not in kode_tersisa:
                _catat(
                    data_riwayat,
                    tail_sebelum,
                    "HAPUS",
                    r["kode"],
                    r["nama_pemesan"],
                    _ringkasan(r),
                    "-",
                )
                break


# ---------------------------------------------------------------------------
# R2 - R4: Tampilan Riwayat (memanggil fungsi terbaru di riwayat.py)
# ---------------------------------------------------------------------------

def jalankan_r2(data_reservasi, data_riwayat, undo_stack):
    """R2 Tampilkan seluruh riwayat (termasuk catatan & hitungan UNDO/WAITING_NAIK)."""
    tampilkan_riwayat(data_riwayat)


def jalankan_r3(data_reservasi, data_riwayat, undo_stack):
    """R3 Tampilkan riwayat satu reservasi atau filter aksi (termasuk WAITING_NAIK)."""
    cari_riwayat_reservasi(data_riwayat)


def jalankan_r4(data_reservasi, data_riwayat, undo_stack):
    """R4 Tampilkan N riwayat terbaru (baru -> lama)."""
    tampilkan_riwayat_terbaru(data_riwayat)


# ---------------------------------------------------------------------------
# U3 & U5: Fitur Undo (Stack)
# ---------------------------------------------------------------------------

def jalankan_u3(data_reservasi, data_riwayat, undo_stack):
    """U3 Undo aksi terakhir (LIFO)."""
    if undo_stack.is_empty():
        print("Tidak ada aksi yang dapat di-undo (stack kosong).")
        return
    undo_terakhir(data_reservasi, data_riwayat, undo_stack)


def jalankan_u5(data_reservasi, data_riwayat, undo_stack):
    """U5 Lihat aksi terakhir tanpa membatalkan (peek)."""
    if undo_stack.is_empty():
        print("Belum ada aksi tercatat di dalam stack (stack kosong).")
        return

    aksi_terakhir = undo_stack.peek()
    aksi = aksi_terakhir.get("aksi", "-")
    kode = aksi_terakhir.get("kode")
    nama = aksi_terakhir.get("nama_pemesan")

    # Fallback jika struktur entri hanya menyimpan data_sebelum/data_sesudah
    sumber = aksi_terakhir.get("data_sesudah") or aksi_terakhir.get("data_sebelum") or {}
    if not kode:
        kode = sumber.get("kode", "-")
    if not nama:
        nama = sumber.get("nama_pemesan", "-")

    print("\n=== AKSI TERAKHIR DI STACK (PEEK) ===")
    print(f"Aksi         : {aksi}")
    print(f"Kode         : {kode}")
    print(f"Nama Pemesan : {nama}")
    print(f"Total Stack  : {undo_stack.size()} aksi")


# ---------------------------------------------------------------------------
# Q3, Q4, Q6: Fitur Waiting List (Queue)
# ---------------------------------------------------------------------------

def jalankan_q3(data_reservasi, data_riwayat, undo_stack):
    """Q3 Daftar Waiting List untuk slot yang penuh atau memiliki antrean."""
    daftar_waiting_list(data_reservasi, kuota_slot=KUOTA_SLOT)


def jalankan_q4(data_reservasi, data_riwayat, undo_stack):
    """Q4 Naikkan pemesan terdepan dari Waiting List (+ Q5 riwayat & reset undo)."""
    naikkan_dari_waiting_list(
        data_reservasi,
        data_riwayat,
        undo_stack,
        tambah_reservasi_dari_waiting_list,
        kuota_slot=KUOTA_SLOT,
    )


def jalankan_q6(data_reservasi, data_riwayat, undo_stack):
    """Q6 Lihat Waiting List per slot aktif."""
    lihat_waiting_list()


# ---------------------------------------------------------------------------
# Menu Utama
# ---------------------------------------------------------------------------

MENU = {
    "1": ("F1. Tambah Reservasi", jalankan_f1, "F1"),
    "2": ("F2. Tampilkan Semua Reservasi", jalankan_f2, "F2"),
    "3": ("F3. Cari Reservasi", jalankan_f3, "F3"),
    "4": ("F4. Update Status", jalankan_f4, "F4"),
    "5": ("F5. Filter Reservasi", jalankan_f5, "F5"),
    "6": ("F6. Hapus Reservasi", jalankan_f6, "F6"),
    "7": ("R2. Tampilkan Seluruh Riwayat", jalankan_r2, "R2"),
    "8": ("R3. Riwayat per Reservasi", jalankan_r3, "R3"),
    "9": ("R4. Riwayat Terbaru (N terakhir)", jalankan_r4, "R4"),
    "10": ("U3. Undo Aksi Terakhir", jalankan_u3, "U3"),
    "11": ("U5. Lihat Aksi Terakhir (Peek)", jalankan_u5, "U5"),
    "12": ("Q3. Daftar Waiting List", jalankan_q3, "Q3"),
    "13": ("Q4. Naikkan dari Waiting List", jalankan_q4, "Q4"),
    "14": ("Q6. Lihat Waiting List", jalankan_q6, "Q6"),
}

ALIAS = {alias: kunci for kunci, (_, _, alias) in MENU.items()}


def tampilkan_menu():
    """Cetak daftar menu utama."""
    print("\n" + "=" * 54)
    print("             SISTEM MANAJEMEN RESERVASI")
    print("=" * 54)
    for kunci, (label, _, _) in MENU.items():
        print(f"{kunci:>2}. {label}")
    print(" 0. Keluar")
    print("-" * 54)
    print(f"Kuota aktif per slot : {KUOTA_SLOT}")
    print("R1 & U2 : riwayat & undo direkam otomatis di F1, F4, F6")
    print("Q5      : naik waiting list catat WAITING_NAIK & reset undo")
    print("=" * 54)


def main():
    """Jalankan menu utama sampai pengguna memilih keluar."""
    data_reservasi = []          # Tahap 1: list of dictionary
    data_riwayat = LinkedList()  # Tahap 2: Doubly Linked List
    undo_stack = Stack()         # Tahap 3: Stack untuk Undo
    # Tahap 4: waiting_list per slot dikelola di modul antrean.py

    while True:
        tampilkan_menu()
        try:
            pilihan = input("Pilih menu (0-14): ").strip().upper()
        except (EOFError, KeyboardInterrupt):
            print("\nProgram dihentikan.")
            break

        pilihan = ALIAS.get(pilihan, pilihan)

        if pilihan == "0":
            print("Terima kasih. Program selesai.")
            break

        if pilihan not in MENU:
            print("Pilihan tidak valid. Masukkan angka 0-14.")
            continue

        _, fitur, _ = MENU[pilihan]
        try:
            fitur(data_reservasi, data_riwayat, undo_stack)
        except (EOFError, KeyboardInterrupt):
            print("\nProses dibatalkan, kembali ke menu.")


if __name__ == "__main__":
    main()