# news-image-20261128 — paket final rev2-fix1 (uji coba skill staging v1.18)

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/oraybora-source/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/oraybora-source/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

## Entry

- **Bounty:** news-image-20261128 — "Sum up 28 November's world news in one image"
- **Tanggal kontes:** 28 November 2026
- **Isi:** 29 cerita dalam 13 kartu + 16 item daftar, 6 region
  (EUROPE 10, MIDDLE EAST 6, NORTH AMERICA 5, ASIA 4, OCEANIA 3,
  LATIN AMERICA 1), peta dunia 18 pin, strip angka, pita fakta 8/8,
  DATE CHECK 278 karakter / 4 baris.
- **Hero:** P29 Saudi — kartu hero #1 (gambar 478×135 px, rasio 3,541:1),
  bersama hero #2 Taiwan dan #3 Victoria (238×135 px).
- **Ukuran gambar:** 1024×1024 px, PNG.
- **Skill:** staging v1.18 — dibaca dari SALINAN BEKU
  `frozen-v118-perbaikan-T15/` (diff vs staging live kosong di awal dan
  akhir ronde; live tetap v1.17). NON-SUBMIT — paket ini hasil ronde
  perbaikan Tahap 8, bukan untuk submit tanpa Gas pemilik.

## Ronde perbaikan T-15 + T-12 (fix1) — perubahan vs paket-final-rev2

Paket ini menggantikan `paket-final-rev2/` (entry lama
`e9d48540e00e28bb29f24c35fe0ddf40ebc8536fe43b44b2909fbe5ce5666727`,
piksel-identik dengan sketsa fix3). Perbaikan berjalan atas Gas pemilik
29 Nov 2026 19:32 WIB, setelah kritik Tahap 8 (`kritik-L3-T8.md`,
sha `d6fa8b11…`) memberi verdict GAGAL dengan 1 temuan P0 (T-15).
Perubahan exact — lihat `handoff-perbaikan-T15-T12.md` di folder kerja
(`~/workspace/ni28-v118-uji/`):

| # | Klasifikasi | Perbaikan | Bukti |
|---|---|---|---|
| T-15 | P0 → TERTUTUP | Disc 5 (Paris, P17 Essential) digeser ke posisi bebas terdekat (176,45) lokal peta = (788,853) global + leader line 1px dari titik pin sebenarnya (196,53, 34,86) lokal ke tepi disc. Titik pin DATA tidak berubah (PINS + mproj identik 18/18). Disc 15 (London) TIDAK digeser. | Grid search 1px: 654 kandidat lolos; (176,45) dipilih — jarak pusat ke disc 15: 21,44px (butuh ≥17; celah tepi 7,44px); clearance glyph 5,00px ke label "Border" (butuh ≥3); clearance leader 3,52px (butuh ≥1,5); leader 15,90px. Mata + zoom 8x/12x: angka "5" DAN "15" keduanya terbaca utuh sebagai glif yang berdiri sendiri; pin 18/18 satu per satu. |
| T-12 | P1 → TERTUTUP | Chip TURUN 2px di layar (y+2) di 13/13 kartu: rect chip +2, teks chip +2. | Chip atas baru y311 (hero) / y529 / y707 (grid) vs batas kotak 60% y300 / y528,2 / y706,2 → 0px di zona aman 13/13; chip tidak bertabrakan dengan kicker di bawahnya (0 px merah di baris pemisah 13/13). |
| F4 | Suggestion → LOKASI DIKOREKSI | Lokasi celah lebar di footer dibetulkan: antara "each" dan "illustrated" (x711–724), BUKAN sesudah "fact." (celah di sana normal). String FOOTER TIDAK diubah. | Penyebab: kata "illustrated" diawali huruf tipis i+l+l (DejaVu Sans 9px); badan huruf penuh pertama ("u") baru di x723, sehingga celah antar-massa-tinta tampak ±12px. Celah advance sebenarnya = 1 spasi normal (2,9px; spasi advance 2,86px). Spasi ganda dalam string sesudah "fact." runtuh oleh `wrap()` (`split()`) dan tidak tampak di render (celah 2,8px = 1 spasi). |

Verifikasi gambar baru (`gambar-final-rev2-fix1.png`,
sha `65467da8a6db356ab2474c6cf9f1c2f8ef892d73f763781f625182866f68553a`):

- Render deterministik 2× (sha identik); 0 OVERFLOW.
- Pixel-diff vs gambar lama: 16.552 px total, 0 px di luar zona izin
  (rect peta 234 px + 13 rect chip); tidak ada perubahan lain.
- Empty Space Test: LOLOS, exit 0 (blok maks 14.880 px² ≤ 20.520 — sama
  seperti sebelumnya).
- Pin 18/18 angka terbaca utuh (mata + crop 8x, satu per satu):
  1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 22, 23, 25, 29.
- Hero Saudi tetap 478×135 = 3,541:1; margin bawah 13/13
  (9, 9, 9, 9, 11, 11, 10, 11, 11, 9, 11, 11, 9 — min 9px ≥ 8px);
  lantai P0-6 13/13 (headline 16, deck 11, daftar 11, kicker 11);
  teks terkunci tidak berubah (DATE CHECK 278/4, pita 8/8, strip 6/6,
  region 6/6, daftar 16/16, total 29, sumber double 0) — dibuktikan
  pixel-diff 0 di semua zona teks itu vs gambar lama yang sudah
  diverifikasi kritikus T8.

