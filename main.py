#!/usr/bin/env python3
"""Entrypoint reproduksi entry news-image-20261128 (arah rev2, ronde
perbaikan T-15 + T-12 — fix1).

Mekanisme: program salin deterministik, stdlib-only, mengikuti pola
starter kit bounty ini (RULES.txt "Getting started" + starter/main.ts):
gambar final direproduksi byte-identik dengan menyalin aset yang
dibundel di paket (`assets/entry.png`) ke `entry.png` di direktori
output, lalu memverifikasi sha256 hasil salinan terhadap sha yang
diharapkan. Tidak ada rendering ulang dan tidak ada dependensi di
luar pustaka standar Python.

Entry fix1 (sha 65467da8…) TIDAK LAGI piksel-identik dengan sketsa fix3
(e9d48540…): ronde perbaikan T-15 (disc 5 Paris digeser ke (176,45)
lokal peta + leader line; titik pin data tidak berubah) dan T-12
(chip TURUN 2px di layar) mengubah piksel entry atas Gas pemilik
29 Nov 2026 19:32 WIB — lihat README.md + handoff-perbaikan-T15-T12.md
di folder kerja (`~/workspace/ni28-v118-uji/`).

Mekanisme: program salin deterministik, stdlib-only, mengikuti pola
starter kit bounty ini (RULES.txt "Getting started" + starter/main.ts):
gambar final direproduksi byte-identik dengan menyalin aset yang
dibundel di paket (`assets/entry.png`) ke `entry.png` di direktori
output, lalu memverifikasi sha256 hasil salinan terhadap sha yang
diharapkan. Tidak ada rendering ulang dan tidak ada dependensi di
luar pustaka standar Python.

Direktori output: $MAKEFUN_OUTPUT_DIR bila disetel, kalau tidak
`/output` (wadah grader). Di luar grader:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import sys

EXPECTED_SHA256 = "65467da8a6db356ab2474c6cf9f1c2f8ef892d73f763781f625182866f68553a"
ASSET_NAME = os.path.join("assets", "entry.png")
OUTPUT_NAME = "entry.png"
CHUNK = 65536


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(CHUNK)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, ASSET_NAME)
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    target = os.path.join(output_dir, OUTPUT_NAME)

    with open(source, "rb") as src, open(target, "wb") as dst:
        while True:
            block = src.read(CHUNK)
            if not block:
                break
            dst.write(block)

    result = sha256_file(target)
    print("wrote: %s" % target)
    print("sha256: %s" % result)
    if result != EXPECTED_SHA256:
        print("ERROR: sha256 tidak cocok dengan yang diharapkan", file=sys.stderr)
        return 1
    print("OK: byte-identik dengan entry.png (sha cocok)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
