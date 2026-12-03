"""zipku — pembaca & penulis arsip ZIP dari nol.

Struktur ZIP dibaca dari belakang: End of Central
Directory (EOCD) di ujung berkas menunjuk central
directory, dan central directory — bukan local header —
adalah sumber kebenaran ukuran & CRC setiap entri.
Kompresi deflate dan CRC-32 memakai kode build 23
(di-vendor: pampat + bungkus).

Di luar lingkup: ZIP64, enkripsi, multi-cakram.
"""

import struct
from dataclasses import dataclass, field

from bungkus import crc32
from pampat import dekompres_mentah, kompres_mentah

_SIG_LOCAL = b"PK\x03\x04"
_SIG_TENGAH = b"PK\x01\x02"
_SIG_EOCD = b"PK\x05\x06"


class GalatZIP(Exception):
    pass


@dataclass
class Entri:
    nama: str
    metode: int
    crc: int
    ukuran_padat: int
    ukuran_asli: int
    waktu_dos: int
    tanggal_dos: int
    bendera: int
    offset_local: int
    ekstra_tengah: bytes = field(default=b"", repr=False)


def _urai_waktu(tanggal, waktu):
    return (((tanggal >> 9) & 0x7F) + 1980, (tanggal >> 5) & 0xF,
            tanggal & 0x1F, (waktu >> 11) & 0x1F,
            (waktu >> 5) & 0x3F, (waktu & 0x1F) * 2)


def _dos_dari_tuple(t):
    tahun, bulan, hari, jam, menit, detik = t
    tanggal = ((tahun - 1980) << 9) | (bulan << 5) | hari
    waktu = (jam << 11) | (menit << 5) | (detik // 2)
    return tanggal, waktu


class ArsipZip:
    """Pembaca: ArsipZip(bytes) -> .daftar() / .baca(nama)."""

    def __init__(self, data):
        self._data = data
        self.entri = self._baca_direktori()

    def _cari_eocd(self):
        data = self._data
        if len(data) < 22:
            raise GalatZIP("terlalu pendek untuk ZIP")
        awal = max(0, len(data) - 22 - 65535)
        pos = data.rfind(_SIG_EOCD, awal)
        if pos < 0 or pos + 22 > len(data):
            raise GalatZIP("EOCD tidak ditemukan")
        (disk, disk_cd, n_disk, n_total, ukuran_cd,
         offset_cd, panjang_komentar) = struct.unpack_from(
            "<HHHHIIH", data, pos + 4)
        if pos + 22 + panjang_komentar != len(data):
            raise GalatZIP("EOCD tidak di ujung berkas")
        if disk or disk_cd or n_disk != n_total:
            raise GalatZIP("multi-cakram tidak didukung")
        return offset_cd, n_total

    def _baca_direktori(self):
        offset, jumlah = self._cari_eocd()
        data = self._data
        hasil = []
        pos = offset
        for _ in range(jumlah):
            if data[pos:pos + 4] != _SIG_TENGAH:
                raise GalatZIP("central directory rusak")
            f = struct.unpack_from("<HHHHHHIIIHHHHHII",
                                   data, pos + 4)
            (bendera, metode, waktu, tanggal, crc, u_padat,
             u_asli, pn, pe, pk, disk_awal, _, _, offset_local
             ) = (f[2], f[3], f[4], f[5], f[6], f[7], f[8],
                  f[9], f[10], f[11], f[12], f[13], f[14],
                  f[15])
            nama_mentah = data[pos + 46:pos + 46 + pn]
            nama = nama_mentah.decode(
                "utf-8" if bendera & 0x800 else "cp437")
            hasil.append(Entri(
                nama=nama, metode=metode, crc=crc,
                ukuran_padat=u_padat, ukuran_asli=u_asli,
                waktu_dos=waktu, tanggal_dos=tanggal,
                bendera=bendera, offset_local=offset_local,
                ekstra_tengah=data[pos + 46 + pn:
                                   pos + 46 + pn + pe]))
            pos += 46 + pn + pe + pk
        self._peta = {e.nama: e for e in hasil}
        return hasil

    def daftar(self):
        return [e.nama for e in self.entri]

    def info(self, nama):
        return self._peta[nama]

    def baca(self, nama):
        e = self._peta[nama]
        data = self._data
        pos = e.offset_local
        if data[pos:pos + 4] != _SIG_LOCAL:
            raise GalatZIP(f"local header {nama} rusak")
        pn, pe = struct.unpack_from("<HH", data, pos + 26)
        awal = pos + 30 + pn + pe
        mentah = data[awal:awal + e.ukuran_padat]
        if len(mentah) != e.ukuran_padat:
            raise GalatZIP(f"data {nama} terpotong")
        if e.metode == 0:
            isi = mentah
        elif e.metode == 8:
            isi = dekompres_mentah(mentah)
        else:
            raise GalatZIP(
                f"metode {e.metode} tidak didukung ({nama})")
        if len(isi) != e.ukuran_asli:
            raise GalatZIP(f"ukuran {nama} tidak cocok")
        if crc32(isi) != e.crc:
            raise GalatZIP(f"CRC {nama} tidak cocok")
        return isi


class PenulisZip:
    """Penulis: .tambah(nama, data, ...) lalu .bytes()."""

    def __init__(self):
        self._entri = []

    def tambah(self, nama, data, kompres=True,
               waktu=(2024, 1, 1, 0, 0, 0)):
        self._entri.append((nama, bytes(data), kompres, waktu))
        return self

    def bytes(self):
        keluar = bytearray()
        tengah = bytearray()
        for nama, data, kompres, waktu in self._entri:
            nama_b = nama.encode("utf-8")
            bendera = 0x800 if any(b > 127 for b in nama_b) else 0
            crc = crc32(data)
            if kompres:
                padat = kompres_mentah(data)
                metode = 8
                if len(padat) >= len(data):
                    padat, metode = data, 0
            else:
                padat, metode = data, 0
            tanggal, jam = _dos_dari_tuple(waktu)
            offset = len(keluar)
            keluar += struct.pack(
                "<IHHHHHIIIHH", 0x04034B50, 20, bendera, metode,
                jam, tanggal, crc, len(padat), len(data),
                len(nama_b), 0)
            keluar += nama_b + padat
            tengah += struct.pack(
                "<IHHHHHHIIIHHHHHII", 0x02014B50, 20, 20,
                bendera, metode, jam, tanggal, crc,
                len(padat), len(data), len(nama_b), 0, 0, 0, 0,
                0, offset)
            tengah += nama_b
        offset_cd = len(keluar)
        keluar += tengah
        keluar += struct.pack(
            "<IHHHHIIH", 0x06054B50, 0, 0, len(self._entri),
            len(self._entri), len(tengah), offset_cd, 0)
        return bytes(keluar)
