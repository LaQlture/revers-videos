import os
from PIL import Image, ImageDraw
import render_story as R

OUTPUT = "revers05_myspace.mp4"
TOTAL = 89.0
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets") + "/"
W, H = R.W, R.H

FIXES = [("une", "Une", 0), ("dollars,", "dollars.", 0), ("tard,", "tard :", 0), ("2003,", "2003."), ("principe,", "principe :"),
         ("photos", "photos…"), ("ami.", "ami :"), ("co-fondateur.", "cofondateur."), ("Newscorp", "News Corp"),
         ("n'est", "né"), ("grandie", "grandit"), ("silence.", "silence :"), ("simple,", "simple."),
         ("plus", "Plus", 4), ("propre,", "propre."), ("100", "Sans"), ("2008.", "2008 :"), ("Dans", "dans"),
         ("partent.", "partent…"), ("Par", "par"), ("serveur,", "serveurs,"), ("chansons,", "chansons…"),
         ("effacés", "effacées")]


# ------------------------------------------------------------------ petits outils
def _fade(t, out_t, d=0.3):
    return 1 - (R.clamp((t - out_t) / d) if out_t is not None else 0)


def _alpha(im, f):
    if f >= 1:
        return im
    im = im.copy()
    im.putalpha(im.split()[3].point(lambda a: int(a * f)))
    return im


def pop(canvas, im, cx, cy, t0, t, out_t=None):
    dt = t - t0
    if dt < 0 or (out_t is not None and t > out_t + 0.25):
        return
    p = R.ease_out_back(dt / 0.4)
    fade = _fade(t, out_t, 0.25)
    if p <= 0.02 or fade <= 0:
        return
    s = im.resize((max(1, int(im.width * p)), max(1, int(im.height * p))), Image.BILINEAR)
    canvas.alpha_composite(_alpha(s, fade), (int(cx - s.width / 2), int(cy - s.height / 2)))


def word_pop(canvas, txt, t0, t, y, color=R.WHITE, out_t=None, size=120):
    spr = R.text_sprite(txt, R.F("Inter-Black.otf", size), color, stroke=10)
    if spr.width > 980:
        spr = spr.resize((980, int(spr.height * 980 / spr.width)), Image.LANCZOS)
    pop(canvas, spr, W / 2, y, t0, t, out_t)


def friend_card():
    """Carte « premier ami » : silhouette générique, pas un portrait."""
    S = 2
    w, h = 560, 600
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S, h * S), radius=44 * S, fill=(255, 255, 255, 245))
    d.rounded_rectangle((0, 0, w * S, 90 * S), radius=44 * S, fill=(40, 70, 150, 255))
    d.rectangle((0, 50 * S, w * S, 90 * S), fill=(40, 70, 150, 255))
    d.text((w * S / 2, 45 * S), "TON 1er AMI", font=R.F("Inter-Black.otf", 40 * S), fill=(255, 255, 255, 255),
           anchor="mm")
    cx = w * S / 2
    d.ellipse((cx - 120 * S, 120 * S, cx + 120 * S, 360 * S), fill=(225, 230, 238, 255))
    d.ellipse((cx - 50 * S, 160 * S, cx + 50 * S, 260 * S), fill=(70, 80, 100, 255))
    d.chord((cx - 95 * S, 265 * S, cx + 95 * S, 450 * S), 180, 360, fill=(70, 80, 100, 255))
    d.text((cx, 430 * S), "Tom", font=R.F("Inter-Black.otf", 72 * S), fill=(20, 22, 30, 255), anchor="mm")
    d.text((cx, 515 * S), "cofondateur", font=R.F("Inter-Bold.otf", 38 * S), fill=(110, 115, 130, 255),
           anchor="mm")
    return im.resize((w, h), Image.LANCZOS)


_CARD = friend_card()


