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
  screenshot hasil HP v1.0.9 (kasus silang tak sempurna terbaca coretan).
- `tools/buat_ljk_sintetis.py` — membuat foto sintetis + kunci kebenaran; `tools/uji_web.js` — menguji mesin web.
- Uji Android: `app/src/test/.../OmrTest.kt` (3 foto sintetis di `app/src/test/resources`).

## LJK sekolah & aturan koreksi
- Dua tabel 25 baris × A–E (soal 1–25 kiri, 26–50 kanan), maks 50 soal. Tanpa penanda khusus, tanpa no. absen/paket di lembar;
  Nama/Kelas/Mapel tulisan tangan → nama diisi guru setelah scan.
- Huruf **disilang (X)** atau **dilingkari** = jawaban; silang tidak harus sempurna.
- Silang yang **dicoret garis mendatar** = batal. >1 jawaban = **GANDA** (salah, ditandai). Tanpa tanda = kosong.
- Tanda tipis = ragu (dipakai bila satu-satunya). Semua tanda terbaca dicoret = kosong tapi ditandai ragu.
- Kelas: X/XI/XII · TSM, TKR, DKV, MP, AK, BR · rombel 1–6 (mis. "XI AK 2"). Rekap & Excel per kelas.

## Mesin baca (ringkas)
Ambang adaptif → dua tabel (komponen berongga + garis RANSAC) → arah lembar dari tinta kop & nomor → garis kisi per tabel →
huruf cetak per kolom diabaikan → tinta tambahan = tanda.
Ambang: `tEmpty` 0,03 · `tMark` 0,055 · `tFull` 0,6 · `tStrike` 4,0 · `tSpan` 0,64.
Coretan butuh dua syarat: garis mendatar panjang relatif tebal goresan (`tStrike`) **dan** membentang hampir selebar tanda (`tSpan`).
Data acuan v1.0.10: coretan asli span 0,665–0,85; silang biasa span ≤0,62 bila strike ≥4 — margin sempit, tinjau dengan foto baru bila ada salah baca.

## Cara menguji
- Web: `python3 tools/buat_ljk_sintetis.py <seed> <putar> <perspektif> /tmp/cek/sN` (beberapa kali) lalu `node tools/uji_web.js /tmp/cek`.
- Android: `gradle :app:testDebugUnitTest` (di CI). Contoh guru `docs/contoh-ljk/ljk-terisi-contoh-guru.jpg` harus terbaca:
  1 C · 2 C · 3 D · 4 ganda · 5 kosong · 6 C.

## Riwayat
- v1.0.7 rilis Android pertama · v1.0.8 pindah ke LJK asli sekolah + rekap per kelas
- v1.0.9 web ikut format baru, copyright, web+APK satu rilis, Worker pengambil rilis
- v1.0.10 silang tak sempurna tidak lagi terbaca coretan (syarat `tSpan`)
