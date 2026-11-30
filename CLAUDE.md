# Koreksi LJK — panduan proyek

Aplikasi koreksi lembar jawaban (LJK) pilihan ganda A–E dari foto/scan untuk **SMK PGRI 2 Kota Jambi**.
Pemilik: Sugeng (guru TKR). Bahasa antarmuka & komunikasi: **Bahasa Indonesia**.

- **Web:** https://ljk.pak-eng.net · **APK terbaru:** https://ljk.pak-eng.net/unduh
- Web dan APK **selalu satu versi** (`v1.0.N`, nomor run GitHub Actions) dan menampilkan `© Pak-eng_v1.0.N`.
  Pembaruan web = pembaruan APK. Proyek ini **tidak** berhubungan dengan domain lain.

## Cara kerja sehari-hari
- Kerjakan perubahan, uji lokal, lalu push ke `main`. GitHub Actions (`.github/workflows/android.yml`) menguji mesin baca,
  membangun APK + web, lalu menerbitkan **satu Release** (`KoreksiLJK.apk`, `index.html`, `sw.js`, `manifest.webmanifest`, `icon.svg`).
- Worker Cloudflare `koreksi-ljk` (kode: `worker.js`) mengambil web & APK dari Release terbaru → **tidak perlu deploy Cloudflare**
  kecuali `worker.js` berubah (dipasang lewat dashboard Cloudflare akun pemilik; route `ljk.pak-eng.net/*` → `koreksi-ljk`,
  ada route lama `*pak-eng.net` → `portofolio-pak-eng` yang tidak boleh diubah).
- Aplikasi Android mengecek `/api/android/latest` saat dibuka dan menawarkan "Perbarui".
- Error build muncul sebagai anotasi di run Actions (terbaca lewat API publik GitHub tanpa login).
- Pedoman kerja pemilik (karpathy-guidelines): pikir dulu & sebut asumsi, sesederhana mungkin, ubah seperlunya saja,
  tetapkan kriteria berhasil lalu verifikasi.

## Struktur
- `app/` — Android (Kotlin + Jetpack Compose, minSdk 26, paket `net.pakeng.koreksiljk`).
  - `omr/Omr.kt` mesin baca · `data/` model, penyimpanan, Excel, scanner, updater · `ui/` layar.
  - `app/release.jks` kunci tanda tangan (alias `ljk`, sandi `koreksiljk`) — disimpan di repo atas persetujuan pemilik. Jangan diganti:
    tanpa kunci yang sama APK baru tidak bisa menimpa yang lama.
- `web/` — versi web satu halaman (PWA offline). `web/omr.js` adalah **port baris-per-baris** dari `Omr.kt`:
  **setiap perubahan mesin baca harus dilakukan di keduanya.** Build: `node web/build.js <versi>` → `web/dist/`.
- `worker.js` — Worker Cloudflare.
- `docs/contoh-ljk/` — scan LJK kosong (dasar pengukuran tata letak), contoh terisi dari guru (acuan aturan tanda),
  screenshot hasil HP v1.0.9 (kasus silang tak sempurna terbaca coretan), foto asli LJK Amri (XII TSM 1) + jawaban benarnya
  (`foto-amri-xii-tsm1.txt`, format sama dengan berkas kunci uji) dan screenshot hasil HP-nya, serta foto kunci jawaban
  (`foto-kunci-xii-teknik-sepeda-motor.*`: foto miring 90°, kertas melengkung — kasus baris tabel kanan bergeser).
- `tools/buat_ljk_sintetis.py` — membuat foto sintetis + kunci kebenaran; `tools/uji_web.js` — menguji mesin web.
- Uji Android: `app/src/test/.../OmrTest.kt` (5 foto sintetis di `app/src/test/resources`, 2 di antaranya kertas melengkung).
- Gambar tinjauan (`warp`) memakai kisi yang sama dengan pembacaan (`pageToPhoto`), jadi kotak berwarna di layar = kotak yang dibaca.

## LJK sekolah & aturan koreksi
- Dua tabel 25 baris × A–E (soal 1–25 kiri, 26–50 kanan), maks 50 soal. Tanpa penanda khusus, tanpa no. absen/paket di lembar;
  Nama/Kelas/Mapel tulisan tangan → nama diisi guru setelah scan.
