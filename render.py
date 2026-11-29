#!/usr/bin/env python3
"""Renderer entry news-image-20261128 V1.
Menggambar entry.png (1024x1024) dari data cerita + menulis
manifest-verifikasi-V1.json dari koordinat yang sama dengan yang digambar.
Jalur aset: program entry (main.py) hanya menyalin entry.png ke /output.
Ditulis di sesi builder 2026-11-29; font sistem DejaVu/Liberation.
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

WORK = os.path.dirname(os.path.abspath(__file__))
NOTES = "/home/hatch/workspace/makefun/news-image-20261128-notes"
PACK = "/home/hatch/workspace/makefun-prompt-v12"

W, H = 1024, 1024
M = 20                      # margin luar
CW = W - 2 * M              # 984 lebar konten
PAPER = (247, 241, 227)     # kertas krem
INK = (26, 26, 26)
NAVY = (20, 38, 76)        # pita angka
RED = (179, 38, 30)        # aksen merah (tanggal, ketegangan, korban)
CARD = (255, 255, 255)
CARD_EDGE = (216, 205, 178)
GREY = (90, 90, 90)
MAP_BG = (239, 232, 210)   # laut peta
MAP_LAND = (217, 200, 158)
MAP_EDGE = (138, 123, 82)
MAP_GRID = (216, 205, 178)

REGION = {  # warna wilayah; dipakai di bar, nomor kartu, dan pin peta
    "EUROPE":       (31, 92, 139),
    "MIDDLE EAST":  (166, 58, 46),
    "ASIA":         (46, 107, 79),
    "ASIA-PACIFIC": (122, 92, 0),
    "AMERICAS":     (107, 74, 140),
    "OCEANIA":      (46, 125, 138),
    "AFRICA":       (154, 90, 18),
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
def F(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)

# --- data cerita (42; judul kartu kalimat penuh, daftar disingkat di batas kata) ---
# status: REPORTED = dibawa kawat hari itu; CLAIM = klaim satu pihak, dilabeli.
LEADS = [
 dict(n=1, place="KUNAR, AFGHANISTAN", region="ASIA", field="DISASTER", status="REPORTED",
      title="A blast at a school in Kunar kills 10, most of them children",
      dek="A mine-explosives depot blew up beside the school in Asadabad; 110 were hurt.",
      src="AP via NPR", scene="blast", baked="10", lon=70.6, lat=34.9),
 dict(n=2, place="MOSCOW", region="EUROPE", field="CONFLICT", status="CLAIM",
      title="Russia claims 1,246 drones downed, most over Moscow",
      dek="Ukraine says nine were killed in the overnight strikes; Moscow calls it a record wave.",
      src="Reuters", scene="drones", baked="1,246", lon=37.6, lat=55.8),
 dict(n=3, place="TAIWAN", region="ASIA-PACIFIC", field="POLITICS", status="REPORTED",
      title="Taiwan votes and the DPP keeps 10 of 22 mayoralties",
      dek="19.6 million voters chose local leaders; Taipei re-elects Chiang Wan-an.",
      src="Reuters · Al Jazeera · Nikkei", scene="ballot", baked="19.6M", lon=121.6, lat=25.0),
]
MIDS = [
 dict(n=4, place="MAGWAY, MYANMAR", region="ASIA-PACIFIC", field="CONFLICT", status="REPORTED",
      title="Airstrike on a village school in Magway kills at least 30",
      src="Reuters", scene="school_smoke", lon=95.0, lat=20.1),
 dict(n=5, place="RIYADH, SAUDI ARABIA", region="MIDDLE EAST", field="CONFLICT", status="REPORTED",
      title="Houthis strike Saudi Arabia; missile at Riyadh intercepted",
      src="Reuters", scene="missile", lon=46.7, lat=24.6),
 dict(n=6, place="GAZA CITY", region="MIDDLE EAST", field="CONFLICT", status="REPORTED",
      title="Israeli strike kills two MSF staff outside a Gaza clinic",
      src="MSF · Reuters", scene="clinic", lon=34.5, lat=31.5),
 dict(n=7, place="TIRANA, ALBANIA", region="EUROPE", field="POLITICS", status="REPORTED",
      title="Student protest turns violent on Independence Day",
      src="Reuters", scene="protest", lon=19.8, lat=41.3),
 dict(n=8, place="BRUSSELS", region="EUROPE", field="POLITICS", status="REPORTED",
      title="EU summit fails on budget; Ukraine loan delayed",
      src="AP · Xinhua", scene="euflag", lon=4.35, lat=50.85),
 dict(n=9, place="VICTORIA, AUSTRALIA", region="OCEANIA", field="POLITICS", status="REPORTED",
      title="Coalition ends 12 years of Labor rule in Victoria",
      src="ABC", scene="ballot_small", lon=145.0, lat=-37.8),
 dict(n=10, place="MONTEVIDEO", region="AMERICAS", field="SPORT", status="REPORTED",
      title="Palmeiras beat Estudiantes 1–0 to win the Libertadores",
      src="Reuters · FIFA", scene="football", lon=-56.2, lat=-34.9),
 dict(n=11, place="CALIFORNIA, USA", region="AMERICAS", field="DISASTER", status="REPORTED",
      title="M5.0 quake off Manhattan Beach felt by 16 million",
      src="USGS via AP", scene="quake", lon=-118.4, lat=33.9),
 dict(n=12, place="KAMCHATKA, RUSSIA", region="ASIA-PACIFIC", field="DISASTER", status="REPORTED",
      title="M6.7 quake strikes off Kamchatka",
      src="The Brief Daily", scene="volcano", lon=158.4, lat=53.2),
]
LIST = [  # (n, region, status, short title) — judul penuh di STORIES.md
 (13, "AFRICA", "REPORTED", "Sudan: drone strike kills 19 in Blue Nile"),
 (14, "AFRICA", "REPORTED", "Uganda begins Ebola mRNA vaccine trial"),
 (15, "AFRICA", "REPORTED", "South Sudan: 24+ civilians killed in Warrap"),
 (16, "AFRICA", "REPORTED", "Burundi bars Rwasa from 2027 election"),
 (17, "AFRICA", "REPORTED", "DRC summons Uganda envoy in Walikale row"),
 (18, "AMERICAS", "REPORTED", "Honduras bus plunges into ravine; 9 killed"),
 (19, "EUROPE", "REPORTED", "Migrant boat off Canary Islands: 14 dead"),
 (20, "EUROPE", "REPORTED", "Tanker capsizes off Ibiza with 7,000t diesel"),
 (21, "EUROPE", "REPORTED", "Germany passes record €556bn budget"),
 (22, "EUROPE", "REPORTED", "S&P cuts France outlook to negative"),
 (23, "AMERICAS", "REPORTED", "Mexico protests US DEA tip line"),
 (24, "AMERICAS", "REPORTED", "Zapatistas begin 'Tour for Life' march"),
 (25, "AMERICAS", "REPORTED", "Venezuela's $237.5bn public debt revealed"),
 (26, "AMERICAS", "REPORTED", "Brazil calls new US tariff plan unacceptable"),
 (27, "AMERICAS", "REPORTED", "Flávio Bolsonaro leaves Brazil for the US"),
 (28, "AMERICAS", "REPORTED", "UN rapporteur Albanese freed in Costa Rica"),
 (29, "AMERICAS", "REPORTED", "El Niño floods kill 34 in Ecuador"),
 (30, "AMERICAS", "REPORTED", "Macy's 100th parade goes ahead"),
 (31, "AMERICAS", "REPORTED", "US Air Force Cloud One platform hacked"),
 (32, "MIDDLE EAST", "CLAIM", "Iran 'used Starlink' vs US forces"),
 (33, "MIDDLE EAST", "REPORTED", "Armed group boards cargo ship off Yemen"),
 (34, "MIDDLE EAST", "REPORTED", "Iran urges Iraq to reject US trade meddling"),
 (35, "EUROPE", "REPORTED", "Court backs UK drilling near Falklands"),
 (36, "OCEANIA", "REPORTED", "M5.5 quake off New Zealand's North Island"),
 (37, "ASIA", "REPORTED", "Chiikawa film passes 3m tickets in Japan"),
 (38, "AMERICAS", "REPORTED", "Utah completes perfect 12–0 regular season"),
 (39, "ASIA", "REPORTED", "Mayweather exhibition in Bangkok called off"),
 (40, "AMERICAS", "REPORTED", "College Board hack exposes SAT users' data"),
 (41, "ASIA", "REPORTED", "Binance approved in principle for Bhutan hub"),
 (42, "ASIA", "REPORTED", "India moves to raise Lok Sabha seats to 850"),
]
NUMBERS = [  # (angka, label baris 1, label baris 2)
 ("1,246", "DRONES RUSSIA SAYS IT DOWNED", "RECORD WAVE OR RECORD CLAIM?"),
 ("10", "KILLED AT THE KUNAR SCHOOL", "HOW MANY WERE CHILDREN?"),
 ("30", "KILLED AT THE MYANMAR SCHOOL", "INCLUDING A BABY AND CHILDREN"),
 ("19.6M", "VOTERS IN TAIWAN", "WHO WON THE MAYORALTIES?"),
 ("12", "YEARS OF LABOR RULE", "IN VICTORIA — NOW ENDED"),
 ("$13.1BN", "BLACK FRIDAY ONLINE SALES", "REPORTED SATURDAY, NOT FRIDAY"),
]
UTC = [  # (jam UTC, peristiwa)
 ("00:00", "Taiwan polls open"),
 ("05:30", "Kunar blast · 10:00 AFT"),
 ("07:00", "Victoria polls close"),
 ("17:30", "California quake 09:30 PST"),
 ("20:00", "Libertadores kickoff"),
 ("22:06", "Palmeiras champions"),
]
DATECHECK = ("Not Saturday: United Fidelity Bank closed Fri 27 Nov · NZ final count Fri 27 Nov · "
             "Senegal AFCON title restored Tue 24 Nov · DR Congo Ebola passed 12,000 Thu 26 Nov · "
             "Mackenzie sentenced Fri 27 Nov · France entered recession Fri 27 Nov · Swift "
             "observatory re-entered 4 Nov · Spain votes Sun 29 Nov · Cygnus NG-25 launches "
             "Sun 29 Nov")
SOURCES = ("Sources: Reuters · AP · AFP · BBC · ABC · Al Jazeera · Nikkei · France24 · Times of "
           "India · Korea Times · FIFA · USGS · MSF · UKMTO · GFZ · Radio Generation · The Brief "
           "Daily")
SOURCES2 = ("wh.news · TrendMoney · Breitbart · Bangkok Post · VNN · Vocemundi · Press time "
            "23:59 UTC, 28 Nov 2026 · All 42 stories happened or were first reported "
            "on Saturday 28 November 2026.")

# --- helper ---
def lum(c):
    def f(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = f(c[0]), f(c[1]), f(c[2])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def contrast(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

def wrap(text, font, max_w):
    """Bungkus di batas kata; kembalikan daftar baris."""
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if font.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

def star(d, cx, cy, r_out, r_in, points=5, fill=None):
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / points - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill)

def burst(d, cx, cy, r, fill1, fill2):
    """Ledakan: bintang + lingkaran inti."""
    star(d, cx, cy, r, r * 0.45, 8, fill1)
    d.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45], fill=fill2)

def smoke(d, x, y, r, fill=(138, 138, 138)):
    d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=fill)
    d.ellipse([x - r * 0.6, y - r * 1.3, x + r * 0.8, y - r * 0.2], fill=fill)

def rounded_chip(d, box, fill, outline=None):
    d.rounded_rectangle(box, radius=4, fill=fill, outline=outline)

# --- adegan (tiap fungsi menggambar di kotak ilustrasi, kembalikan [(id, bbox)]) ---
def adegan_blast(d, box, baked, n):
    bx, by, bw, bh = box
    el = []
    d.rectangle([bx, by, bx + bw, by + bh], fill=(232, 217, 176))
    d.rectangle([bx, by + bh - 18, bx + bw, by + bh], fill=(201, 177, 132))
    el.append(("tanah", [bx + 2, by + bh - 18, bw - 4, 16]))
    d.rectangle([bx + 90, by + 30, bx + 230, by + bh - 18], fill=(245, 239, 224))
    d.polygon([(bx + 84, by + 30), (bx + 160, by + 12), (bx + 236, by + 30)], fill=(122, 74, 46))
    for wx in (100, 130, 180, 210):
        d.rectangle([bx + wx, by + 44, bx + wx + 12, by + 56], fill=(60, 60, 60))
    el.append(("sekolah", [bx + 84, by + 12, 152, bh - 30]))
    smoke(d, bx + 118, by + 16, 10)
    smoke(d, bx + 142, by + 13, 8)
    el.append(("asap", [bx + 104, by + 2, 52, 24]))
    burst(d, bx + 160, by + 24, 15, (232, 106, 28), (245, 197, 66))
    el.append(("ledakan", [bx + 144, by + 8, 32, 32]))
    chip_angka(d, box, baked)
    el.append(("angka", [bx + bw - 66, by + 4, 62, 22]))
    return el

def chip_angka(d, box, baked):
    bx, by, bw, bh = box
    f = F("DejaVuSans-Bold.ttf", 20 if len(baked) <= 2 else 16)
    d.rounded_rectangle([bx + bw - 66, by + 4, bx + bw - 4, by + 26], radius=4,
                        fill=(255, 255, 255), outline=RED)
    tw = f.getlength(baked)
    d.text((bx + bw - 35 - tw / 2, by + 5), baked, font=f, fill=RED)

def adegan_drones(d, box, baked, n):
    bx, by, bw, bh = box
    el = []
    d.rectangle([bx, by, bx + bw, by + bh], fill=(27, 42, 74))
    for (sx, sy, sw, sh) in ((0, 64, 60, 22), (60, 56, 50, 30), (110, 66, 70, 20),
                             (180, 58, 60, 28), (240, 64, 80, 22)):
        d.rectangle([bx + sx, by + sy, bx + sx + sw, by + bh], fill=(14, 24, 48))
    for (wx, wy) in ((10, 68), (30, 72), (75, 62), (95, 70), (130, 70), (150, 74),
                     (200, 64), (220, 70), (260, 68), (290, 72), (305, 70)):
        d.rectangle([bx + wx, by + wy, bx + wx + 3, by + wy + 3], fill=(245, 197, 66))
    el.append(("kota", [bx + 2, by + 56, bw - 4, bh - 58]))
    # Berkas sorot: garis-garis sinar tipis mengipas dari titik sumber di tanah.
    # (Segitiga padat — puncaknya di atas atau di bawah — terbaca piramida,
    # bukan cahaya; sinar garis terbaca sebagai berkas lampu pencari.)
    for bx0 in (60, 260):
        sx, sy = bx + bx0, by + bh - 20
        for tx in (bx0 - 40, bx0, bx0 + 40):
            d.line([(sx, sy), (bx + tx, by + 10)], fill=(232, 217, 138), width=2)
        d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(232, 217, 138))
    el.append(("sorot", [bx + 20, by + 10, 280, bh - 30]))
    for (dx, dy) in ((90, 22), (160, 14), (230, 26)):
        d.rectangle([bx + dx - 8, by + dy - 2, bx + dx + 8, by + dy + 3], fill=(200, 200, 200))
        d.line([bx + dx - 14, by + dy - 6, bx + dx + 14, by + dy - 6], fill=(200, 200, 200), width=2)
        d.line([bx + dx - 14, by + dy + 6, bx + dx + 14, by + dy + 6], fill=(200, 200, 200), width=2)
        d.ellipse([bx + dx - 2, by + dy - 2, bx + dx + 2, by + dy + 2], fill=RED)
    el.append(("drone", [bx + 72, by + 8, 172, 26]))
    burst(d, bx + 250, by + 18, 9, (232, 106, 28), (245, 197, 66))
    el.append(("ledakan", [bx + 240, by + 8, 20, 20]))
    chip_angka(d, box, baked)
    el.append(("angka", [bx + bw - 66, by + 4, 62, 22]))
    return el

def adegan_ballot(d, box, baked, n):
    bx, by, bw, bh = box
    el = []
    d.rectangle([bx, by, bx + bw, by + bh], fill=(220, 232, 240))
    for i, px in enumerate((20, 90, 160)):
        d.rectangle([bx + px, by + 16, bx + px + 60, by + bh - 6], fill=(74, 111, 165))
        d.rectangle([bx + px + 6, by + 22, bx + px + 54, by + bh - 12], fill=(245, 245, 245))
        d.line([bx + px + 30, by + 22, bx + px + 30, by + bh - 12], fill=(180, 180, 180), width=1)
    el.append(("bilik", [bx + 20, by + 16, 200, bh - 22]))
    d.rectangle([bx + 238, by + 34, bx + 306, by + bh - 6], fill=(179, 38, 30))
    d.rectangle([bx + 252, by + 34, bx + 292, by + 40], fill=(60, 60, 60))
    d.polygon([(bx + 262, by + 34), (bx + 272, by + 14), (bx + 282, by + 34)], fill=(255, 255, 255))
    d.line([bx + 266, by + 20, bx + 278, by + 20], fill=(120, 120, 120), width=1)
    el.append(("kotak-suara", [bx + 238, by + 14, 68, bh - 20]))
    chip_angka(d, box, baked)
    el.append(("angka", [bx + bw - 66, by + 4, 62, 22]))
    return el

def adegan_school_smoke(d, box):
    bx, by, bw, bh = box
    el = []
    d.rectangle([bx, by, bx + bw, by + bh], fill=(232, 217, 176))
    d.rectangle([bx + 6, by + 30, bx + 48, by + bh - 2], fill=(245, 239, 224))
    d.polygon([(bx + 4, by + 30), (bx + 27, by + 20), (bx + 50, by + 30)], fill=(122, 74, 46))
    d.rectangle([bx + 12, by + 38, bx + 18, by + 46], fill=(60, 60, 60))
    d.rectangle([bx + 34, by + 38, bx + 40, by + 46], fill=(60, 60, 60))
    el.append(("sekolah", [bx + 4, by + 20, 46, bh - 22]))
    smoke(d, bx + 20, by + 12, 7)
    smoke(d, bx + 34, by + 8, 6)
    el.append(("asap", [bx + 12, by + 2, 30, 16]))
    burst(d, bx + 42, by + 16, 7, (232, 106, 28), (245, 197, 66))
    el.append(("ledakan", [bx + 34, by + 8, 16, 16]))
    return el

def adegan_missile(d, box):
    bx, by, bw, bh = box
    el = []
    d.rectangle([bx, by, bx + bw, by + bh], fill=(232, 228, 216))
    d.line([bx + 10, by + 48, bx + 34, by + 16], fill=(90, 90, 90), width=5)
    d.polygon([(bx + 34, by + 16), (bx + 42, by + 8), (bx + 40, by + 20)], fill=(60, 60, 60))
    d.polygon([(bx + 10, by + 48), (bx + 4, by + 54), (bx + 14, by + 54)], fill=(232, 106, 28))
    el.append(("rudal", [bx + 4, by + 8, 38, 46]))
    burst(d, bx + 44, by + 12, 8, (232, 106, 28), (245, 197, 66))
    el.append(("ledakan", [bx + 36, by + 4, 16, 16]))
    d.rectangle([bx + 2, by + 52, bx + bw - 2, by + bh - 2], fill=(120, 120, 120))
    el.append(("kota", [bx + 2, by + 52, bw - 4, 6]))
    return el

def adegan_clinic(d, box):
    bx, by, bw, bh = box
    el = []
    d.rectangle([bx, by, bx + bw, by + bh], fill=(238, 238, 238))
    d.rectangle([bx + 6, by + 24, bx + 44, by + bh - 2], fill=(255, 255, 255))
    d.rectangle([bx + 6, by + 24, bx + 44, by + 30], fill=(200, 200, 200))
    d.rectangle([bx + 20, by + 8, bx + 30, by + 20], fill=(255, 255, 255), outline=RED, width=2)
    d.rectangle([bx + 23, by + 11, bx + 27, by + 17], fill=RED)
    d.rectangle([bx + 21, by + 13, bx + 29, by + 15], fill=RED)
    el.append(("klinik", [bx + 6, by + 8, 38, bh - 10]))
    for (rx, ry, rw) in ((34, 48, 10), (40, 52, 8), (30, 54, 8)):
        d.rectangle([bx + rx, by + ry, bx + rx + rw, by + ry + 5], fill=(150, 150, 150))
    el.append(("reruntuhan", [bx + 30, by + 48, 18, 10]))
    smoke(d, bx + 14, by + 14, 5, fill=(170, 170, 170))
    el.append(("debu", [bx + 8, by + 8, 14, 12]))
    return el

def adegan_protest(d, box):
    bx, by, bw, bh = box
    el = []
    d.rectangle([bx, by, bx + bw, by + bh], fill=(226, 226, 226))
    d.rectangle([bx + 4, by + 6, bx + bw - 4, by + 26], fill=(150, 150, 150))
    for wx in (10, 22, 34):
        d.rectangle([bx + wx, by + 12, bx + wx + 6, by + 20], fill=(90, 90, 90))
    el.append(("gedung", [bx + 4, by + 6, bw - 8, 20]))
    for (px, col) in ((8, (179, 38, 30)), (22, (31, 92, 139)), (36, (46, 107, 79))):
        d.line([bx + px + 5, by + 30, bx + px + 5, by + 48], fill=(60, 60, 60), width=2)
        d.rectangle([bx + px, by + 30, bx + px + 11, by + 40], fill=col)
    el.append(("spanduk", [bx + 8, by + 30, 39, 18]))
    d.arc([bx + 2, by + 44, bx + 30, by + 62], start=200, end=340, fill=(31, 92, 139), width=3)
    d.arc([bx + 20, by + 44, bx + 52, by + 62], start=200, end=340, fill=(31, 92, 139), width=3)
    el.append(("air", [bx + 2, by + 44, bw - 4, 14]))
    return el

def adegan_euflag(d, box):
    bx, by, bw, bh = box
    el = []
    d.rectangle([bx, by, bx + bw, by + bh], fill=(238, 238, 238))
    d.rectangle([bx + 6, by + 8, bx + 48, by + 38], fill=(31, 58, 110))
    for i in range(12):
        a = 2 * math.pi * i / 12 - math.pi / 2
        sx = bx + 27 + 10 * math.cos(a)
        sy = by + 23 + 10 * math.sin(a)
        star(d, sx, sy, 2.5, 1.1, 5, (245, 197, 66))
    el.append(("bendera", [bx + 6, by + 8, 42, 30]))
    d.rectangle([bx + 6, by + 44, bx + 48, by + bh - 2], fill=(180, 180, 180))
    for wx in (12, 24, 36):
        d.rectangle([bx + wx, by + 48, bx + wx + 5, by + 54], fill=(90, 90, 90))
    el.append(("gedung", [bx + 6, by + 44, 42, bh - 46]))
    return el

def adegan_ballot_small(d, box):
    bx, by, bw, bh = box
    el = []
    d.rectangle([bx, by, bx + bw, by + bh], fill=(220, 232, 240))
    d.ellipse([bx + 38, by + 4, bx + 50, by + 16], fill=(245, 197, 66))
    el.append(("matahari", [bx + 38, by + 4, 12, 12]))
    d.rectangle([bx + 6, by + 10, bx + 26, by + 44], fill=(74, 111, 165))
    d.rectangle([bx + 10, by + 14, bx + 22, by + 40], fill=(245, 245, 245))
    el.append(("bilik", [bx + 6, by + 10, 20, 34]))
    d.rectangle([bx + 28, by + 32, bx + 50, by + bh - 2], fill=(179, 38, 30))
    d.rectangle([bx + 33, by + 32, bx + 45, by + 36], fill=(60, 60, 60))
    d.polygon([(bx + 36, by + 32), (bx + 39, by + 24), (bx + 42, by + 32)], fill=(255, 255, 255))
    el.append(("kotak-suara", [bx + 28, by + 24, 22, bh - 26]))
    return el

def adegan_football(d, box):
    bx, by, bw, bh = box
    el = []
    d.rectangle([bx, by, bx + bw, by + bh], fill=(220, 232, 240))
    d.rectangle([bx + 2, by + 30, bx + bw - 2, by + bh - 2], fill=(62, 122, 62))
    el.append(("lapangan", [bx + 2, by + 30, bw - 4, bh - 32]))
    d.rectangle([bx + 8, by + 12, bx + 46, by + 34], outline=(255, 255, 255), width=2)
    for gx in (16, 24, 32, 40):
        d.line([bx + gx, by + 12, bx + gx, by + 34], fill=(255, 255, 255), width=1)
    d.line([bx + 8, by + 23, bx + 46, by + 23], fill=(255, 255, 255), width=1)
    el.append(("gawang", [bx + 8, by + 12, 38, 22]))
    d.ellipse([bx + 22, by + 40, bx + 34, by + 52], fill=(255, 255, 255), outline=(30, 30, 30))
    d.ellipse([bx + 26, by + 44, bx + 30, by + 48], fill=(30, 30, 30))
    el.append(("bola", [bx + 22, by + 40, 12, 12]))
    return el

def adegan_quake(d, box):
    bx, by, bw, bh = box
    el = []
    d.rectangle([bx, by, bx + bw, by + bh], fill=(238, 232, 216))
    pts = [(bx + 6, by + 8), (bx + 12, by + 4), (bx + 18, by + 10), (bx + 24, by + 5),
           (bx + 30, by + 9), (bx + 36, by + 4), (bx + 42, by + 9), (bx + 48, by + 5)]
    d.line(pts, fill=RED, width=2)
    el.append(("seismograf", [bx + 6, by + 4, 42, 6]))
    d.polygon([(bx + 8, by + 16), (bx + 20, by + 14), (bx + 22, by + 40), (bx + 10, by + 42)],
              fill=(150, 150, 150))
    d.polygon([(bx + 28, by + 18), (bx + 42, by + 14), (bx + 44, by + 40), (bx + 30, by + 42)],
              fill=(120, 120, 120))
    el.append(("gedung", [bx + 8, by + 14, 36, 28]))
    crack = [(bx + 2, by + 46), (bx + 12, by + 50), (bx + 20, by + 45), (bx + 30, by + 51),
             (bx + 40, by + 46), (bx + 52, by + 50)]
    d.line(crack, fill=(30, 30, 30), width=2)
    el.append(("retakan", [bx + 2, by + 45, 50, 6]))
    return el

def adegan_volcano(d, box):
    bx, by, bw, bh = box
    el = []
    d.rectangle([bx, by, bx + bw, by + bh], fill=(220, 232, 240))
    d.polygon([(bx + 6, by + bh - 2), (bx + 27, by + 20), (bx + 48, by + bh - 2)],
              fill=(110, 74, 58))
    d.polygon([(bx + 22, by + 26), (bx + 27, by + 20), (bx + 32, by + 26), (bx + 30, by + 30),
               (bx + 24, by + 30)], fill=(255, 255, 255))
    el.append(("gunung", [bx + 6, by + 20, 42, bh - 22]))
    smoke(d, bx + 24, by + 12, 7)
    smoke(d, bx + 32, by + 8, 6)
    el.append(("asap", [bx + 16, by + 2, 24, 16]))
    for wy in (52, 56):
        d.line([(bx + 2, by + wy), (bx + 12, by + wy - 3), (bx + 22, by + wy),
                (bx + 32, by + wy - 3), (bx + 42, by + wy), (bx + 52, by + wy - 3)],
               fill=(31, 92, 139), width=2)
    el.append(("ombak", [bx + 2, by + 49, 50, 8]))
    return el

SCENES = {"blast": adegan_blast, "drones": adegan_drones, "ballot": adegan_ballot,
          "school_smoke": adegan_school_smoke, "missile": adegan_missile,
          "clinic": adegan_clinic, "protest": adegan_protest, "euflag": adegan_euflag,
          "ballot_small": adegan_ballot_small, "football": adegan_football,
          "quake": adegan_quake, "volcano": adegan_volcano}

# --- layout ---
LON_MIN, LON_MAX, LAT_MIN, LAT_MAX = -170, 190, -60, 85
MAP_BOX = [M, 722, 400, 166]
# Poligon kasar tambahan: pulau/semenanjung yang belum ada di reference/daratan.json
# (Taiwan, Kamchatka) — dipakai untuk gambar peta DAN salinan kerja verifikasi
# SLUG-notes/daratan-news-image-20261128.json. Koordinat dari geografi standar:
# Taiwan ~lon 120–122, lat 22.6–25.3; Kamchatka ~lon 156–163, lat 51–60.5.
DARATAN_TAMBAHAN = [
    ("Taiwan (pulau)", [(120.0, 25.3), (120.9, 25.3), (121.9, 25.0), (121.9, 24.0),
                        (121.2, 23.0), (120.9, 22.6), (120.1, 22.7), (119.9, 23.6),
                        (120.0, 25.3)]),
    ("Kamchatka (semenanjung)", [(156.0, 51.0), (157.5, 51.5), (158.8, 52.5),
                                 (160.2, 54.0), (161.5, 56.0), (162.6, 58.0),
                                 (162.2, 60.2), (160.8, 59.8), (159.2, 58.2),
                                 (157.8, 56.2), (156.6, 54.2), (156.1, 52.2),
                                 (156.0, 51.0)]),
]

def project(lon, lat, box=MAP_BOX):
    x0, y0, w, h = box
    return (x0 + (lon - LON_MIN) / (LON_MAX - LON_MIN) * w,
            y0 + (LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * h)

def repulse(points, min_d=26, iters=300):
    """Tolak-menolak pin sampai jarak pusat >= min_d; klem di dalam kotak peta."""
    x0, y0, w, h = MAP_BOX
    pts = [[float(px), float(py)] for px, py in points]
    for _ in range(iters):
        moved = False
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx = pts[j][0] - pts[i][0]
                dy = pts[j][1] - pts[i][1]
                d = math.hypot(dx, dy)
                if d < 1e-6:
                    dx, dy, d = 0.7, 0.7, 1.0
                if d < min_d:
                    push = (min_d - d) / 2.0
                    ux, uy = dx / d, dy / d
                    pts[i][0] -= ux * push; pts[i][1] -= uy * push
                    pts[j][0] += ux * push; pts[j][1] += uy * push
                    moved = True
        for p in pts:
            p[0] = min(max(p[0], x0 + 8), x0 + w - 8)
            p[1] = min(max(p[1], y0 + 8), y0 + h - 8)
        if not moved:
            break
    return pts

def _leader_bbox(cx, cy, px, py):
    """Bbox garis penunjuk pin, atau None bila digeser <= 4 px (tanpa leader)."""
    if math.hypot(cx - px, cy - py) <= 4:
        return None
    lx0, ly0 = min(cx, int(px)) - 1, min(cy, int(py)) - 1
    lx1, ly1 = max(cx, int(px)) + 1, max(cy, int(py)) + 1
    return (lx0, ly0, lx1, ly1)

def _celah_bbox(a, b):
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b
    dx = max(bx0 - ax1, ax0 - bx1)
    dy = max(by0 - ay1, ay0 - by1)
    return max(dx, dy)

def pisahkan_leader(true_pts, int_pts, min_celah=12.0, min_jarak=26.5, iters=300):
    """Greedy deterministik: geser pusat pin 1 px sampai tiap pasang bbox leader
    berjarak >= min_celah DAN tiap pasang pusat pin berjarak >= min_jarak.
    Titik benar (proyeksi lon/lat) tidak digerakkan. Bila buntu, kembalikan apa
    adanya dan biarkan assert di bawah yang menangkapnya."""
    x0, y0, w, h = MAP_BOX
    pts = [list(p) for p in int_pts]

    def skor(q):
        s = 0.0
        boxes = [_leader_bbox(cx, cy, px, py)
                 for (cx, cy), (px, py) in zip(q, true_pts)]
        for i in range(len(q)):
            for j in range(i + 1, len(q)):
                if boxes[i] is not None and boxes[j] is not None:
                    s += max(0.0, min_celah - _celah_bbox(boxes[i], boxes[j]))
                d = math.hypot(q[i][0] - q[j][0], q[i][1] - q[j][1])
                s += 2.0 * max(0.0, min_jarak - d)
        return s

    langkah = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    cur = skor(pts)
    for _ in range(iters):
        if cur <= 0:
            break
        terbaik = None
        for i in range(len(pts)):
            for dx, dy in langkah:
                nx, ny = pts[i][0] + dx, pts[i][1] + dy
                if not (x0 + 8 <= nx <= x0 + w - 8 and y0 + 8 <= ny <= y0 + h - 8):
                    continue
                lama = pts[i]
                pts[i] = [nx, ny]
                s = skor(pts)
                pts[i] = lama
                if s < cur and (terbaik is None or s < terbaik[0]):
                    terbaik = (s, i, nx, ny)
        if terbaik is None:
            break
        cur, i, nx, ny = terbaik
        pts[i] = [nx, ny]
    return pts, cur

def draw_badge(d, box, status):
    x, y, w, h = box
    fill = RED if status == "CLAIM" else (60, 60, 60)
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=fill)
    f = F("DejaVuSans-Bold.ttf", 8 if w >= 60 else 7)
    tw = f.getlength(status)
    d.text((x + (w - tw) / 2, y + 2), status, font=f, fill=(255, 255, 255))

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    elemen, pin_list = [], []

    # --- kontras (dicetak; gagal bila ada yang < 4,5) ---
    for nama, c in REGION.items():
        r = contrast(c, (255, 255, 255))
        print(f"kontras {nama} vs putih: {r:.2f}")
        assert r >= 4.5, f"kontras {nama} {r:.2f} < 4,5"
    print(f"kontras merah vs kertas: {contrast(RED, PAPER):.2f}")
    print(f"kontras navy vs putih: {contrast(NAVY, (255,255,255)):.2f}")

    # --- masthead [20,12,984,104] ---
    y = 12
    f_top = F("DejaVuSans-Bold.ttf", 15)
    d.text((M, y + 2), "THE WORLD, CHECKED", font=f_top, fill=RED)
    f_press = F("DejaVuSans-Bold.ttf", 11)
    t_press = "PRESS TIME 23:59 UTC"
    d.text((M + CW - f_press.getlength(t_press), y + 4), t_press, font=f_press, fill=INK)
    f_date = F("DejaVuSerif-Bold.ttf", 52)
    date_txt = "SATURDAY 28 NOVEMBER 2026"
    date_w = f_date.getlength(date_txt)
    assert date_w <= CW, f"tanggal terlalu lebar: {date_w}"
    d.text((M, y + 22), date_txt, font=f_date, fill=INK)
    f_sub = F("DejaVuSans-Bold.ttf", 17)
    sub_txt = ("Two schools hit in one day · a record drone wave over Moscow · "
               "voters decide in Taiwan and Victoria")
    sub_w = f_sub.getlength(sub_txt)
    if sub_w > CW:
        f_sub = F("DejaVuSans-Bold.ttf", 16)
        sub_w = f_sub.getlength(sub_txt)
    assert sub_w <= CW, f"subjudul terlalu lebar: {sub_w}"
    d.text((M, y + 82), sub_txt, font=f_sub, fill=RED)
    elemen.append({"id": "masthead", "jenis": "masthead", "bbox": [M, y, CW, 104],
                   "teks": date_txt, "ukuran_font": 52, "lebar_terukur": round(date_w, 1)})

    # --- pita angka [20,128,984,74] ---
    y = 128
    d.rectangle([M, y, M + CW, y + 74], fill=NAVY)
    f_lab = F("DejaVuSans-Bold.ttf", 11)
    lab_txt = "THE DAY IN SIX NUMBERS — EACH ONE ASKS A QUESTION"
    d.text((M + 8, y + 5), lab_txt, font=f_lab, fill=(255, 255, 255))
    f_num = F("DejaVuSans-Bold.ttf", 30)
    f_nlab = F("DejaVuSans.ttf", 9)
    cell = CW // 6
    for i, (num, l1, l2) in enumerate(NUMBERS):
        cx = M + i * cell + cell // 2
        nw = f_num.getlength(num)
        d.text((cx - nw / 2, y + 20), num, font=f_num, fill=(255, 255, 255))
        for k, lt in enumerate((l1, l2)):
            lw = f_nlab.getlength(lt)
            d.text((cx - lw / 2, y + 52 + k * 11), lt, font=f_nlab, fill=(220, 224, 235))
    elemen.append({"id": "pita-angka", "jenis": "strip", "bbox": [M, y, CW, 74],
                   "teks": lab_txt, "ukuran_font": 11,
                   "lebar_terukur": round(f_lab.getlength(lab_txt), 1)})

    # --- bar wilayah [20,214,984,22] ---
    y = 214
    counts = {"AMERICAS": 14, "EUROPE": 8, "MIDDLE EAST": 5, "ASIA": 5,
              "AFRICA": 5, "ASIA-PACIFIC": 3, "OCEANIA": 2}
    f_chip = F("DejaVuSans-Bold.ttf", 12)
    chips = [(r, f"{r} {counts[r]}") for r in counts]
    widths = [f_chip.getlength(t) + 16 for _, t in chips]
    gap = (CW - sum(widths)) / (len(chips) - 1)
    x = M
    longest = ""
    for (r, t), wdt in zip(chips, widths):
        d.rounded_rectangle([x, y, x + wdt, y + 22], radius=4, fill=REGION[r])
        tw = f_chip.getlength(t)
        d.text((x + (wdt - tw) / 2, y + 4), t, font=f_chip, fill=(255, 255, 255))
        if len(t) > len(longest):
            longest = t
        x += wdt + gap
    elemen.append({"id": "bar-wilayah", "jenis": "strip", "bbox": [M, y, CW, 22],
                   "teks": longest, "ukuran_font": 12,
                   "lebar_terukur": round(f_chip.getlength(longest), 1)})

    # --- strip UTC [20,248,984,34] ---
    y = 248
    d.rectangle([M, y, M + CW, y + 34], fill=(235, 230, 215))
    d.rectangle([M, y, M + CW, y + 34], outline=CARD_EDGE)
    f_utc = F("DejaVuSans-Bold.ttf", 11)
    d.text((M + 8, y + 11), "THE DAY IN UTC", font=f_utc, fill=INK)
    f_time = F("DejaVuSans-Bold.ttf", 11)
    f_ev = F("DejaVuSans.ttf", 10)
    col_x, col_w = M + 132, (CW - 140) // 6
    longest_ev = ""
    for i, (t, ev) in enumerate(UTC):
        cx = col_x + i * col_w
        d.text((cx, y + 3), t, font=f_time, fill=RED)
        d.text((cx, y + 17), ev, font=f_ev, fill=INK)
        # Tiap label peristiwa harus berakhir sebelum kolom berikut dimulai.
        assert cx + f_ev.getlength(ev) <= cx + col_w - 4, f"strip UTC kolom {i} meluber"
        if len(t + " " + ev) > len(longest_ev):
            longest_ev = t + " " + ev
    elemen.append({"id": "strip-utc", "jenis": "strip", "bbox": [M, y, CW, 34],
                   "teks": longest_ev, "ukuran_font": 11,
                   "lebar_terukur": round(f_time.getlength(longest_ev), 1)})

    # --- kartu lead [y=294, h=188] ---
    y = 294
    f_kick = F("DejaVuSans-Bold.ttf", 11)
    f_head = F("DejaVuSans-Bold.ttf", 16)
    f_dek = F("DejaVuSans.ttf", 11)
    f_src = F("DejaVuSans.ttf", 9)
    for i, s in enumerate(LEADS):
        cx = M + i * (320 + 12)
        d.rectangle([cx, y, cx + 320, y + 188], fill=CARD, outline=CARD_EDGE)
        ill = [cx, y, 320, 86]
        fn = SCENES[s["scene"]]
        adegan = fn(d, ill, s["baked"], s["n"])
        kick = f"{s['n']} · {s['place']} — {s['region']} · {s['field']}"
        assert f_kick.getlength(kick) <= 304, f"kicker lead {s['n']} terlalu lebar"
        d.text((cx + 8, y + 94), kick, font=f_kick, fill=REGION[s["region"]])
        hl = wrap(s["title"], f_head, 304)
        assert len(hl) <= 2, f"judul lead {s['n']} jadi {len(hl)} baris: {hl}"
        for k, ln in enumerate(hl):
            d.text((cx + 8, y + 108 + k * 18), ln, font=f_head, fill=INK)
        dl = wrap(s["dek"], f_dek, 304)
        assert len(dl) <= 2, f"dek lead {s['n']} jadi {len(dl)} baris"
        for k, ln in enumerate(dl):
            d.text((cx + 8, y + 148 + k * 12), ln, font=f_dek, fill=INK)
        src_txt = "Source: " + s["src"]
        d.text((cx + 8, y + 174), src_txt, font=f_src, fill=GREY)
        draw_badge(d, [cx + 320 - 6 - 64, y + 6, 64, 14], s["status"])
        teks_full = kick + " | " + s["title"] + " | " + s["dek"] + " | " + src_txt
        lebar_max = max(f_kick.getlength(kick),
                        max(f_head.getlength(ln) for ln in hl),
                        max(f_dek.getlength(ln) for ln in dl),
                        f_src.getlength(src_txt))
        elemen.append({"id": f"kartu-{s['n']}", "jenis": "kartu", "jenis_kartu": "lead",
                       "bbox": [cx, y, 320, 188], "ilustrasi_bbox": ill,
                       "elemen_adegan": [{"id": f"adegan-{s['n']}-{aid}", "bbox": ab}
                                         for aid, ab in adegan]})
        elemen.append({"id": f"teks-{s['n']}", "jenis": "teks", "induk": f"kartu-{s['n']}",
                       "bbox": [cx + 8, y + 94, 304, 88], "teks": teks_full,
                       "ukuran_font": 16, "lebar_terukur": round(lebar_max, 1)})
        elemen.append({"id": f"badge-{s['n']}", "jenis": "badge", "kartu": f"kartu-{s['n']}",
                       "induk": f"kartu-{s['n']}",
                       "bbox": [cx + 320 - 6 - 64, y + 6, 64, 14],
                       "teks": s["status"], "ukuran_font": 8,
                       "lebar_terukur": round(F("DejaVuSans-Bold.ttf", 8).getlength(s["status"]), 1)})

    # --- kartu menengah [y=494, h=204: 3 baris x 60 + gap 12] ---
    y0 = 494
    f_kick2 = F("DejaVuSans-Bold.ttf", 9)
    f_tit = F("DejaVuSans-Bold.ttf", 11)
    f_src2 = F("DejaVuSans.ttf", 8)
    for r in range(3):
        for c in range(3):
            s = MIDS[r * 3 + c]
            cx = M + c * (320 + 12)
            cy = y0 + r * (60 + 12)
            d.rectangle([cx, cy, cx + 320, cy + 60], fill=CARD, outline=CARD_EDGE)
            ill = [cx, cy, 54, 60]
            adegan = SCENES[s["scene"]](d, ill)
            kick = f"{s['n']} · {s['place']} · {s['field']}"
            kw = f_kick2.getlength(kick)
            if kw > 186:
                f_kick2b = F("DejaVuSans-Bold.ttf", 8)
                kick_w = f_kick2b.getlength(kick)
                assert kick_w <= 186, f"kicker mid {s['n']} terlalu lebar: {kick_w}"
                d.text((cx + 62, cy + 4), kick, font=f_kick2b, fill=REGION[s["region"]])
                kick_font, kick_w = f_kick2b, kick_w
            else:
                d.text((cx + 62, cy + 4), kick, font=f_kick2, fill=REGION[s["region"]])
                kick_font, kick_w = f_kick2, kw
            tl = wrap(s["title"], f_tit, 186)
            assert len(tl) <= 2, f"judul mid {s['n']} jadi {len(tl)} baris: {tl}"
            for k, ln in enumerate(tl):
                d.text((cx + 62, cy + 17 + k * 13), ln, font=f_tit, fill=INK)
            src_txt = "Source: " + s["src"]
            d.text((cx + 62, cy + 46), src_txt, font=f_src2, fill=GREY)
            draw_badge(d, [cx + 320 - 5 - 50, cy + 4, 50, 12], s["status"])
            teks_full = kick + " | " + s["title"] + " | " + src_txt
            lebar_max = max(kick_w,
                            max(f_tit.getlength(ln) for ln in tl),
                            f_src2.getlength(src_txt))
            elemen.append({"id": f"kartu-{s['n']}", "jenis": "kartu", "jenis_kartu": "grid",
                           "bbox": [cx, cy, 320, 60], "ilustrasi_bbox": ill,
                           "elemen_adegan": [{"id": f"adegan-{s['n']}-{aid}", "bbox": ab}
                                             for aid, ab in adegan]})
            elemen.append({"id": f"teks-{s['n']}", "jenis": "teks", "induk": f"kartu-{s['n']}",
                           "bbox": [cx + 62, cy + 4, 186, 52], "teks": teks_full,
                           "ukuran_font": 11, "lebar_terukur": round(lebar_max, 1)})
            elemen.append({"id": f"badge-{s['n']}", "jenis": "badge", "kartu": f"kartu-{s['n']}",
                           "induk": f"kartu-{s['n']}",
                           "bbox": [cx + 320 - 5 - 50, cy + 4, 50, 12],
                           "teks": s["status"], "ukuran_font": 7,
                           "lebar_terukur": round(F("DejaVuSans-Bold.ttf", 7).getlength(s["status"]), 1)})

    # --- zona bawah [y=710, h=210] ---
    y = 710
    # peta
    f_map = F("DejaVuSans-Bold.ttf", 11)
    d.text((M, y), "WHERE IT HAPPENED — PINS 1–12", font=f_map, fill=INK)
    mx, my, mw, mh = MAP_BOX
    d.rectangle([mx, my, mx + mw, my + mh], fill=MAP_BG)
    for lon in range(-150, 181, 30):
        px, _ = project(lon, 85)
        d.line([(px, my), (px, my + mh)], fill=MAP_GRID, width=1)
    for lat in (-60, -30, 0, 30, 60):
        _, py = project(-170, lat)
        d.line([(mx, py), (mx + mw, py)], fill=MAP_GRID, width=1)
    daratan = json.load(open(os.path.join(PACK, "reference", "daratan.json")))
    for b in daratan["benua"]:
        poly = [project(lon, lat) for lon, lat in b["poligon"]]
        # Klem ke kotak peta: poligon pack punya titik di luar rentang proyeksi
        # (mis. Antarktika lat -78, lon -180) yang meluber ke caption peta.
        poly = [(min(max(px, mx), mx + mw), min(max(py, my), my + mh)) for px, py in poly]
        d.polygon(poly, fill=MAP_LAND, outline=MAP_EDGE)
    for nama, poligon in DARATAN_TAMBAHAN:
        poly = [project(lon, lat) for lon, lat in poligon]
        poly = [(min(max(px, mx), mx + mw), min(max(py, my), my + mh)) for px, py in poly]
        d.polygon(poly, fill=MAP_LAND, outline=MAP_EDGE)
    d.rectangle([mx, my, mx + mw, my + mh], outline=(120, 110, 80))
    elemen.append({"id": "peta", "jenis": "peta", "bbox": [M, y, 400, 178]})
    # pin + leader
    cards = LEADS + MIDS
    true_pts = [project(s["lon"], s["lat"]) for s in cards]
    final_pts = repulse(true_pts, min_d=30.0)
    int_pts = [(int(round(fx)), int(round(fy))) for fx, fy in final_pts]
    int_pts, sisa = pisahkan_leader(true_pts, int_pts)
    print(f"pisah leader: skor sisa {sisa:.2f} (0 = semua celah leader >= 12 px)")
    assert sisa <= 0, "pisah leader buntu: masih ada celah leader < 12 px"
    # Gambar + manifest memakai pusat hasil repair (bukan float repulsi).
    final_pts = [(float(x), float(y)) for x, y in int_pts]
    mind = min(math.hypot(int_pts[i][0] - int_pts[j][0], int_pts[i][1] - int_pts[j][1])
               for i in range(len(int_pts)) for j in range(i + 1, len(int_pts)))
    print(f"jarak pin minimum setelah repulsi: {mind:.2f} px (ambang 26)")
    assert mind >= 26, "repulsi pin gagal mencapai 26 px"
    f_pin = F("DejaVuSans-Bold.ttf", 9)
    for s, (px, py), (fx, fy) in zip(cards, true_pts, final_pts):
        cx, cy = int(round(fx)), int(round(fy))
        digeser = round(math.hypot(cx - px, cy - py), 2)
        if digeser > 4:
            d.line([(cx, cy), (px, py)], fill=(60, 60, 60), width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(60, 60, 60))
            lx0, ly0 = min(cx, int(px)) - 1, min(cy, int(py)) - 1
            lx1, ly1 = max(cx, int(px)) + 1, max(cy, int(py)) + 1
            elemen.append({"id": f"leader-pin-{s['n']}", "jenis": "label",
                           "induk": "peta",
                           "bbox": [lx0, ly0, lx1 - lx0, ly1 - ly0]})
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=REGION[s["region"]],
                  outline=(30, 30, 30))
        num = str(s["n"])
        nw = f_pin.getlength(num)
        d.text((cx - nw / 2, cy - 5), num, font=f_pin, fill=(255, 255, 255))
        pin_list.append({"id": f"pin-{s['n']}", "bbox": [cx - 7, cy - 7, 14, 14],
                         "diameter": 14, "lon": s["lon"], "lat": s["lat"],
                         "titik_proyeksi_px": [round(px, 2), round(py, 2)],
                         "digeser_px": digeser})
    # caption peta
    f_cap = F("DejaVuSans.ttf", 9)
    cap1 = "Pins 1–12 mark the card stories."
    cap2 = "List stories 13–42 share their numbers; see the list."
    d.text((M, 900), cap1, font=f_cap, fill=INK)
    d.text((M, 911), cap2, font=f_cap, fill=INK)
    elemen.append({"id": "caption-peta", "jenis": "caption", "bbox": [M, 900, 400, 20],
                   "teks": cap2, "ukuran_font": 9,
                   "lebar_terukur": round(max(f_cap.getlength(cap1), f_cap.getlength(cap2)), 1)})
    # daftar [432,710,572,210]
    lx = 432
    f_list_t = F("DejaVuSans-Bold.ttf", 11)
    d.text((lx, y), "ALSO ON SATURDAY — 30 MORE STORIES", font=f_list_t, fill=INK)
    f_leg = F("DejaVuSans.ttf", 9)
    leg = "REPORTED = carried by the day's wires · CLAIM = one side's account, labelled as such"
    d.text((lx, y + 15), leg, font=f_leg, fill=GREY)
    f_row = F("DejaVuSans.ttf", 11)
    f_rowb = F("DejaVuSans-Bold.ttf", 11)
    f_claim = F("DejaVuSans-Bold.ttf", 9)
    rows_y, pitch = 738, 12
    longest_row = ""
    for idx, (n, region, status, short) in enumerate(LIST):
        col = idx // 15
        row = idx % 15
        rx = lx + col * 286
        ry = rows_y + row * pitch
        num = str(n)
        d.text((rx, ry), num, font=f_rowb, fill=REGION[region])
        tx = rx + f_rowb.getlength(num) + 4
        tw = f_row.getlength(short)
        assert tw <= 260, f"judul daftar {n} terlalu lebar: {tw}"
        d.text((tx, ry), short, font=f_row, fill=INK)
        if status == "CLAIM":
            claim_w = f_claim.getlength("· CLAIM")
            assert tx + tw + 4 + claim_w <= lx + 572, f"baris daftar {n} + CLAIM meluber"
            d.text((tx + tw + 4, ry + 1), "· CLAIM", font=f_claim, fill=RED)
        row_txt = num + " " + short
        if len(row_txt) > len(longest_row):
            longest_row = row_txt
    elemen.append({"id": "daftar", "jenis": "daftar", "bbox": [lx, y, 572, 210],
                   "teks": longest_row, "ukuran_font": 11,
                   "lebar_terukur": round(f_row.getlength(longest_row), 1)})

    # --- DATE CHECK [20,932,984,46] ---
    y = 932
    d.rectangle([M, y, M + CW, y + 46], fill=(253, 243, 214), outline=RED)
    f_dc = F("DejaVuSans-Bold.ttf", 11)
    d.text((M + 8, y + 5), "DATE CHECK — LEFT OUT, AND WHY", font=f_dc, fill=RED)
    f_dct = F("DejaVuSans.ttf", 9)
    dc_lines = wrap(DATECHECK, f_dct, CW - 16)
    print(f"DATE CHECK: {len(dc_lines)} baris")
    assert len(dc_lines) <= 2, f"DATE CHECK jadi {len(dc_lines)} baris"
    for k, ln in enumerate(dc_lines):
        d.text((M + 8, y + 19 + k * 11), ln, font=f_dct, fill=INK)
    elemen.append({"id": "kotak-datecheck", "jenis": "datecheck", "bbox": [M, y, CW, 46],
                   "teks": dc_lines[0] if dc_lines else "", "ukuran_font": 9,
                   "lebar_terukur": round(max(f_dct.getlength(ln) for ln in dc_lines), 1)})

    # --- sumber [20,990,984,22] ---
    y = 990
    f_s = F("DejaVuSans.ttf", 9)
    assert f_s.getlength(SOURCES) <= CW, "baris sumber 1 terlalu lebar"
    assert f_s.getlength(SOURCES2) <= CW, "baris sumber 2 terlalu lebar"
    d.text((M, y), SOURCES, font=f_s, fill=GREY)
    d.text((M, y + 11), SOURCES2, font=f_s, fill=GREY)
    elemen.append({"id": "sumber", "jenis": "teks", "bbox": [M, y, CW, 22],
                   "teks": SOURCES + " | " + SOURCES2, "ukuran_font": 9,
                   "lebar_terukur": round(max(f_s.getlength(SOURCES),
                                              f_s.getlength(SOURCES2)), 1)})

    manifest = {
        "gambar": {"file": "entry.png", "lebar": W, "tinggi": H},
        "jenis_artefak": "news-image",
        "elemen": elemen,
        "pin": pin_list,
        "peta": {"proyeksi": "linier", "map_box": MAP_BOX,
                 "lon_min": LON_MIN, "lon_max": LON_MAX,
                 "lat_min": LAT_MIN, "lat_max": LAT_MAX},
        "irisan_diizinkan": [],
        "area": {"atas": [0, 0, 1024, 341], "tengah": [0, 341, 1024, 341],
                 "bawah": [0, 682, 1024, 342], "peta": [M, 710, 400, 178],
                 "daftar": [432, 710, 572, 210]},
    }
    out_png = os.path.join(WORK, "entry.png")
    img.save(out_png, "PNG")
    with open(os.path.join(NOTES, "manifest-verifikasi-V1.json"), "w") as fh:
        json.dump(manifest, fh, indent=1, ensure_ascii=False)
    print("tersimpan:", out_png, os.path.getsize(out_png), "byte")
    print("elemen:", len(elemen), "pin:", len(pin_list))

if __name__ == "__main__":
    main()
