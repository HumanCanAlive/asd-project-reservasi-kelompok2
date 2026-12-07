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
    aksi_dibatalkan="-"
):
    """
    Mencatat aktivitas reservasi (termasuk UNDO) ke dalam Doubly Linked List.
    Catatan lama tidak pernah diubah atau dihapus.
    """
    # Menentukan nomor urut berikutnya berdasarkan tail agar O(1) dan selalu naik
    if data_riwayat.tail is not None:
        no_urut = data_riwayat.tail.data["no_urut"] + 1
    else:
        no_urut = 1

    # Mengambil waktu pencatatan otomatis
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Membuat data riwayat dengan atribut baru aksi_dibatalkan
    data = {
        "no_urut": no_urut,
        "aksi": aksi,
        "aksi_dibatalkan": aksi_dibatalkan if aksi == "UNDO" else "-",
        "kode_reservasi": kode_reservasi,
        "nama_pemesan": nama_pemesan,
        "nilai_lama": nilai_lama,
        "nilai_baru": nilai_baru,
        "waktu": waktu
    }

    # Menambahkan data ke akhir Linked List
    data_riwayat.insert_akhir(data)

    return data


def tampilkan_riwayat(data_riwayat):
    """
    R2: Menampilkan seluruh riwayat reservasi dari Linked List
    secara berurutan (lama -> baru) beserta ringkasan hitungan UNDO.
    """
    if data_riwayat.is_empty():
        print("Belum ada riwayat reservasi.")
        return 0

    garis = "=" * 120
    print("\n=== SELURUH RIWAYAT ===")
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
        "UNDO": 0
    }

    current = data_riwayat.head
    while current is not None:
        data = current.data
        aksi_asli = data.get("aksi", "-")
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
    print(
        f"Ringkasan: TAMBAH {hitungan_aksi['TAMBAH']} | "
        f"UBAH_STATUS {hitungan_aksi['UBAH_STATUS']} | "
        f"HAPUS {hitungan_aksi['HAPUS']} | "
        f"UNDO {hitungan_aksi['UNDO']} | Total {jumlah}"
    )

    return jumlah


def cari_riwayat_reservasi(data_riwayat):
    """
    R3: Menampilkan riwayat satu reservasi (exact match kode),
    termasuk jejak UNDO yang terkait dengan kode tersebut.
    """
    if data_riwayat.is_empty():
        print("Belum ada riwayat reservasi.")
        return

    kode_dicari = input("Masukkan kode reservasi: ").strip()
    if not kode_dicari:
        print("Error: Kode reservasi tidak boleh kosong.")
        return

    current = data_riwayat.head
    ditemukan = 0

    garis = "=" * 120
    print(f"\n=== HASIL PENCARIAN RIWAYAT ({kode_dicari}) ===")
    print(garis)
    print(
        f"{'No':<4}{'Waktu':<21}{'Aksi':<20}{'Kode':<10}"
        f"{'Nama Pemesan':<20}{'Nilai Lama':<22}{'Nilai Baru':<22}"
    )
    print(garis)

    while current is not None:
        riwayat = current.data
        if riwayat["kode_reservasi"] == kode_dicari:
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
        print(f"Tidak ada riwayat untuk reservasi dengan kode '{kode_dicari}'.")
    else:
        print(f"Total ditemukan: {ditemukan} riwayat.")


def tampilkan_riwayat_terbaru(data_riwayat):
    """
    R4: Menampilkan N riwayat terbaru (baru -> lama)
    menggunakan pointer tail dan prev pada Doubly Linked List.
    """
    if data_riwayat.is_empty():
        print("Belum ada riwayat reservasi.")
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
    print(f"\n=== {n} RIWAYAT RESERVASI TERBARU ===")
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