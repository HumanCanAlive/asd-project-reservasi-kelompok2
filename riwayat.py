from datetime import datetime

DAFTAR_AKSI_RIWAYAT = (
    "TAMBAH",
    "UBAH_STATUS",
    "HAPUS",
    "UNDO",
    "WAITING_NAIK",
)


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


DoublyLinkedList = LinkedList


def _format_aksi(data):
    """Mengembalikan label aksi, menampilkan 'UNDO (<aksi_dibatalkan>)' jika aksi UNDO."""
    if data.get("aksi") == "UNDO" and data.get("aksi_dibatalkan", "-") != "-":
        return f"UNDO ({data['aksi_dibatalkan']})"
    return data.get("aksi", "-")


def catat_riwayat(
    data_riwayat,
    aksi,
    kode_reservasi,
    nama_pemesan,
    nilai_lama,
    nilai_baru,
    aksi_dibatalkan="-",
):
    """Mencatat aktivitas reservasi (termasuk UNDO dan WAITING_NAIK) ke Doubly Linked List.
    Catatan lama tidak pernah diubah atau dihapus.
    """
    if data_riwayat.tail is not None:
        no_urut = data_riwayat.tail.data["no_urut"] + 1
    else:
        no_urut = 1

    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    data = {
        "no_urut": no_urut,
        "aksi": aksi,
        "aksi_dibatalkan": aksi_dibatalkan if aksi == "UNDO" else "-",
        "kode_reservasi": kode_reservasi,
        "nama_pemesan": nama_pemesan,
        "nilai_lama": nilai_lama,
        "nilai_baru": nilai_baru,
        "waktu": waktu,
    }

    data_riwayat.insert_akhir(data)
    return data


def catat_riwayat_waiting_naik(
    data_riwayat,
    kode_reservasi,
    nama_pemesan,
    no_waiting=None,
    detail="-",
    tanggal="-",
):
    """Helper khusus Q4 untuk mencatat aksi 'WAITING_NAIK' ke dalam riwayat."""
    info_waiting = f"Waiting #{no_waiting}" if no_waiting is not None else "Waiting List"
    nilai_lama = f"{info_waiting} ({detail}; {tanggal})"
    nilai_baru = f"Aktif ({detail}; {tanggal})"
    return catat_riwayat(
        data_riwayat,
        "WAITING_NAIK",
        kode_reservasi,
        nama_pemesan,
        nilai_lama,
        nilai_baru,
    )


def tampilkan_riwayat(data_riwayat, filter_aksi=None):
    """R2: Menampilkan seluruh riwayat reservasi dari Linked List
    secara berurutan (lama -> baru) beserta ringkasan hitungan aksi termasuk WAITING_NAIK.
    """
    if data_riwayat.is_empty():
        print("Belum ada riwayat reservasi.")
        return 0

    target_aksi = filter_aksi.strip().upper() if filter_aksi else None
    if target_aksi and target_aksi not in DAFTAR_AKSI_RIWAYAT:
        print(f"Error: Jenis aksi '{filter_aksi}' tidak valid.")
        return 0

    garis = "=" * 120
    judul = (
        f"=== RIWAYAT AKSI: {target_aksi} ==="
        if target_aksi
        else "=== SELURUH RIWAYAT ==="
    )
    print(f"\n{judul}")
    print(garis)
    print(
        f"{'No':<4}{'Waktu':<21}{'Aksi':<20}{'Kode':<10}"
        f"{'Nama Pemesan':<20}{'Nilai Lama':<22}{'Nilai Baru':<22}"
    )
    print(garis)

    jumlah = 0
    hitungan_aksi = {
        "TAMBAH": 0,
        "UBAH_STATUS": 0,
        "HAPUS": 0,
        "UNDO": 0,
        "WAITING_NAIK": 0,
    }

    current = data_riwayat.head
    while current is not None:
        data = current.data
        aksi_asli = data.get("aksi", "-")

        if target_aksi is None or aksi_asli == target_aksi:
            label_aksi = _format_aksi(data)
            print(
                f"{data['no_urut']:<4}"
                f"{data['waktu']:<21}"
                f"{label_aksi:<20}"
                f"{data['kode_reservasi']:<10}"
                f"{data['nama_pemesan']:<20}"
                f"{str(data['nilai_lama']):<22}"
                f"{str(data['nilai_baru']):<22}"
            )
            if aksi_asli in hitungan_aksi:
                hitungan_aksi[aksi_asli] += 1
            jumlah += 1

        current = current.next

    print(garis)
    if jumlah == 0 and target_aksi:
        print(f"Tidak ada riwayat dengan aksi '{target_aksi}'.")
    else:
        print(
            f"Ringkasan: TAMBAH {hitungan_aksi['TAMBAH']} | "
            f"UBAH_STATUS {hitungan_aksi['UBAH_STATUS']} | "
            f"HAPUS {hitungan_aksi['HAPUS']} | "
            f"UNDO {hitungan_aksi['UNDO']} | "
            f"WAITING_NAIK {hitungan_aksi['WAITING_NAIK']} | Total {jumlah}"
        )

    return jumlah


