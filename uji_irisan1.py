"""Irisan 1 — pembaca: arsip buatan zipfile terbaca exact."""
import io
import sys
import zipfile

sys.path.insert(0, ".")

from zipku import ArsipZip

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1


ISI = {
    "halo.txt": "Halo, ZIP!\n".encode() * 30,
    "kosong.bin": b"",
    "dir/nested/data.bin": bytes(range(256)) * 20,
    "teks-ünïcode-✓.txt": "nama berkas non-ASCII".encode(),
    "acak.bin": bytes((i * 37 + 11) % 256 for i in range(5000)),
}

buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for nama, isi in ISI.items():
        z.writestr(nama, isi)
with zipfile.ZipFile(buf, "a", zipfile.ZIP_STORED) as z:
    z.writestr("tersimpan.txt", b"tanpa kompresi " * 40)
    z.comment = b"komentar arsip uji"

data = buf.getvalue()
arsip = ArsipZip(data)
cek(arsip.daftar() == list(ISI) + ["tersimpan.txt"],
    "daftar nama cocok urutannya")
for nama, isi in ISI.items():
    cek(arsip.baca(nama) == isi, f"isi exact: {nama}")
cek(arsip.baca("tersimpan.txt") == b"tanpa kompresi " * 40,
    "entri stored terbaca")
info = arsip.info("halo.txt")
cek(info.metode == 8 and info.ukuran_asli == len(ISI["halo.txt"]),
    "info central directory masuk akal")

print(f"irisan 1: {lulus} cek lulus")
