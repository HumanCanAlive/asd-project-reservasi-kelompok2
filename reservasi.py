from copy import deepcopy

from features.hapus_reservasi import hapus_reservasi
from features.tambah_reservasi import tambah_reservasi
from features.update_reservasi import update_status_reservasi
from undo import Stack, rekam_undo


def _rekam_jika_berhasil(stack_undo, aksi, data_sebelum, data_sesudah):
    if stack_undo is None:
        return
    rekam_undo(stack_undo, aksi, data_sebelum, data_sesudah)


def proses_tambah_reservasi(data_reservasi, data_riwayat=None, stack_undo=None):
    jumlah_awal = len(data_reservasi)
    tambah_reservasi(data_reservasi, data_riwayat)

    if len(data_reservasi) > jumlah_awal:
        reservasi_baru = deepcopy(data_reservasi[-1])
        _rekam_jika_berhasil(
            stack_undo=stack_undo,
            aksi="TAMBAH",
            data_sebelum=None,
            data_sesudah=reservasi_baru,
        )
        return True
    return False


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