def cari_riwayat_reservasi(data_riwayat, filter_aksi=None):
    """R3: Menampilkan riwayat satu reservasi (exact match kode) atau berdasarkan filter aksi
    (termasuk UNDO dan WAITING_NAIK).
    """
    if data_riwayat.is_empty():
        print("Belum ada riwayat reservasi.")
        return

    if filter_aksi is not None:
        tampilkan_riwayat(data_riwayat, filter_aksi=filter_aksi)
        return

    kata_kunci = input(
        "Masukkan kode reservasi (atau aksi: TAMBAH/UBAH_STATUS/HAPUS/UNDO/WAITING_NAIK): "
    ).strip()
    if not kata_kunci:
        print("Error: Kode reservasi tidak boleh kosong.")
        return

    aksi_upper = kata_kunci.upper()
    mode_filter_aksi = aksi_upper in DAFTAR_AKSI_RIWAYAT

    current = data_riwayat.head
    ditemukan = 0

    garis = "=" * 120
    label_header = f"AKSI {aksi_upper}" if mode_filter_aksi else kata_kunci
    print(f"\n=== HASIL PENCARIAN RIWAYAT ({label_header}) ===")
    print(garis)
    print(
        f"{'No':<4}{'Waktu':<21}{'Aksi':<20}{'Kode':<10}"
        f"{'Nama Pemesan':<20}{'Nilai Lama':<22}{'Nilai Baru':<22}"
    )
    print(garis)

    while current is not None:
        riwayat = current.data
        cocok = (
            riwayat.get("aksi") == aksi_upper
            if mode_filter_aksi
            else riwayat["kode_reservasi"] == kata_kunci
        )
        if cocok:
            label_aksi = _format_aksi(riwayat)
            print(
                f"{riwayat['no_urut']:<4}"
                f"{riwayat['waktu']:<21}"
                f"{label_aksi:<20}"
                f"{riwayat['kode_reservasi']:<10}"
                f"{riwayat['nama_pemesan']:<20}"
                f"{str(riwayat['nilai_lama']):<22}"
                f"{str(riwayat['nilai_baru']):<22}"
            )
            ditemukan += 1

        current = current.next

    print(garis)
    if ditemukan == 0:
        if mode_filter_aksi:
            print(f"Tidak ada riwayat dengan aksi '{aksi_upper}'.")
        else:
            print(f"Tidak ada riwayat untuk reservasi dengan kode '{kata_kunci}'.")
    else:
        print(f"Total ditemukan: {ditemukan} riwayat.")


def tampilkan_riwayat_terbaru(data_riwayat, filter_aksi=None):
    """R4: Menampilkan N riwayat terbaru (baru -> lama)
    menggunakan pointer tail dan prev pada Doubly Linked List.
    Mendukung parameter opsional filter_aksi (misal 'WAITING_NAIK').
    """
    if data_riwayat.is_empty():
        print("Belum ada riwayat reservasi.")
        return 0

    target_aksi = filter_aksi.strip().upper() if filter_aksi else None
    if target_aksi and target_aksi not in DAFTAR_AKSI_RIWAYAT:
        print(f"Error: Jenis aksi '{filter_aksi}' tidak valid.")
        return 0

    try:
        n = int(input("Jumlah riwayat yang ingin ditampilkan (N): ").strip())
    except ValueError:
        print("Error: N harus berupa angka bulat lebih dari 0.")
        return 0

    if n <= 0:
        print("Error: N harus berupa angka bulat lebih dari 0.")
        return 0

    garis = "=" * 120
    suffix = f" [FILTER: {target_aksi}]" if target_aksi else ""
    print(f"\n=== {n} RIWAYAT RESERVASI TERBARU{suffix} ===")
    print(garis)
    print(
        f"{'No':<4}{'Waktu':<21}{'Aksi':<20}{'Kode':<10}"
        f"{'Nama Pemesan':<20}{'Nilai Lama':<22}{'Nilai Baru':<22}"
    )
    print(garis)

    jumlah = 0
    current = data_riwayat.tail

    while current is not None and jumlah < n:
        data = current.data
        if target_aksi is None or data.get("aksi") == target_aksi:
            label_aksi = _format_aksi(data)
            print(
                f"{data['no_urut']:<4}"
                f"{data['waktu']:<21}"
                f"{label_aksi:<20}"
                f"{data['kode_reservasi']:<10}"
                f"{data['nama_pemesan']:<20}"
                f"{str(data['nilai_lama']):<22}"
                f"{str(data['nilai_baru']):<22}"
            )
            jumlah += 1

        current = current.prev

    print(garis)
    print(f"Menampilkan {jumlah} riwayat terbaru.")

    return jumlah