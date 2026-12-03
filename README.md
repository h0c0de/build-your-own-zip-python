# Build Your Own ZIP Archive (baca + tulis)

Pembaca dan penulis arsip ZIP dari nol dengan Python:
EOCD dipindai dari ujung, central directory sebagai
sumber kebenaran, metode stored + deflate, verifikasi
CRC-32 setiap bacaan. Kompresi memakai kode DEFLATE
build 23 seri ini yang di-vendor apa adanya.

Bagian dari seri *build-your-own-x* (build ke-41).

## Isi

- `zipku.py` — implementasinya: `ArsipZip` (pembaca) dan
  `PenulisZip` (penulis).
- `bit.py`, `huffman.py`, `deflate.py`, `bungkus.py`,
  `pampat.py` — mesin DEFLATE + CRC-32 warisan build 23,
  di-vendor utuh.
- `uji_irisan1.py` — pembaca vs arsip buatan `zipfile`.
- `uji_irisan2.py` — penulis dibuka `zipfile` + `testzip`.
- `uji_irisan3.py` — pulang-pergi dua arah, entri
  data-descriptor, penolakan berkas rusak.
- `CATATAN.md` — konsep inti dan temuan.
- `RENCANA.md` — rencana irisan dan pagar selesai.

## Bukti

- **21 cek, semua lulus** — diferensial dua arah melawan
  `zipfile`: arsip mereka kubaca byte-exact (termasuk
  entri streaming ber-data-descriptor), arsipku mereka
  baca byte-exact dengan CRC yang dinyatakan sah oleh
  `testzip`.

## Menjalankan uji

```bash
python3 uji_irisan1.py
python3 uji_irisan2.py
python3 uji_irisan3.py
```

## Contoh pakai

```python
from zipku import ArsipZip, PenulisZip

p = PenulisZip()
p.tambah("halo.txt", b"Halo, ZIP!" * 100)
p.tambah("mentah.bin", bytes(1000), kompres=False)
data = p.bytes()

arsip = ArsipZip(data)
assert arsip.baca("halo.txt") == b"Halo, ZIP!" * 100
```