def cross_chart(canvas, t0, t, y=820, out_t=None):
    """Courbes schématiques : Facebook monte, MySpace descend, croisement en 2008."""
    if t < t0 or (out_t is not None and t > out_t + 0.3):
        return
    fade = _fade(t, out_t)
    p = R.ease_in_out((t - t0) / 2.2)
    x0, x1 = 140, W - 140
    top, bot = y - 300, y + 260
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((x0 - 40, top - 40, x1 + 40, bot + 90), radius=36, fill=(0, 0, 0, int(150 * fade)))
    d.line((x0, bot, x1, bot), fill=(255, 255, 255, int(160 * fade)), width=4)
    n = 60
    my = [(x0 + (x1 - x0) * i / n, top + 60 + (bot - top - 90) * (i / n) ** 1.6) for i in range(n + 1)]
    fb = [(x0 + (x1 - x0) * i / n, bot - 30 - (bot - top - 60) * (i / n) ** 1.3) for i in range(n + 1)]
    k = max(2, int(n * p))
    d.line(my[:k], fill=(90, 150, 255, int(255 * fade)), width=14, joint="curve")
    d.line(fb[:k], fill=R.GREEN + (int(255 * fade),), width=14, joint="curve")
    s = R.text_sprite("MYSPACE", R.F_SMALL, (120, 170, 255), stroke=5)
    canvas.alpha_composite(_alpha(s, fade), (int(x0 + 40), int(top - 20)))
    if p > 0.8:
        s = R.text_sprite("FACEBOOK", R.F_SMALL, R.GREEN, stroke=5)
        canvas.alpha_composite(_alpha(s, fade), (int(x1 - s.width - 60), int(top - 20)))
    if p > 0.55:
        cxp = x0 + (x1 - x0) * 0.56
        s = R.text_sprite("2008", R.F_MED, R.YELLOW, stroke=7)
        canvas.alpha_composite(_alpha(s, fade), (int(cxp - s.width / 2), bot + 10))


def bars(canvas, t, out_t=None):
    """Prix d'achat 580 M$ (2005) vs prix de revente 35 M$ (2011)."""
    if t < 64.8 or (out_t is not None and t > out_t + 0.3):
        return
    fade = _fade(t, out_t)
    d = ImageDraw.Draw(canvas)
    base = 1150
    scale = 1.05
    for k, (val, col, lab, start) in enumerate([(580, R.GREEN, "ACHAT 2005", 64.8), (35, R.RED, "REVENTE 2011", 66.2)]):
        if t < start:
            continue
        p = R.ease_out((t - start) / 0.8)
        x = W / 2 - 280 + k * 330
        h = max(8, val * scale * p)
        d.rounded_rectangle((x, base - h, x + 230, base), radius=18, fill=col + (int(255 * fade),))
        num = R.text_sprite(f"{int(round(val * p))} M$", R.F_MED, R.WHITE, stroke=7)
        canvas.alpha_composite(_alpha(num, fade), (int(x + 115 - num.width / 2), int(base - h - 110)))
        lb = R.text_sprite(lab, R.F_SMALL, (230, 230, 235), stroke=5)
        canvas.alpha_composite(_alpha(lb, fade), (int(x + 115 - lb.width / 2), base + 12))


def img(name, **k):
    return lambda: R.ImageBG(A + name, **k)


BACKGROUNDS = {
    "money": img("money.jpg", pan=(0.35, 0.6), zoom=(1.0, 1.25), dark=0.35),
    "money_g": img("money.jpg", pan=(0.6, 0.45), zoom=(1.3, 1.15), dark=0.55, gray=0.8),
    "crowd": img("crowd.jpg", pan=(0.45, 0.55), zoom=(1.05, 1.2), dark=0.3),
    "bedroom": img("bedroom.jpg", pan=(0.4, 0.45), zoom=(1.05, 1.15), dark=0.25),
    "screen": img("bedroom.jpg", pan=(0.55, 0.55), zoom=(1.9, 2.15), dark=0.2, pan_y=0.42),
    "friends": img("bedroom.jpg", pan=(0.66, 0.68), zoom=(2.4, 2.7), dark=0.25, pan_y=0.48),
    "bedroom_dark": img("bedroom.jpg", pan=(0.15, 0.22), zoom=(1.2, 1.3), dark=0.5),
    "boardroom": img("boardroom.jpg", pan=(0.5, 0.55), zoom=(1.0, 1.15), dark=0.3),
    "handshake": img("boardroom.jpg", pan=(0.5, 0.5), zoom=(1.6, 1.8), dark=0.3, pan_y=0.45),
    "bedroom_warm": img("bedroom.jpg", pan=(0.85, 0.8), zoom=(1.15, 1.05), dark=0.4),
    "boardroom_g": img("boardroom.jpg", pan=(0.3, 0.38), zoom=(1.2, 1.35), dark=0.45, gray=0.6),
    "popups": img("popups.jpg", pan=(0.3, 0.38), zoom=(1.1, 1.25), dark=0.25),
    "popups_screen": img("popups.jpg", pan=(0.88, 0.86), zoom=(1.5, 1.7), dark=0.3, pan_y=0.4),
    "dorm": img("dorm.jpg", pan=(0.3, 0.4), zoom=(1.05, 1.2), dark=0.25),
    "dorm_laptop": img("dorm.jpg", pan=(0.47, 0.47), zoom=(1.8, 2.0), dark=0.3, pan_y=0.65),
    "dorm_dark": img("dorm.jpg", pan=(0.7, 0.65), zoom=(1.15, 1.25), dark=0.55),
    "crowd2": img("crowd.jpg", pan=(0.25, 0.3), zoom=(1.2, 1.35), dark=0.3, pan_y=0.65),
    "money_g2": img("money.jpg", pan=(0.45, 0.5), zoom=(1.1, 1.25), dark=0.6, gray=0.8),
    "trading_red": img("trading.jpg", pan=(0.45, 0.55), zoom=(1.1, 1.3), dark=0.6, gray=0.95),
    "servers": img("servers.jpg", pan=(0.5, 0.5), zoom=(1.0, 1.15), dark=0.15),
    "servers_red": img("servers.jpg", pan=(0.83, 0.83), zoom=(1.6, 1.9), dark=0.2, pan_y=0.25),
    "band": img("band.jpg", pan=(0.45, 0.55), zoom=(1.05, 1.2), dark=0.3),
    "band_g": img("band.jpg", pan=(0.62, 0.6), zoom=(1.3, 1.45), dark=0.5, gray=0.9),
    "bedroom_end": img("bedroom.jpg", pan=(0.45, 0.5), zoom=(1.25, 1.35), dark=0.55),
}

