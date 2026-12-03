# Catatan — Build 41: Arsip ZIP (baca + tulis)

## Konsep inti

- ZIP adalah format yang dibaca dari belakang: EOCD di
  ujung berkas (ditemukan dengan memindai mundur sampai
  64 KiB komentar) menunjuk central directory, dan
  central directory-lah sumber kebenaran — local header
  di depan setiap berkas hanya dipakai untuk melompat ke
  datanya.
- Karena itu entri yang ditulis mengalir (streaming, tanpa
  seek) boleh mengosongkan ukuran & CRC di local header
  dan menyusul lewat data descriptor: pembaca yang percaya
  central directory tetap membacanya dengan benar, dan
  irisan 3 membuktikannya dengan penulisan non-seekable
  sungguhan dari `zipfile`.
- CRC-32 dan deflate mentah bukan ditulis ulang: keduanya
  warisan build 23 yang di-vendor utuh, persis pola build
  27 (PNG). Seri ini mulai memanen komposisinya sendiri.

## Temuan

- Nama berkas adalah byte, bukan teks: bendera bit 11
  menentukan dekodenya (UTF-8 vs CP437 warisan DOS).
  Penulis memasang bendera itu hanya saat nama benar-benar
  non-ASCII; wasit membaca nama "dir/ketiga-ü.txt" dengan
  benar dari arsipku.
- Penulis memilih stored secara otomatis bila deflate
  justru membesarkan berkas (data acak/terenkripsi) —
  perilaku yang sama dengan penulis ZIP umumnya.
- Dua kegagalan uji selama pembangunan keduanya bug uji,
  bukan bug implementasi: indeks struct central directory
  yang bergeser satu (tertangkap hitungan unpack) dan
  arsip contoh yang ditambah ke salinan BytesIO yang salah
  sehingga entri terakhir tak pernah tertulis. Keduanya
  dicatat karena polanya berulang di seri ini: wasit dan
  teks sumber selalu menang atas asumsi.
- Waktu DOS itu kasar: detik disimpan dibagi dua (resolusi
  2 detik) dan tahun mulai 1980 — cap waktu ZIP tidak
  pernah lebih teliti dari itu.

## Hasil uji

- Irisan 1: 8 cek — arsip `zipfile` (deflate + stored,
  nama UTF-8, subdirektori, berkas kosong, komentar
  arsip) terbaca byte-exact.
- Irisan 2: 6 cek — arsipku dibuka `zipfile`: namelist,
  isi byte-exact, `testzip` menyatakan semua CRC sah.
- Irisan 3: 7 cek — pulang-pergi internal; entri
  data-descriptor dari penulisan non-seekable terbaca;
  tulis-ulang lintas arah; bukan-ZIP, terpotong, dan
  CRC rusak semuanya ditolak.

Total: **21 cek, semua lulus.**
