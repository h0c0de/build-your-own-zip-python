# Rencana — Build 41: Arsip ZIP (baca + tulis)

Sumber: spesifikasi APPNOTE .ZIP (PKWARE) — struktur
local header / central directory / EOCD.
Wasit: `zipfile` bawaan Python — diferensial dua arah
(arsip wasit kubaca, arsipku dibaca wasit + `testzip`).
Kompresi memakai ulang kode DEFLATE build 23 yang
di-vendor apa adanya (bit/huffman/deflate/bungkus/pampat)
— pola yang sama dengan build 27 (PNG); CRC-32 dari
`bungkus.crc32` build 23 juga.

## Lingkup

- Pembaca: pindai EOCD dari ujung (komentar s.d. 64 KiB),
  central directory sebagai sumber kebenaran, local header
  untuk offset data. Metode 0 (stored) dan 8 (deflate).
  Entri ber-data-descriptor (bit 3) terbaca lewat ukuran
  di central directory.
- Penulis: local header + data + central directory +
  EOCD; metode stored/deflate dipilih per berkas; cap
  waktu format DOS; bendera UTF-8 (bit 11) untuk nama
  non-ASCII; tanpa data descriptor, tanpa komentar.
- Di luar lingkup (dinyatakan): ZIP64, enkripsi, multi-
  cakram, komentar arsip saat menulis.
- Verifikasi CRC-32 saat membaca: ketidakcocokan = galat.

## Irisan

- [x] Irisan 1 — pembaca: arsip buatan `zipfile` (stored,
      deflate, nama UTF-8, subdirektori, berkas kosong,
      komentar arsip) terbaca byte-exact.
- [x] Irisan 2 — penulis: arsipku dibuka `zipfile`
      (namelist, isi byte-exact, testzip lulus CRC).
- [x] Irisan 3 — pulang-pergi dua arah + ketahanan:
      arsipku -> kubaca; arsip wasit -> kutulis ulang ->
      wasit baca; CRC rusak / terpotong / bukan ZIP ditolak.
- [x] README + CATATAN lengkap. Total 21 cek (8+6+7), semua lulus.
- [x] Terbit di github.com/h0c0de/build-your-own-zip-python
