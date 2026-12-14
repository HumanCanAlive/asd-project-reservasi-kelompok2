from datetime import datetime

class Node:
    def __init__(self, data):
        self.data = data
        self.next = None
        self.prev = None


class LinkedList:
    def __init__(self):
        self.head = None
        self.tail = None

    def insert_akhir(self, data):
        node_baru = Node(data)

        if self.head is None:
            self.head = node_baru
            self.tail = node_baru
            return

        node_baru.prev = self.tail
        self.tail.next = node_baru
        self.tail = node_baru

    def is_empty(self):
        return self.head is None

def catat_riwayat(
    data_riwayat,
    aksi,
    kode_reservasi,
    nama_pemesan,
    nilai_lama,
    nilai_baru,
    aksi_dibatalkan=None,
):

    no_urut = 1
    current = data_riwayat.head

    while current is not None:
        no_urut += 1
        current = current.next

    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    data = {
        "no_urut": no_urut,
        "aksi": aksi,
        "kode_reservasi": kode_reservasi,
        "nama_pemesan": nama_pemesan,
        "nilai_lama": nilai_lama,
        "nilai_baru": nilai_baru,
        "waktu": waktu,
    }
    if aksi_dibatalkan is not None:
        data["aksi_dibatalkan"] = aksi_dibatalkan

    data_riwayat.insert_akhir(data)

    return data


def _daftar_riwayat(data_riwayat):
    daftar = []
    current = data_riwayat.head
    while current is not None:
        daftar.append(current.data)
        current = current.next
    return daftar


def _label_aksi(item):
    aksi = item.get("aksi", "-")
    if aksi == "UNDO" and item.get("aksi_dibatalkan"):
        return f"UNDO ({item['aksi_dibatalkan']})"
    return aksi


def _cetak_item(item):
    print(
        f"{item.get('no_urut', '-')} | {_label_aksi(item)} | "
        f"{item.get('kode_reservasi', '-')} | {item.get('nama_pemesan', '-')} | "
        f"{item.get('nilai_lama', '-')} -> {item.get('nilai_baru', '-')} | "
        f"{item.get('waktu', '-')}"
    )


def tampilkan_riwayat(data_riwayat):
    daftar = _daftar_riwayat(data_riwayat)
    if not daftar:
        print("Belum ada riwayat aktivitas.")
        return

    print("\n=== SELURUH RIWAYAT ===")
    for item in daftar:
        _cetak_item(item)

    hitungan = {aksi: 0 for aksi in ("TAMBAH", "UBAH_STATUS", "HAPUS", "UNDO", "WAITING_NAIK")}
    for item in daftar:
        aksi = item.get("aksi")
        if aksi in hitungan:
            hitungan[aksi] += 1
    print(
        f"TAMBAH {hitungan['TAMBAH']} | UBAH_STATUS {hitungan['UBAH_STATUS']} | "
        f"HAPUS {hitungan['HAPUS']} | UNDO {hitungan['UNDO']} | Total {len(daftar)} "
        f"| WAITING_NAIK {hitungan['WAITING_NAIK']}"
    )


def cari_riwayat_reservasi(data_riwayat):
    kode_target = input("Masukkan kode reservasi: ").strip().lower()
    ditemukan = [
        item for item in _daftar_riwayat(data_riwayat)
        if str(item.get("kode_reservasi", "")).strip().lower() == kode_target
    ]
    print(f"\n=== RIWAYAT RESERVASI {kode_target.upper()} ===")
    for item in ditemukan:
        _cetak_item(item)
    print(f"Total ditemukan: {len(ditemukan)} riwayat.")


def tampilkan_riwayat_terbaru(data_riwayat):
    if data_riwayat.is_empty():
        print("Belum ada riwayat aktivitas.")
        return

    try:
        jumlah = int(input("Jumlah riwayat terbaru: ").strip())
        if jumlah <= 0:
            raise ValueError
    except ValueError:
        print("Jumlah harus berupa bilangan bulat positif (> 0).")
        return

    terbaru = []
    current = data_riwayat.tail
    while current is not None and len(terbaru) < jumlah:
        terbaru.append(current.data)
        current = current.prev

    print(f"\nMenampilkan {len(terbaru)} riwayat terbaru.")
    for item in terbaru:
        _cetak_item(item)