SCENES = [
    (0.0, 2.3, "money"),
    (2.3, 5.0, "money_g"),
    (5.0, 9.0, "crowd"),
    (9.0, 12.4, "bedroom"),
    (12.4, 16.0, "screen"),
    (16.0, 19.0, "friends"),
    (19.0, 20.3, "screen"),
    (20.3, 25.2, "bedroom_dark"),
    (25.2, 28.0, "boardroom"),
    (28.0, 33.4, "handshake"),
    (33.4, 37.6, "bedroom_warm"),
    (37.6, 41.7, "boardroom_g"),
    (41.7, 44.4, "popups"),
    (44.4, 47.4, "popups_screen"),
    (47.4, 52.2, "dorm"),
    (52.2, 56.1, "dorm_laptop"),
    (56.1, 60.3, "dorm_dark"),
    (60.3, 63.3, "crowd2"),
    (63.3, 68.0, "money_g2"),
    (68.0, 70.6, "trading_red"),
    (70.6, 73.0, "servers"),
    (73.0, 77.5, "servers_red"),
    (77.5, 79.5, "band"),
    (79.5, 81.0, "band_g"),
    (81.0, 89.0, "bedroom_end"),
]

SFX = [("hit", 7.9), ("hit", 79.6)]


def overlays(c, t):
    # accroche : 580 -> 35
    R.big_number(c, 0.1, t, 580, lambda v: f"{int(round(v))} M$", "rachat", color=R.GREEN, y=700, dur=0.8,
                 out_t=2.2)
    R.pill(c, "6 ANS PLUS TARD", 2.4, t, y=420, out_t=4.8)
    R.big_number(c, 3.6, t, 35, lambda v: f"{int(round(v))} M$", "revente", color=R.RED, y=700, dur=0.5,
                 out_t=4.8)
    word_pop(c, "LE SITE N°1 DES USA", 5.8, t, 640, out_t=8.8, size=100)
    if 7.9 <= t < 9.0:
        R.stamp(c, "EFFONDRÉ", 7.9, t, y=860)
    # MySpace
    R.pill(c, "2003", 9.1, t, y=420, color=R.YELLOW, out_t=12.2)
    R.big_number(c, 11.0, t, 1, lambda v: "MYSPACE", None, color=R.WHITE, y=740, dur=0.01, out_t=12.2)
    R.pill(c, "TA PAGE PERSO", 12.6, t, y=420, color=R.YELLOW, out_t=15.8)
    word_pop(c, "TA MUSIQUE", 16.1, t, 620, out_t=18.8, size=100)
    word_pop(c, "TES COULEURS", 16.9, t, 760, color=R.YELLOW, out_t=18.8, size=100)
    word_pop(c, "TES PHOTOS", 17.6, t, 900, out_t=18.8, size=100)
    R.big_number(c, 19.0, t, 1, lambda v: "TOP 8", "de tes amis", color=R.YELLOW, y=720, dur=0.01, out_t=20.2)
    R.pill(c, "LE MÊME POUR TOUT LE MONDE", 20.6, t, y=380, out_t=25.0)
    pop(c, _CARD, W / 2, 800, 22.4, t, out_t=25.0)
    # le rachat
    R.pill(c, "UN SUCCÈS ÉNORME", 25.4, t, y=420, color=R.GREEN, out_t=27.8)
    R.pill(c, "2005 · NEWS CORP RACHÈTE", 27.2, t, y=1060, color=R.YELLOW, bg=(0, 0, 0, 190), out_t=33.2)
    R.big_number(c, 31.1, t, 580, lambda v: f"{int(round(v))} M$", None, color=R.GREEN, y=700, dur=0.8,
                 out_t=33.2)
    R.big_number(c, 35.0, t, 1, lambda v: "N°1", "site le plus visité des USA", color=R.YELLOW, y=700,
                 dur=0.01, out_t=37.4)
    R.pill(c, "DEVANT GOOGLE", 37.7, t, y=420, color=R.GREEN, out_t=38.8)
    R.pill(c, "LES NOUVEAUX PROPRIÉTAIRES", 39.0, t, y=420, out_t=41.5)
    word_pop(c, "RENTABILISER. VITE.", 40.4, t, 760, color=R.YELLOW, out_t=41.5, size=100)
    # la chute
    word_pop(c, "PUBS PARTOUT", 42.7, t, 700, color=R.RED, out_t=44.2, size=110)
    word_pop(c, "LENT", 45.2, t, 640, color=R.RED, out_t=47.2)
    word_pop(c, "BUGS", 46.2, t, 800, color=R.RED, out_t=47.2)
    R.pill(c, "PENDANT CE TEMPS…", 47.7, t, y=420, out_t=52.0)
    R.pill(c, "NÉ DANS UNE UNIVERSITÉ", 49.8, t, y=1060, color=R.YELLOW, bg=(0, 0, 0, 190), out_t=52.0)
    R.big_number(c, 52.3, t, 1, lambda v: "FACEBOOK", None, color=R.WHITE, y=600, dur=0.01, out_t=55.9)
    word_pop(c, "PLUS SIMPLE", 53.4, t, 780, color=R.GREEN, out_t=55.9, size=100)
    word_pop(c, "PLUS PROPRE", 54.3, t, 920, color=R.GREEN, out_t=55.9, size=100)
    word_pop(c, "SANS PUBS", 55.1, t, 1060, color=R.GREEN, out_t=55.9, size=100)
    R.pill(c, "DANS LE MONDE", 56.3, t, y=380, out_t=60.1)
    cross_chart(c, 56.4, t, y=820, out_t=60.1)
    R.pill(c, "LES UTILISATEURS PARTENT", 60.5, t, y=420, out_t=63.1)
    word_pop(c, "PAR MILLIONS", 62.2, t, 760, color=R.RED, out_t=63.1)
    # la revente
    R.pill(c, "2011 · NEWS CORP REVEND", 63.5, t, y=330, color=R.YELLOW, out_t=67.8)
    bars(c, t, out_t=67.8)
    R.big_number(c, 68.3, t, 545, lambda v: f"-{int(round(v))} M$", "partis en fumée", color=R.RED, y=720,
                 dur=0.6, out_t=70.4)
    # 2019
    R.pill(c, "LE PIRE ARRIVE EN 2019", 70.9, t, y=420, color=R.YELLOW, out_t=72.8)
    R.pill(c, "CHANGEMENT DE SERVEURS", 73.2, t, y=420, out_t=77.3)
    R.big_number(c, 75.6, t, 12, lambda v: f"{int(round(v))} ANS", "de musique", color=R.RED, y=740, dur=0.6,
                 out_t=77.3)
    R.big_number(c, 77.8, t, 50, lambda v: f"{int(round(v))} MILLIONS", "de chansons", color=R.YELLOW, y=640,
                 dur=0.7, out_t=80.8)
    if 79.5 <= t < 81.0:
        R.stamp(c, "EFFACÉES", 79.6, t, y=1010)
    # appel + nom
    if t >= 81.3:
        p = R.ease_out_back((t - 81.3) / 0.4)
        spr = R.text_sprite("Et toi ?", R.F_BIG, R.YELLOW, stroke=10)
        s2 = spr.resize((max(1, int(spr.width * p)), max(1, int(spr.height * p))))
        c.alpha_composite(s2, (int(W / 2 - s2.width / 2), int(620 - s2.height / 2)))
        R.pill(c, "Qui était dans ton top 8 ?", 83.8, t, y=800, color=R.WHITE, bg=(0, 0, 0, 170))
    if t >= 85.6:
        p = R.ease_out_back((t - 85.6) / 0.4)
        spr = R.text_sprite("REVERS", R.F("Inter-Black.otf", 120), R.WHITE, stroke=10)
        s2 = spr.resize((max(1, int(spr.width * p)), max(1, int(spr.height * p))))
        c.alpha_composite(s2, (int(W / 2 - s2.width / 2), int(1000 - s2.height / 2)))
    R.arrow_down(c, 85.8, t, y=1480)
