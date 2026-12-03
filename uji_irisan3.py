"""Irisan 3 — pulang-pergi dua arah + ketahanan."""
import io
import sys
import zipfile

sys.path.insert(0, ".")

from zipku import ArsipZip, GalatZIP, PenulisZip

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1


def cek_galat(fungsi, pesan):
    global lulus
    try:
        fungsi()
    except GalatZIP:
        lulus += 1
        return
    raise AssertionError(f"tidak naik GalatZIP: {pesan}")


# Milikku -> kubaca sendiri
p = PenulisZip()
p.tambah("a.txt", b"alfa " * 50).tambah("b.bin", bytes(1000))
data = p.bytes()
cek(ArsipZip(data).baca("a.txt") == b"alfa " * 50,
    "pulang-pergi internal a.txt")
cek(ArsipZip(data).baca("b.bin") == bytes(1000),
    "pulang-pergi internal b.bin")

# Arsip wasit (ber-data-descriptor dari streaming) -> kubaca
buf = io.BytesIO()

class TanpaSeek(io.RawIOBase):
    def write(self, b):
        return buf.write(b)
    def seekable(self):
        return False

with zipfile.ZipFile(TanpaSeek(), "w",
                     zipfile.ZIP_DEFLATED) as z:
    z.writestr("mengalir.txt", b"ditulis mengalir " * 60)
data_w = buf.getvalue()
cek(ArsipZip(data_w).baca("mengalir.txt")
    == b"ditulis mengalir " * 60,
    "entri data-descriptor (bit 3) terbaca via central dir")

# Lalu kutulis ulang dan wasit membacanya
sumber = ArsipZip(data_w)
p2 = PenulisZip()
for nama in sumber.daftar():
    p2.tambah(nama, sumber.baca(nama))
with zipfile.ZipFile(io.BytesIO(p2.bytes())) as z:
    cek(z.read("mengalir.txt") == b"ditulis mengalir " * 60,
        "tulis ulang terbaca wasit")

# Ketahanan
cek_galat(lambda: ArsipZip(b"bukan zip sama sekali" * 5),
          "bukan ZIP ditolak")
cek_galat(lambda: ArsipZip(data[:len(data) // 2]),
          "terpotong ditolak")
rusak = bytearray(data)
pos = bytes(data).find(b"alfa")
rusak[pos] ^= 0xFF
cek_galat(lambda: ArsipZip(bytes(rusak)).baca("a.txt"),
          "satu byte isi rusak -> CRC menolak")

print(f"irisan 3: {lulus} cek lulus")
