import os
import math
import random
from PIL import Image, ImageDraw
import render_story as R

OUTPUT = "revers01_juicero.mp4"
TOTAL = 79.6
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets") + "/"

FIXES = [("wifi,", "Wi-Fi,"), ("internet,", "Internet,"), ("connecté.", "connectée."), ("capsule,", "capsules…"),
         ("idée\u202f?", "idée :"), ("dit-il\u202f?", "dit-il."), ("Résultat,", "Résultat :"),
         ("sort,", "sort."), ("prix", "Prix :")]

W, H = R.W, R.H
GREEN = (120, 220, 90)


# ------------------------------------------------------------------ dessins vectoriels
def machine_img(scale=1.0, door_glow=0.0):
    S = 2
    w, h = int(380 * S), int(520 * S)
    im = Image.new("RGBA", (w, h + 60 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # ombre
    d.ellipse((30 * S, h - 10 * S, w - 30 * S, h + 40 * S), fill=(0, 0, 0, 110))
    d.rounded_rectangle((0, 0, w, h), radius=70 * S, fill=(244, 244, 246, 255))
    d.rounded_rectangle((10 * S, 10 * S, w - 10 * S, 120 * S), radius=60 * S, fill=(255, 255, 255, 255))
    # porte
    d.rounded_rectangle((55 * S, 150 * S, w - 55 * S, h - 90 * S), radius=40 * S, fill=(36, 40, 48, 255))
    if door_glow > 0:
        d.rounded_rectangle((70 * S, 165 * S, w - 70 * S, h - 105 * S), radius=30 * S,
                            fill=(90, 200, 80, int(160 * door_glow)))
    d.rounded_rectangle((w / 2 - 50 * S, h - 70 * S, w / 2 + 50 * S, h - 50 * S), radius=10 * S, fill=(200, 200, 205, 255))
    d.ellipse((w / 2 - 9 * S, 60 * S, w / 2 + 9 * S, 78 * S), fill=(80, 210, 120, 255))
    out = im.resize((max(1, int(w / S * scale)), max(1, int((h + 60 * S) / S * scale))), Image.LANCZOS)
    return out


def pouch_img(squeeze=0.0, scale=1.0, seed=3):
    S = 2
    w0, h0 = 300, 380
    w = int(w0 * (1 - 0.45 * squeeze))
    h = int(h0 * (1 + 0.08 * squeeze))
    im = Image.new("RGBA", (w0 * S, int(h0 * 1.1) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0 = (w0 - w) / 2 * S
    d.rounded_rectangle((x0, 0, x0 + w * S, h * S), radius=50 * S, fill=(235, 245, 235, 90),
                        outline=(255, 255, 255, 200), width=5 * S)
    d.rounded_rectangle((x0 + 18 * S, 60 * S, x0 + w * S - 18 * S, h * S - 18 * S), radius=36 * S, fill=(96, 170, 60, 235))
    rnd = random.Random(seed)
    for _ in range(26):
        bx = x0 + rnd.uniform(30, w - 30) * S
        by = rnd.uniform(80, h - 40) * S
        r = rnd.uniform(6, 15) * S
        col = rnd.choice([(150, 210, 90), (240, 160, 60), (220, 80, 70), (70, 130, 50)])
        d.ellipse((bx - r, by - r, bx + r, by + r), fill=col + (255,))
    # bec verseur
    d.rectangle((w0 * S / 2 - 16 * S, h * S - 4 * S, w0 * S / 2 + 16 * S, h * S + 26 * S), fill=(255, 255, 255, 230))
    out = im.resize((int(w0 * scale), int(h0 * 1.1 * scale)), Image.LANCZOS)
    return out


def qr_img(size=220, seed=5):
    rnd = random.Random(seed)
    n = 21
    cell = size // n
    im = Image.new("RGBA", (cell * n + 24, cell * n + 24), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    for i in range(n):
        for j in range(n):
            fixed = (i < 7 and j < 7) or (i < 7 and j >= n - 7) or (i >= n - 7 and j < 7)
            if fixed:
                ii, jj = i % (n - 7) if i >= n - 7 else i, j % (n - 7) if j >= n - 7 else j
                ring = max(abs(ii - 3), abs(jj - 3))
                on = ring in (0, 1, 3)
            else:
                on = rnd.random() < 0.48
            if on:
                d.rectangle((12 + j * cell, 12 + i * cell, 12 + (j + 1) * cell - 1, 12 + (i + 1) * cell - 1),
                            fill=(15, 15, 20, 255))
    return im


def wifi_img(size=200, crossed=False):
    S = 2
    im = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size * S / 2
    base = size * S * 0.78
    for k, r in enumerate((0.62, 0.42, 0.22)):
        rr = r * size * S
        d.arc((c - rr, base - rr, c + rr, base + rr), 225, 315, fill=(255, 255, 255, 255), width=int(0.08 * size * S))
    d.ellipse((c - 0.07 * size * S, base - 0.07 * size * S, c + 0.07 * size * S, base + 0.07 * size * S),
              fill=(255, 255, 255, 255))
    if crossed:
        d.line((0.15 * size * S, 0.15 * size * S, 0.85 * size * S, 0.85 * size * S), fill=R.RED + (255,),
               width=int(0.09 * size * S))
    return im.resize((size, size), Image.LANCZOS)


def hand_img(flip=False, scale=1.0):
    S = 2
    w, h = 220, 300
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    skin, shade = (233, 182, 140, 255), (205, 150, 110, 255)
    d.rounded_rectangle((60 * S, 30 * S, 200 * S, 270 * S), radius=60 * S, fill=skin)  # paume
    for k in range(4):  # doigts repliés (côté pouce vers le sachet)
        y = 50 * S + k * 52 * S
        d.rounded_rectangle((10 * S, y, 110 * S, y + 46 * S), radius=23 * S, fill=skin, outline=shade, width=3 * S)
    d.rounded_rectangle((150 * S, 230 * S, 210 * S, 300 * S), radius=20 * S, fill=(40, 60, 110, 255))  # manche
    out = im.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    return out.transpose(Image.FLIP_LEFT_RIGHT) if flip else out


def glass(canvas, cx, by, level):
    d = ImageDraw.Draw(canvas)
    w, h = 170, 210
    d.polygon([(cx - w / 2, by - h), (cx + w / 2, by - h), (cx + w / 2 - 18, by), (cx - w / 2 + 18, by)],
              fill=(255, 255, 255, 40), outline=(255, 255, 255, 200))
    if level > 0:
        lh = h * 0.85 * level
        k = 18 * (lh / h)
        d.polygon([(cx - w / 2 + 18 - k + 4, by - lh), (cx + w / 2 - 18 + k - 4, by - lh), (cx + w / 2 - 22, by - 4),
                   (cx - w / 2 + 22, by - 4)], fill=(110, 200, 70, 230))


def pop(canvas, im, cx, cy, t0, t, out_t=None):
    dt = t - t0
    if dt < 0 or (out_t is not None and t > out_t + 0.25):
        return
    p = R.ease_out_back(dt / 0.4)
    fade = 1 - (R.clamp((t - out_t) / 0.25) if out_t is not None else 0)
    if p <= 0.02 or fade <= 0:
        return
    s = im.resize((max(1, int(im.width * p)), max(1, int(im.height * p))), Image.BILINEAR)
    if fade < 1:
        s.putalpha(s.split()[3].point(lambda a: int(a * fade)))
    canvas.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))


_MACH = machine_img(1.0)
_MACH_G = machine_img(1.0, door_glow=1.0)
_QR = qr_img()
_WIFI = wifi_img()
_WIFI_X = wifi_img(crossed=True)
_HAND_L = hand_img(False, 1.0)
_HAND_R = hand_img(True, 1.0)

def person_card(name, role, scale=1.0):
    """Carte « personnage » illustrée (silhouette générique, pas un portrait)."""
    S = 2
    w, h = 520, 640
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S, h * S), radius=48 * S, fill=(255, 255, 255, 240))
    cx = w * S / 2
    d.ellipse((cx - 170 * S, 50 * S, cx + 170 * S, 390 * S), fill=(225, 230, 238, 255))
    d.ellipse((cx - 70 * S, 110 * S, cx + 70 * S, 250 * S), fill=(70, 80, 100, 255))
    d.chord((cx - 135 * S, 255 * S, cx + 135 * S, 520 * S), 180, 360, fill=(70, 80, 100, 255))
    d.rectangle((0, 389 * S, w * S, 392 * S), fill=(255, 255, 255, 0))
    f1 = R.F("Inter-Black.otf", 64 * S)
    f2 = R.F("Inter-Bold.otf", 38 * S)
    d.text((cx, 470 * S), name, font=f1, fill=(20, 22, 30, 255), anchor="mm")
    d.text((cx, 550 * S), role, font=f2, fill=(110, 115, 130, 255), anchor="mm")
    return im.resize((int(w * scale), int(h * scale)), Image.LANCZOS)


def car_icon(size=300, color=(230, 230, 240)):
    S = 2
    w, h = size, int(size * 0.5)
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = color + (255,)
    d.rounded_rectangle((0, h * 0.42 * S, w * S, h * 0.82 * S), radius=int(h * 0.18 * S), fill=c)
    d.polygon([(w * 0.22 * S, h * 0.45 * S), (w * 0.36 * S, h * 0.12 * S), (w * 0.68 * S, h * 0.12 * S),
               (w * 0.84 * S, h * 0.45 * S)], fill=c)
    for x in (0.24, 0.76):
        d.ellipse(((w * x - h * 0.17) * S, h * 0.64 * S, (w * x + h * 0.17) * S, h * 0.98 * S), fill=(25, 25, 30, 255))
    return im.resize((w, h), Image.LANCZOS)


_DOUG = person_card("Doug Evans", "fondateur de Juicero", 0.85)
_CAR = car_icon()


def img(name, **k):
    return lambda: R.ImageBG(A + name, **k)


BACKGROUNDS = {
    "money": img("money.jpg", pan=(0.35, 0.6), zoom=(1.0, 1.25), dark=0.35),
    "money2": img("money.jpg", pan=(0.7, 0.4), zoom=(1.3, 1.1), dark=0.45, gray=0.3),
    "squeeze": img("squeeze.jpg", pan=(0.3, 0.38), zoom=(1.05, 1.3), dark=0.25, pan_y=0.4),
    "golden": img("golden_gate.jpg", pan=(0.25, 0.65), zoom=(1.0, 1.08), dark=0.25),
    "office2": img("startup_office.jpg", pan=(0.3, 0.6), zoom=(1.05, 1.2), dark=0.35),
    "juice": img("green_juice.jpg", pan=(0.55, 0.4), zoom=(1.05, 1.2), dark=0.45),
    "sandhill": img("sand_hill.jpg", pan=(0.35, 0.6), zoom=(1.0, 1.15), dark=0.3),
    "sandhill_g": img("sand_hill.jpg", pan=(0.6, 0.4), zoom=(1.15, 1.3), dark=0.5, gray=0.9),
    "teardown": img("teardown.jpg", pan=(0.3, 0.7), zoom=(1.05, 1.25), dark=0.35),
    "bloomberg": img("bloomberg.jpg", pan=(0.5, 0.5), zoom=(1.0, 1.15), dark=0.3, pan_y=0.35),
    "skyline": img("sv_skyline.jpg", pan=(0.2, 0.75), zoom=(1.0, 1.1), dark=0.3),
    "empty": img("empty_room.jpg", pan=(0.45, 0.6), zoom=(1.05, 1.2), dark=0.45, gray=0.8),
    "grad_green": lambda: R.GradBG((8, 22, 14), (20, 60, 30)),
    "grad_dark": lambda: R.GradBG((10, 12, 22), (26, 34, 52)),
    "grad_blue": lambda: R.GradBG((8, 14, 34), (20, 30, 70)),
}

SCENES = [
    (0.0, 3.0, "money"),
    (3.0, 5.6, "squeeze"),
    (5.6, 8.0, "golden"),
    (8.0, 11.0, "office2"),
    (11.0, 16.8, "juice"),
    (16.8, 21.0, "sandhill"),
    (21.0, 24.3, "money2"),
    (24.3, 34.3, "grad_dark"),
    (34.3, 39.0, "teardown"),
    (39.0, 45.3, "grad_green"),
    (45.3, 50.4, "bloomberg"),
    (50.4, 56.9, "grad_green"),
    (56.9, 61.9, "skyline"),
    (61.9, 67.2, "sandhill_g"),
    (67.2, 72.7, "empty"),
    (72.7, 79.6, "grad_blue"),
]

SFX = [("hit", 4.3), ("hit", 55.7), ("hit", 69.5)]


def overlays(c, t):
    # 0 — accroche
    R.pill(c, "LA PIRE IDÉE DE LA SILICON VALLEY ?", 0.15, t, y=420, color=R.YELLOW, out_t=5.3)
    R.big_number(c, 0.3, t, 120_000_000, R.fmt_int, "perdus…", suffix=" $", y=720, dur=1.2, out_t=2.8)
    if 4.3 <= t < 5.6:
        R.stamp(c, "À CAUSE DE 2 MAINS", 4.3, t, y=760, size=90)
    # 1 — San Francisco, le fondateur
    R.pill(c, "SAN FRANCISCO · 2013", 5.8, t, y=420, out_t=7.8)
    if 8.0 <= t < 11.0:
        pop(c, _DOUG, W / 2, 760, 8.1, t, out_t=10.8)
    # 2 — l'idée
    if 11.0 <= t < 16.8:
        pop(c, _MACH, W / 2, 800, 11.2, t, out_t=16.6)
    R.pill(c, "UNE MACHINE À JUS CONNECTÉE", 11.2, t, y=420, out_t=12.9)
    R.pill(c, "« Une machine à capsules… pour le jus »", 13.0, t, y=420, color=R.YELLOW, out_t=16.6)
    # 3 — les investisseurs
    R.pill(c, "SAND HILL ROAD · LA RUE DES INVESTISSEURS", 17.0, t, y=420, out_t=20.8)
    R.big_number(c, 18.9, t, 1, lambda v: "GV", "le fonds de Google", color=R.WHITE, y=760,
                 dur=0.01, out_t=20.8)
    R.big_number(c, 22.0, t, 120, lambda v: f"{int(round(v))} M$", "levés", color=R.GREEN, y=760, dur=0.9,
                 out_t=24.1)
    # 4 — la machine
    if 24.3 <= t < 34.3:
        pop(c, _MACH, W / 2, 930, 24.5, t, out_t=34.1)
    R.pill(c, "2016 · LA MACHINE SORT", 24.6, t, y=380, out_t=26.5)
    R.big_number(c, 26.7, t, 699, lambda v: f"{int(round(v))} $", None, color=R.YELLOW, y=420, dur=0.6,
                 out_t=28.4)
    if 28.6 <= t < 30.7:
        pop(c, _WIFI, W / 2 + 300, 640, 28.6, t, out_t=30.5)
        R.pill(c, "CONNECTÉE EN WI-FI", 28.7, t, y=380, out_t=30.5)
    if 30.7 <= t < 34.3:
        pop(c, _QR, W / 2 - 300, 640, 30.8, t, out_t=34.1)
        R.pill(c, "UN QR CODE PAR SACHET", 30.8, t, y=380, out_t=34.1)
    # 5 — 4 tonnes (photo de la vraie machine démontée)
    R.pill(c, "LA VRAIE MACHINE, DÉMONTÉE", 34.4, t, y=420, out_t=36.2)
    R.big_number(c, 34.5, t, 4, lambda v: f"{int(round(v))} TONNES", "de pression", color=R.YELLOW, y=720,
                 dur=0.4, out_t=36.3)
    if 36.4 <= t < 39.0:
        R.pill(c, "« De quoi soulever deux Tesla »", 36.4, t, y=420, color=R.WHITE, out_t=38.8)
        pop(c, _CAR, W / 2 - 170, 780, 36.7, t, out_t=38.8)
        pop(c, _CAR, W / 2 + 170, 780, 36.9, t, out_t=38.8)
    # 6 — le sachet
    if 39.0 <= t < 45.3:
        pop(c, pouch_img(0, 1.2), W / 2, 860, 39.2, t, out_t=45.0)
    R.big_number(c, 40.3, t, 7, lambda v: "5 à 7 $", "le sachet", color=R.YELLOW, y=380, dur=0.01, out_t=42.0)
    if 42.1 <= t < 45.3:
        pop(c, _WIFI_X, W / 2 + 260, 660, 42.1, t, out_t=45.0)
        R.pill(c, "PAS D'INTERNET = PAS DE JUS", 43.3, t, y=400, color=(255, 140, 140), bg=(20, 0, 0, 190), out_t=45.0)
    # 7 — Bloomberg
    R.pill(c, "AVRIL 2017 · BLOOMBERG, NEW YORK", 45.6, t, y=420, out_t=50.2)
    R.pill(c, "Le test : presser le sachet… à la main", 48.6, t, y=980, color=R.YELLOW, out_t=50.2)
    # 8 — le test
    if 50.4 <= t < 56.9:
        sq = R.ease_in_out((t - 51.6) / 2.4)
        pi = pouch_img(sq, 1.2)
        cx, cy = W / 2, 700
        appear = R.ease_out((t - 50.5) / 0.3)
        pi2 = pi.copy()
        pi2.putalpha(pi2.split()[3].point(lambda a: int(a * appear)))
        c.alpha_composite(pi2, (int(cx - pi.width / 2), int(cy - pi.height / 2)))
        hp = R.ease_out((t - 50.6) / 0.8)
        if hp > 0:
            gap = 260 - 120 * sq
            off = (1 - hp) * 500
            c.alpha_composite(_HAND_L, (int(cx - gap - _HAND_L.width + 60 - off), int(cy - 160)))
            c.alpha_composite(_HAND_R, (int(cx + gap - 60 + off), int(cy - 160)))
        if t >= 52.6:
            d = ImageDraw.Draw(c)
            yb = cy + pi.height / 2 - 5
            d.rectangle((cx - 7, yb, cx + 7, 1150 - 30), fill=(110, 200, 70, 230))
        glass(c, W / 2, 1150, R.clamp((t - 52.8) / 3.2) * 0.95 if t >= 52.8 else 0)
    if 55.7 <= t < 56.9:
        R.stamp(c, "SANS LA MACHINE", 55.7, t, y=420, size=100, color=R.GREEN)
    # 9 — viral
    R.pill(c, "LA VIDÉO DEVIENT VIRALE", 57.1, t, y=420, out_t=59.1)
    R.pill(c, "LA RISÉE DE LA SILICON VALLEY", 59.2, t, y=420, color=R.YELLOW, out_t=61.7)
    # 10 — la chute
    R.pill(c, "LES INVESTISSEURS S'ENFUIENT", 62.0, t, y=420, out_t=67.0)
    R.falling_chart(c, 62.1, t, y=760, out_t=64.4)
    R.big_number(c, 64.6, t, 4, lambda v: f"−{int(round(v))} M$", "par mois", color=R.RED, y=760, dur=0.5,
                 out_t=66.9)
    # 11 — la fermeture
    R.big_number(c, 67.5, t, 2017, lambda v: "SEPT. 2017", None, color=R.WHITE, y=560, dur=0.01, out_t=72.4)
    if 69.5 <= t < 72.7:
        R.stamp(c, "FERMÉ", 69.5, t, y=820)
    R.pill(c, "18 mois après le lancement", 70.4, t, y=1040, out_t=72.4)
    # 12 — appel à commenter + nom de la chaîne
    if t >= 72.9:
        p = R.ease_out_back((t - 72.9) / 0.4)
        spr = R.text_sprite("Et toi ?", R.F_BIG, R.YELLOW, stroke=10)
        s2 = spr.resize((max(1, int(spr.width * p)), max(1, int(spr.height * p))))
        c.alpha_composite(s2, (int(W / 2 - s2.width / 2), int(640 - s2.height / 2)))
        R.pill(c, "Machine à 400 $ ou deux mains ?", 73.7, t, y=820, color=R.WHITE, bg=(0, 0, 0, 170))
    if t >= 76.8:
        p = R.ease_out_back((t - 76.8) / 0.4)
        spr = R.text_sprite("REVERS", R.F("Inter-Black.otf", 120), R.WHITE, stroke=10)
        s2 = spr.resize((max(1, int(spr.width * p)), max(1, int(spr.height * p))))
        c.alpha_composite(s2, (int(W / 2 - s2.width / 2), int(1000 - s2.height / 2)))
    R.arrow_down(c, 77.0, t, y=1480)