## Cara me-reproduksi entry.png

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`main.py` (stdlib-only, tanpa dependensi) menyalin aset yang dibundel
di paket (`assets/entry.png`) ke `entry.png` di direktori output
(`$MAKEFUN_OUTPUT_DIR`, default `/output` di wadah grader), lalu
memverifikasi sha256 hasil salinan. Mekanisme ini mengikuti pola
starter kit bounty ini (RULES.txt "Getting started" + `starter/main.ts`):
program penyalin deterministik; gambar final tidak di-render ulang
di langkah ini supaya piksel-identik dengan gambar fix1 yang
terverifikasi di atas. Menjalankan ulang menghasilkan byte yang
identik (sha sama).

## File paket

| File | Isi |
|---|---|
| `entry.png` | Gambar entry final fix1 (1024×1024) |
| `main.py` | Entrypoint reproduksi (Python stdlib-only) |
| `assets/entry.png` | Aset sumber yang disalin `main.py` (byte-identik dengan `entry.png`) |
| `LICENSE` | Lisensi MIT (`SPDX-License-Identifier: MIT`) |
| `README.md` | Dokumen ini |
| `dossier.json` | Metadata entry + verdict + utang tersisa |
| `SHA256SUMS` | sha256 semua file paket |

sha256 tiap file tercantum di `SHA256SUMS` dan `dossier.json`.

## Verdict Tahap 5 + Tahap 6 + Tahap 8

- **Tahap 5 (kritik L3): LOLOS** — 0 P0 terbuka; determinisme 2× identik;
  pixel-diff 0 px vs sketsa fix3; EST exit 0 (blok maks 14.880 px² ≤ 20.520).
- **Tahap 6 (QC visual L3): LOLOS** — 0 P0 di semua gerbang (5 Aturan Keras
  yang dapat diukur, NV-18.1–NV-18.4, lantai P0-6 13/13, uji baca 390px
  semua kelas ≥90%, pin 18/18 angka utuh di bawah standar pemilik 18:52 WIB).
- **Tahap 8 (kritik L3, final): GAGAL** — 1 P0 (T-15, pin 5 Paris tertutup
  pin 15 London; hanya 17/18 angka utuh). Semua gerbang lain LOLOS.
- **Ronde perbaikan fix1 (ini):** T-15 + T-12 TERTUTUP (bukti di atas);
  paket final baru + dossier dibuat ulang; kritik ulang Tahap 8 (buta)
  dari artefak baru masih menunggu koordinator — verdict Tahap 8 atas
  paket ini BELUM ada.
- `entry.png` di paket ini TIDAK LAGI piksel-identik dengan sketsa fix3
  (sha `65467da8a6db356ab2474c6cf9f1c2f8ef892d73f763781f625182866f68553a`
  vs sketsa `e9d48540…`); pixel-diff 16.552 px, seluruhnya di zona
  peta + chip yang diperintahkan.

## Utang terbuka (TIDAK diperbaiki di paket ini)

| # | Klasifikasi | Temuan | Catatan |
|---|---|---|---|
| transcripts_present | FAIL (check lokal) | Belum ada transcript bundle | Utang submit-time, bukan cacat paket |
| Aturan 5 | NOT VERIFIED | Beda bentuk vs entry berdiri — tidak dapat diverifikasi dari artefak ini (folder entry berdiri BLIND) | Titik audit Tahap 10 / L4 |
| F2 / O-1 | Suggestion | Badge #1 menutupi ~5 baris atas disc #6 (Asadabad); angka "6" utuh | Tetap; tidak disentuh ronde ini |
| F3 / O-2 | Suggestion | Font di bawah 11 px di luar slot gerbang P0-6: label kota peta 8 px, badan DATE CHECK 10 px (+ banner 10, chip 9, pita 9, footer 9) | Dicatat; bukan syarat lolos |
| F4 | Suggestion | Celah lebar di footer antara "each" dan "illustrated" (x711–724) — penyebab: huruf awal "illustrated" (i+l+l) tipis; BUKAN spasi ganda. String FOOTER tidak diubah. | Lokasi dikoreksi di ronde ini; bukan syarat lolos |
| T-13 / T-14 | Suggestion | T-13: halo tepi 4 pin; T-14: ambiguitas endpoint margin footer (saran kritikus Tahap 5) | Tetap Suggestion, tidak wajib, tidak disentuh ronde ini |

## Catatan

- Check lokal `makefun check` atas paket ini: lihat
  `handoff-perbaikan-T15-T12.md` di folder kerja
  (`~/workspace/ni28-v118-uji/`). `transcripts_present` diperkirakan
  gagal karena belum ada transcript bundle — itu bukan cacat paket.
- Handoff ronde perbaikan: `../handoff-perbaikan-T15-T12.md`.
- Handoff Tahap 7 (paket sebelumnya): `../handoff-L3-T7.md`.