- Huruf **disilang (X)** atau **dilingkari** = jawaban; silang tidak harus sempurna.
- Silang yang **dicoret garis mendatar** = batal. >1 jawaban = **GANDA** (salah, ditandai). Tanpa tanda = kosong.
- Tanda tipis = ragu (dipakai bila satu-satunya). Semua tanda terbaca dicoret = kosong tapi ditandai ragu.
- Kelas: X/XI/XII · TSM, TKR, DKV, MP, AK, BR · rombel 1–6 (mis. "XI AK 2"). Rekap & Excel per kelas.

## Mesin baca (ringkas)
Ambang adaptif → dua tabel (komponen berongga + garis RANSAC) → arah lembar dari tinta kop & nomor →
**peta tabel melengkung** (`TableMap`: homografi + pergeseran keempat tepi yang diukur pada 41 titik — titik tengah tepi
dicari sebagai garis terluar, lalu ditelusuri ke ujung dengan beberapa kemiringan; digabung dengan interpolasi Coons) →
garis kisi per tabel
(garis kolom: dicari di sekitar posisi seragam; garis baris: **ditelusuri berurutan dari atas**, tiap garis dicari dekat
garis sebelumnya + jarak baris, agar ikut bergeser pada kertas melengkung) →
huruf cetak per kolom diabaikan → tinta tambahan = tanda.
- Tinta tambahan = isi kotak − dasar kolom (kuartil bawah 13 baris terdekat, menyerap bayangan) − nilai terendah ke-2 di baris itu
  (menyerap garis tabel/bayangan yang melintasi seluruh baris).
- Ambang: `tEmpty` 0,03 · `tMark` 0,055 · `tFull` 0,6 · `tStrike` 6,0 · `tSpan` 0,7.
- Coretan butuh tiga syarat: tinta ≥ `tMark`, garis mendatar panjang relatif tebal goresan (`tStrike`), **dan** membentang hampir
  selebar tanda (`tSpan`). Sengaja ketat: lebih baik coretan terlewat (jadi GANDA, ditandai oranye) daripada silang sah hilang.
- Pengaturan tersimpan memakai kunci `th4` (Android) / `ljk-set4` (web); naikkan kuncinya bila default ambang diubah.
- Acuan: coretan contoh guru strike 7,7–12,7 / span 0,71–0,85. Coretan Afdal soal 41 (span 0,665) kini terbaca GANDA.

## Cara menguji
- Web: `python3 tools/buat_ljk_sintetis.py <seed> <putar> <perspektif> /tmp/cek/sN` (beberapa kali) lalu `node tools/uji_web.js /tmp/cek`.
- Android: `gradle :app:testDebugUnitTest` (di CI). Contoh guru `docs/contoh-ljk/ljk-terisi-contoh-guru.jpg` harus terbaca:
  1 C · 2 C · 3 ganda (sejak v1.0.14: coretan B pendek, span 0,61 < `tSpan`; dulu D) · 4 ganda · 5 kosong · 6 C.
  Foto Amri dan foto kunci harus 50/50 sesuai berkas `.txt`-nya.
- Kertas melengkung: `python3 tools/buat_ljk_sintetis.py <seed> <putar> <perspektif> <out> <lengkung 0,01–0,05> <potong_atas 0–0,15>`.

## Riwayat
- v1.0.7 rilis Android pertama · v1.0.8 pindah ke LJK asli sekolah + rekap per kelas
- v1.0.9 web ikut format baru, copyright, web+APK satu rilis, Worker pengambil rilis
- v1.0.10 silang tak sempurna tidak lagi terbaca coretan (syarat `tSpan`)
- v1.0.12 dasar per-baris & per-kolom lokal (bayangan/garis tabel tidak lagi jadi tanda "ragu"), syarat coretan diperketat.
  Foto Amri: 50/50 benar di resolusi 1300–2576 px, ragu turun dari 7–11 menjadi 1–6.
- v1.0.13 garis baris ditelusuri berurutan (kertas melengkung). Foto kunci: dari 9–12 salah (soal 33–46) menjadi 50/50.
- v1.0.14 tepi tabel melengkung diukur (TableMap) + gambar tinjauan memakai kisi pembacaan. 14 foto sintetis melengkung:
  dari 22 salah menjadi 3 (lengkung sangat ekstrem). Contoh guru soal 3 kini GANDA.
