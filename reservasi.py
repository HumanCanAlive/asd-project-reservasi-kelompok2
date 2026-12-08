from copy import deepcopy

from features.hapus_reservasi import hapus_reservasi
from features.tambah_reservasi import tambah_reservasi
from features.update_reservasi import update_status_reservasi
from undo import Stack, rekam_undo

# Konstanta kuota maksimal reservasi Aktif/Selesai per slot (nomor kamar + tanggal)
KUOTA_SLOT = 1


def _ambil_kamar_dan_tanggal(reservasi):
    """Mengambil nomor kamar dan tanggal dari dictionary reservasi."""
    nomor_kamar = str(reservasi.get("nomor_kamar", "")).strip()
    tanggal = str(
        reservasi.get("tanggal_reservasi")
        or reservasi.get("tanggal")
        or ""
    ).strip()
    return nomor_kamar, tanggal


def _validasi_slot_f1(daftar_reservasi_sebelum, nomor_kamar, tanggal, kuota_slot=KUOTA_SLOT):
    """Memvalidasi ketersediaan slot kamar untuk F1 (Fitur Q2).
    Mengembalikan tuple (tersedia: bool, pesan_penolakan: str).
    """
    from antrean import ada_waiting_list, hitung_slot_terisi

    terisi = hitung_slot_terisi(daftar_reservasi_sebelum, nomor_kamar, tanggal)
    if terisi >= kuota_slot:
        return (
            False,
            f"Reservasi ditolak: Kamar {nomor_kamar} pada tanggal {tanggal} "
            f"sudah penuh (kuota {kuota_slot}). Silakan daftar melalui menu Waiting List.",
        )

    if ada_waiting_list(nomor_kamar, tanggal):
        return (
            False,
            f"Reservasi ditolak: Kamar {nomor_kamar} pada tanggal {tanggal} "
            f"masih memiliki antrean waiting list. Silakan daftar melalui menu Waiting List.",
        )

    return True, ""


def _rekam_jika_berhasil(stack_undo, aksi, data_sebelum, data_sesudah):
    if stack_undo is None:
        return
    rekam_undo(stack_undo, aksi, data_sebelum, data_sesudah)


def proses_tambah_reservasi(data_reservasi, data_riwayat=None, stack_undo=None):
    """F1 Tambah Reservasi dengan validasi slot kamar (Q2) sebelum pencatatan riwayat & undo."""
    jumlah_awal = len(data_reservasi)
    tambah_reservasi(data_reservasi, data_riwayat)

    if len(data_reservasi) > jumlah_awal:
        reservasi_kandidat = data_reservasi[-1]
        nomor_kamar, tanggal = _ambil_kamar_dan_tanggal(reservasi_kandidat)

        # Cek slot terhadap daftar reservasi sebelum kandidat ditambahkan
        slot_aman, pesan_tolak = _validasi_slot_f1(
            data_reservasi[:-1],
            nomor_kamar,
            tanggal,
            kuota_slot=KUOTA_SLOT,
        )
        if not slot_aman:
            data_reservasi.pop()
            print(pesan_tolak)
            return False

        reservasi_baru = deepcopy(reservasi_kandidat)
        _rekam_jika_berhasil(
            stack_undo=stack_undo,
            aksi="TAMBAH",
            data_sebelum=None,
            data_sesudah=reservasi_baru,
        )
        return True
    return False


def cek_kode_reservasi_ada(data_reservasi, kode):
    """Mengecek apakah kode reservasi sudah digunakan (case-insensitive)."""
    target = kode.strip().lower()
    for item in data_reservasi:
        kode_item = str(
            item.get("kode") or item.get("kode_reservasi") or ""
        ).strip().lower()
        if kode_item == target:
            return True
    return False


def tambah_reservasi_dari_waiting_list(
    data_reservasi,
    kode,
    nama_pemesan,
    jenis_reservasi,
    nomor_kamar,
    tanggal_reservasi,
    lama_menginap=1,
):
    """Fungsi inti untuk menaikkan pemesan waiting list menjadi reservasi 'Aktif' (Q4).
    Struktur field disamakan penuh dengan F1/F2.
    Tidak mencatat riwayat 'TAMBAH' dan tidak merekam ke stack_undo.
    """
    kode_bersih = kode.strip()
    if len(kode_bersih) < 3 or cek_kode_reservasi_ada(data_reservasi, kode_bersih):
        return None

    reservasi_baru = {
        "kode": kode_bersih,
        "nama_pemesan": nama_pemesan.strip(),
        "jenis_reservasi": jenis_reservasi.strip(),
        "tanggal_reservasi": tanggal_reservasi.strip(),
        "nomor_kamar": int(nomor_kamar),
        "lama_menginap": int(lama_menginap),
        "status": "Aktif",
    }
    data_reservasi.append(reservasi_baru)
    return reservasi_baru


def proses_update_status_reservasi(data_reservasi, data_riwayat=None, stack_undo=None):
    snapshot_awal = {
        item.get("kode"): deepcopy(item)
        for item in data_reservasi
        if item.get("kode") is not None
    }

    berhasil = update_status_reservasi(data_reservasi, data_riwayat)
    if not berhasil:
        return False

    for item in data_reservasi:
        kode = item.get("kode")
        sebelum = snapshot_awal.get(kode)
        if sebelum is not None and sebelum.get("status") != item.get("status"):
            _rekam_jika_berhasil(
                stack_undo=stack_undo,
                aksi="UBAH_STATUS",
                data_sebelum=sebelum,
                data_sesudah=deepcopy(item),
            )
            return True
    return False


def proses_hapus_reservasi(data_reservasi, data_riwayat=None, stack_undo=None):
    snapshot_awal = [deepcopy(item) for item in data_reservasi]

    terhapus = hapus_reservasi(data_reservasi)
    if not terhapus:
        return False

    kode_tersisa = {item.get("kode") for item in data_reservasi}
    for item in snapshot_awal:
        if item.get("kode") not in kode_tersisa:
            _rekam_jika_berhasil(
                stack_undo=stack_undo,
                aksi="HAPUS",
                data_sebelum=item,
                data_sesudah=None,
            )
            return True
    return False


def buat_stack_undo():
    return Stack()