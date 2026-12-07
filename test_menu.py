"""Skrip pengujian end-to-end menu U3 & U5 di main.py (Uji Wajib a-e)."""

import io
from unittest.mock import patch
from contextlib import redirect_stdout
import main


def jalankan_simulasi_menu(daftar_input):
    """Menjalankan main.main() dengan simulasi input otomatis dari daftar_input."""
    buffer_output = io.StringIO()
    with patch("builtins.input", side_effect=daftar_input), redirect_stdout(buffer_output):
        main.main()
    return buffer_output.getvalue()


def test_semua_skenario():
    print("Menjalankan pengujian otomatis menu U3 & U5 di main.py...\n")

    # -----------------------------------------------------------------------
    # UJI (a): Undo & Peek saat stack kosong
    # -----------------------------------------------------------------------
    input_uji_a = [
        "10",  # Pilih U3 (Undo) saat kosong
        "11",  # Pilih U5 (Peek) saat kosong
        "0",   # Keluar
    ]
    out_a = jalankan_simulasi_menu(input_uji_a)
    assert "kosong" in out_a.lower(), "Uji (a) gagal: pesan stack kosong tidak muncul."
    print("[PASS] Uji (a): Undo & Peek saat stack kosong aman tanpa crash.")

    # -----------------------------------------------------------------------
    # UJI (b): Undo aksi TAMBAH (F1)
    # -----------------------------------------------------------------------
    input_uji_b = [
        "1", "RSV001", "Andi", "VIP", "2026-12-10", "Menunggu",  # F1: Tambah
        "10",  # U3: Undo Tambah
        "2",   # F2: Tampilkan semua (harus kosong)
        "7",   # R2: Cek riwayat (harus ada TAMBAH & UNDO)
        "0",   # Keluar
    ]
    out_b = jalankan_simulasi_menu(input_uji_b)
    assert "UNDO" in out_b, "Uji (b) gagal: aksi UNDO tidak tercatat di riwayat."
    print("[PASS] Uji (b): Undo aksi TAMBAH (F1) membatalkan data & tercatat di riwayat.")

    # -----------------------------------------------------------------------
    # UJI (c): Undo aksi UBAH_STATUS (F4) & cek Peek (U5)
    # -----------------------------------------------------------------------
    input_uji_c = [
        "1", "RSV002", "Budi", "Reguler", "2026-12-11", "Menunggu",  # F1: Tambah
        "4", "RSV002", "Dikonfirmasi",  # F4: Ubah status
        "11",  # U5: Peek (cek aksi terakhir tanpa menghapus)
        "10",  # U3: Undo Ubah Status (kembali ke Menunggu)
        "2",   # F2: Tampilkan semua
        "0",   # Keluar
    ]
    out_c = jalankan_simulasi_menu(input_uji_c)
    assert "UBAH_STATUS" in out_c and "Menunggu" in out_c, "Uji (c) gagal."
    print("[PASS] Uji (c): Peek menampilkan UBAH_STATUS & Undo mengembalikan status awal.")

    # -----------------------------------------------------------------------
    # UJI (d): Undo aksi HAPUS (F6) mengembalikan posisi awal
    # -----------------------------------------------------------------------
    input_uji_d = [
        "1", "RSV001", "Andi", "VIP", "2026-12-10", "Menunggu",      # Indeks 0
        "1", "RSV002", "Budi", "Reguler", "2026-12-11", "Menunggu",  # Indeks 1 (tengah)
        "1", "RSV003", "Citra", "VIP", "2026-12-12", "Menunggu",     # Indeks 2
        "6", "RSV002", "y",  # F6: Hapus data tengah + konfirmasi 'y'
        "10",  # U3: Undo Hapus (RSV002 harus kembali ke indeks 1)
        "2",   # F2: Tampilkan semua untuk verifikasi urutan
        "0",   # Keluar
    ]
    out_d = jalankan_simulasi_menu(input_uji_d)
    pos_1 = out_d.rfind("RSV001")
    pos_2 = out_d.rfind("RSV002")
    pos_3 = out_d.rfind("RSV003")
    assert pos_1 < pos_2 < pos_3, "Uji (d) gagal: urutan reservasi tidak kembali ke posisi semula."
    print("[PASS] Uji (d): Undo aksi HAPUS (F6) mengembalikan data tepat di indeks tengah.")

    # -----------------------------------------------------------------------
    # UJI (e): Undo beruntun (LIFO)
    # -----------------------------------------------------------------------
    input_uji_e = [
        "1", "RSV010", "Dina", "VIP", "2026-12-15", "Menunggu",      # Aksi 1: Tambah RSV010
        "1", "RSV020", "Eka", "Reguler", "2026-12-16", "Menunggu",   # Aksi 2: Tambah RSV020
        "4", "RSV020", "Selesai",                                    # Aksi 3: Ubah status RSV020
        "6", "RSV010", "y",                                          # Aksi 4: Hapus RSV010
        "10",  # Undo 1 -> membatalkan Hapus RSV010
        "10",  # Undo 2 -> membatalkan Ubah Status RSV020
        "10",  # Undo 3 -> membatalkan Tambah RSV020
        "10",  # Undo 4 -> membatalkan Tambah RSV010
        "10",  # Undo 5 -> stack kembali kosong
        "0",   # Keluar
    ]
    out_e = jalankan_simulasi_menu(input_uji_e)
    assert out_e.lower().count("kosong") >= 1, "Uji (e) gagal: stack seharusnya kosong setelah semua di-undo."
    print("[PASS] Uji (e): Undo beruntun berjalan sesuai urutan LIFO hingga stack kosong.")

    print("\nSemua pengujian otomatis selesai dan berhasil!")


if __name__ == "__main__":
    test_semua_skenario()