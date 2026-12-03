"""Irisan 2 — penulis: arsipku dibuka zipfile dgn utuh."""
import io
import sys
import zipfile

sys.path.insert(0, ".")

from zipku import PenulisZip

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1


p = PenulisZip()
p.tambah("pertama.txt", b"isi pertama " * 100)
p.tambah("kedua.bin", bytes(range(256)) * 8, kompres=False)
p.tambah("dir/ketiga-ü.txt", "unicode jalan".encode())
p.tambah("nol.dat", b"")
data = p.bytes()

with zipfile.ZipFile(io.BytesIO(data)) as z:
    cek(z.namelist() == ["pertama.txt", "kedua.bin",
                         "dir/ketiga-ü.txt", "nol.dat"],
        "namelist wasit cocok")
    cek(z.read("pertama.txt") == b"isi pertama " * 100,
        "wasit membaca deflate-ku")
    cek(z.read("kedua.bin") == bytes(range(256)) * 8,
        "wasit membaca stored-ku")
    cek(z.read("dir/ketiga-ü.txt") == "unicode jalan".encode(),
        "wasit membaca nama UTF-8-ku")
    cek(z.read("nol.dat") == b"", "wasit membaca berkas kosong")
    cek(z.testzip() is None, "testzip wasit: semua CRC sah")

print(f"irisan 2: {lulus} cek lulus")
