from copy import deepcopy

from features.hapus_reservasi import hapus_reservasi
from features.tambah_reservasi import tambah_reservasi
from features.update_reservasi import update_status_reservasi
from undo import Stack, rekam_undo

# Konstanta kuota maksimal reservasi Aktif/Selesai per slot (detail + tanggal)
KUOTA_SLOT = 1


def _sinkronkan_field_reservasi(reservasi):
    """Menjaga kompatibilitas kunci dictionary antar-modul (Tahap 1-4)."""
    if "kode" in reservasi and "kode_reservasi" not in reservasi:
        reservasi["kode_reservasi"] = reservasi["kode"]
    elif "kode_reservasi" in reservasi and "kode" not in reservasi:
        reservasi["kode"] = reservasi["kode_reservasi"]

    if "jenis_reservasi" in reservasi and "jenis" not in reservasi:
        reservasi["jenis"] = reservasi["jenis_reservasi"]
    elif "jenis" in reservasi and "jenis_reservasi" not in reservasi:
        reservasi["jenis_reservasi"] = reservasi["jenis"]

    if "tanggal_reservasi" in reservasi and "tanggal" not in reservasi:
        reservasi["tanggal"] = reservasi["tanggal_reservasi"]
    elif "tanggal" in reservasi and "tanggal_reservasi" not in reservasi:
        reservasi["tanggal_reservasi"] = reservasi["tanggal"]


def _ambil_detail_dan_tanggal(reservasi):
    """Mengambil nilai detail dan tanggal dari dictionary reservasi."""
    detail = str(
        reservasi.get("detail")
        or reservasi.get("detail_reservasi")
        or ""
    ).strip()
    tanggal = str(
        reservasi.get("tanggal_reservasi")
        or reservasi.get("tanggal")
        or ""
    ).strip()
    return detail, tanggal


def _validasi_slot_f1(daftar_reservasi_sebelum, detail, tanggal, kuota_slot=KUOTA_SLOT):
    """Memvalidasi ketersediaan slot untuk F1 (Fitur Q2).
    Mengembalikan tuple (tersedia: bool, pesan_penolakan: str).
    """
    from antrean import ada_waiting_list, hitung_slot_terisi

    terisi = hitung_slot_terisi(daftar_reservasi_sebelum, detail, tanggal)
    if terisi >= kuota_slot:
        return (
            False,
            f"Reservasi ditolak: Slot '{detail}' pada tanggal {tanggal} "
            f"sudah penuh (kuota {kuota_slot}). Silakan daftar melalui menu Waiting List.",
        )

    if ada_waiting_list(detail, tanggal):
        return (
            False,
            f"Reservasi ditolak: Slot '{detail}' pada tanggal {tanggal} "
            f"masih memiliki antrean waiting list. Silakan daftar melalui menu Waiting List.",
        )

    return True, ""


def _rekam_jika_berhasil(stack_undo, aksi, data_sebelum, data_sesudah):
    if stack_undo is None:
        return
    rekam_undo(stack_undo, aksi, data_sebelum, data_sesudah)


def proses_tambah_reservasi(data_reservasi, data_riwayat=None, stack_undo=None):
    """F1 Tambah Reservasi dengan validasi slot (Q2) sebelum pencatatan riwayat & undo."""
    jumlah_awal = len(data_reservasi)
    tambah_reservasi(data_reservasi, data_riwayat)

    if len(data_reservasi) > jumlah_awal:
        reservasi_kandidat = data_reservasi[-1]
        _sinkronkan_field_reservasi(reservasi_kandidat)
        detail, tanggal = _ambil_detail_dan_tanggal(reservasi_kandidat)

        # Cek slot terhadap daftar reservasi sebelum kandidat ditambahkan
        slot_aman, pesan_tolak = _validasi_slot_f1(
            data_reservasi[:-1],
            detail,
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
    detail,
    tanggal_reservasi,
):
    """Fungsi inti untuk menaikkan pemesan waiting list menjadi reservasi 'Aktif' (Q4).
    Tidak mencatat riwayat 'TAMBAH' dan tidak merekam ke stack_undo.
    """
    kode_bersih = kode.strip()
    if len(kode_bersih) < 3 or cek_kode_reservasi_ada(data_reservasi, kode_bersih):
        return None

    reservasi_baru = {
        "kode": kode_bersih,
        "kode_reservasi": kode_bersih,
        "nama_pemesan": nama_pemesan.strip(),
        "jenis_reservasi": jenis_reservasi.strip(),
        "jenis": jenis_reservasi.strip(),
        "detail": detail.strip(),
        "tanggal_reservasi": tanggal_reservasi.strip(),
        "tanggal": tanggal_reservasi.strip(),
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