"""Skrip pengujian end-to-end 5 skenario Uji Wajib (a-e) menggunakan seluruh modul asli."""

import io
from contextlib import redirect_stdout
from unittest.mock import patch

import main


def jalankan_simulasi_menu(daftar_input):
    """Jalankan main.main() dengan simulasi input terminal dan tangkap outputnya."""
    buffer_output = io.StringIO()
    with patch("builtins.input", side_effect=daftar_input), redirect_stdout(buffer_output):
        main.main()
    return buffer_output.getvalue()


def test_semua_skenario():
    print("=== PENGUJIAN END-TO-END 5 SKENARIO UJI WAJIB (a-e) ===\n")

    # -----------------------------------------------------------------------
    # Uji (a): Undo (U3) & Peek (U5) saat stack kosong
    # -----------------------------------------------------------------------
    out_a = jalankan_simulasi_menu([
        "10",  # U3: Undo saat stack kosong
        "11",  # U5: Peek saat stack kosong
        "0",   # Keluar
    ])
    assert "tidak ada aksi yang dapat di-undo (stack kosong)" in out_a.lower(), (
        "Uji (a) gagal: pesan U3 stack kosong tidak muncul."
    )
    assert "belum ada aksi tercatat di dalam stack" in out_a.lower(), (
        "Uji (a) gagal: pesan U5 stack kosong tidak muncul."
    )
    print("[PASS] Uji (a): U3 (Undo) & U5 (Peek) saat stack kosong aman tanpa crash.")

    # -----------------------------------------------------------------------
    # Uji (b): Undo aksi TAMBAH (F1) + verifikasi F2 & R2
    # -----------------------------------------------------------------------
    out_b = jalankan_simulasi_menu([
        "1", "RSV001", "Andi", "Deluxe", "2026-12-10", "101", "2",  # F1: Tambah
        "10",  # U3: Undo TAMBAH
        "2",   # F2: Tampilkan semua (harus kosong)
        "7",   # R2: Tampilkan seluruh riwayat
        "0",   # Keluar
    ])
    assert "Belum ada data reservasi yang tersimpan." in out_b, (
        "Uji (b) gagal: data RSV001 tidak terhapus setelah Undo."
    )
    assert "UNDO (TAMBAH)" in out_b, (
        "Uji (b) gagal: aksi 'UNDO (TAMBAH)' tidak muncul di R2."
    )
    assert "TAMBAH 1 | UBAH_STATUS 0 | HAPUS 0 | UNDO 1 | Total 2" in out_b, (
        "Uji (b) gagal: ringkasan hitungan R2 tidak sesuai."
    )
    print("[PASS] Uji (b): Undo TAMBAH membatalkan data dan tercatat di R2 tanpa mengubah catatan lama.")

    # -----------------------------------------------------------------------
    # Uji (c): Peek (U5) & Undo UBAH_STATUS (F4) + verifikasi F2 & R3
    # -----------------------------------------------------------------------
    out_c = jalankan_simulasi_menu([
        "1", "RSV002", "Budi", "Standard", "2026-12-11", "102", "1",  # F1: Tambah
        "4", "RSV002", "1",   # F4: Ubah status (1 = Selesai)
        "11",                 # U5: Peek (cek puncak stack tanpa menghapus)
        "10",                 # U3: Undo UBAH_STATUS -> kembali ke Aktif
        "2",                  # F2: Tampilkan semua
        "8", "RSV002",        # R3: Riwayat per reservasi RSV002
        "0",                  # Keluar
    ])
    assert "Aksi         : UBAH_STATUS" in out_c, (
        "Uji (c) gagal: Peek tidak menampilkan aksi UBAH_STATUS."
    )
    assert "Total Stack  : 2 aksi" in out_c, (
        "Uji (c) gagal: jumlah item stack saat Peek seharusnya 2."
    )
    assert "[AKTIF]" in out_c, (
        "Uji (c) gagal: status RSV002 tidak kembali menjadi Aktif."
    )
    assert "UNDO (UBAH_STATUS)" in out_c and "Total ditemukan: 3 riwayat." in out_c, (
        "Uji (c) gagal: jejak UNDO (UBAH_STATUS) tidak tercatat lengkap di R3."
    )
    print("[PASS] Uji (c): Peek menampilkan UBAH_STATUS tanpa pop & Undo memulihkan status ke Aktif.")

    # -----------------------------------------------------------------------
    # Uji (d): Undo aksi HAPUS (F6) mengembalikan data tepat di posisi awal
    #          + verifikasi batal hapus ('n') tidak masuk stack & riwayat
    # -----------------------------------------------------------------------
    out_d = jalankan_simulasi_menu([
        "1", "RSV001", "Andi", "Deluxe", "2026-12-10", "101", "2",     # Indeks 0
        "1", "RSV002", "Budi", "Standard", "2026-12-11", "102", "1",   # Indeks 1 (tengah)
        "1", "RSV003", "Citra", "Suite", "2026-12-12", "201", "3",     # Indeks 2
        "6", "RSV002", "n",  # F6: Batal hapus (tidak boleh masuk stack/riwayat)
        "6", "RSV002", "y",  # F6: Hapus data tengah dengan konfirmasi 'y'
        "10",                # U3: Undo HAPUS -> RSV002 kembali ke indeks 1
        "2",                 # F2: Tampilkan semua untuk verifikasi urutan
        "7",                 # R2: Verifikasi catatan & hitungan
        "0",                 # Keluar
    ])
    assert "DAFTAR RESERVASI (3 data)" in out_d, (
        "Uji (d) gagal: jumlah reservasi setelah Undo HAPUS bukan 3."
    )
    tabel_f2 = out_d.split("DAFTAR RESERVASI (3 data)")[-1].split("=== SELURUH RIWAYAT ===")[0]
    pos_1 = tabel_f2.find("RSV001")
    pos_2 = tabel_f2.find("RSV002")
    pos_3 = tabel_f2.find("RSV003")
    assert 0 <= pos_1 < pos_2 < pos_3, (
        "Uji (d) gagal: RSV002 tidak kembali ke posisi tengah antara RSV001 dan RSV003."
    )
    assert "UNDO (HAPUS)" in out_d and "TAMBAH 3 | UBAH_STATUS 0 | HAPUS 1 | UNDO 1 | Total 5" in out_d, (
        "Uji (d) gagal: ringkasan riwayat R2 tidak sesuai."
    )
    print("[PASS] Uji (d): Batal hapus ('n') diabaikan & Undo HAPUS memulihkan RSV002 ke indeks tengah.")

    # -----------------------------------------------------------------------
    # Uji (e): Undo beruntun sesuai urutan LIFO hingga stack kosong + cek R4
    # -----------------------------------------------------------------------
    out_e = jalankan_simulasi_menu([
        "1", "RSV010", "Dina", "Suite", "2026-12-15", "301", "2",      # Aksi 1
        "1", "RSV020", "Eka", "Deluxe", "2026-12-16", "302", "1",      # Aksi 2
        "4", "RSV020", "2",                                            # Aksi 3 (2 = Dibatalkan)
        "6", "RSV010", "y",                                            # Aksi 4 (Hapus RSV010)
        "10",  # Undo 1 -> batal HAPUS RSV010
        "10",  # Undo 2 -> batal UBAH_STATUS RSV020
        "10",  # Undo 3 -> batal TAMBAH RSV020
        "10",  # Undo 4 -> batal TAMBAH RSV010
        "10",  # Undo 5 -> stack kosong
        "2",   # F2: Daftar reservasi harus kosong
        "9", "4",  # R4: 4 riwayat terbaru (keempat aksi UNDO)
        "0",   # Keluar
    ])
    u1 = out_e.find("reservasi 'RSV010' dikembalikan")
    u2 = out_e.find("status reservasi 'RSV020' dikembalikan")
    u3 = out_e.find("penambahan reservasi 'RSV020' dibatalkan")
    u4 = out_e.find("penambahan reservasi 'RSV010' dibatalkan")
    assert 0 <= u1 < u2 < u3 < u4, (
        "Uji (e) gagal: urutan Undo beruntun tidak mengikuti prinsip LIFO."
    )
    assert "Tidak ada aksi yang dapat di-undo (stack kosong)." in out_e, (
        "Uji (e) gagal: Undo ke-5 seharusnya mendeteksi stack kosong."
    )
    assert "Belum ada data reservasi yang tersimpan." in out_e, (
        "Uji (e) gagal: daftar reservasi seharusnya kosong setelah semua aksi di-undo."
    )
    assert "Menampilkan 4 riwayat terbaru." in out_e, (
        "Uji (e) gagal: R4 tidak menampilkan 4 riwayat terbaru."
    )
    print("[PASS] Uji (e): Undo beruntun berjalan tepat sesuai LIFO hingga kosong & tercatat di R4.")

    print("\nSemua 5 skenario Uji Wajib (a-e) lulus 100%!")


if __name__ == "__main__":
    test_semua_skenario()