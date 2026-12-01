import math
import os
from PIL import Image, ImageDraw
import render_story as R

OUTPUT = "revers04_iridium.mp4"
TOTAL = 107.6
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets") + "/"
W, H = R.W, R.H

FIXES = [("et", "Et", 0), ("dollars,", "dollars.", 0), ("l'espace,", "l'espace."), ("téléphone", "téléphone…", 0),
         ("unis", "une"), ("des", "idée", 2), ("folles.", "folle :"), ("Pouvoir", "pouvoir"),
         ("désert,", "désert."), ("l'océan,", "L'océan."), ("le", "Le", 1), ("nord,", "Nord."),
         ("le", "Le", 2), ("plan,", "plan :"), ("1998,", "1998 :"), ("lancé,", "lancé"),
         ("brique", "brique,"), ("surtout,", "surtout…"), ("voiture,", "voiture :"), ("a...", "a…"),
         ("dette.", "dettes."), ("qu'il", "qu'ils", 1), ("brûle", "brûlent"), ("satellites", "satellites…", 3),
         ("venir.", "venir :"), ("L'armée", "l'armée"), ("moment", "moment,"), ("arrivée", "arrivée…")]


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


def orbit_ring(canvas, t0, t, y=760, n=66, out_t=None):
    """66 satellites qui s'allument un par un autour d'une Terre stylisée."""
    if t < t0 or (out_t is not None and t > out_t + 0.3):
        return
    fade = _fade(t, out_t)
    S = 2
    r = 400
    size = 2 * r + 80
    im = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size * S / 2
    re = 150 * S
    d.ellipse((c - re, c - re, c + re, c + re), fill=(30, 90, 170, 230), outline=(140, 200, 255, 255), width=4 * S)
    d.ellipse((c - r * S, c - r * S, c + r * S, c + r * S), outline=(255, 255, 255, 70), width=3 * S)
    shown = int(R.clamp((t - t0) / 1.6) * n)
    for i in range(shown):
        a = -math.pi / 2 + 2 * math.pi * i / n
        x, yy = c + r * S * math.cos(a), c + r * S * math.sin(a)
        age = t - (t0 + i * 1.6 / n)
        rr = (9 + 8 * math.exp(-age * 4)) * S
        d.ellipse((x - rr, yy - rr, x + rr, yy + rr), fill=R.YELLOW + (255,))
    im = im.resize((size, size), Image.LANCZOS)
    canvas.alpha_composite(_alpha(im, fade), (int(W / 2 - size / 2), int(y - size / 2)))
    num = R.text_sprite(f"{shown}", R.F_BIG, R.WHITE, stroke=10)
    canvas.alpha_composite(_alpha(num, fade), (int(W / 2 - num.width / 2), int(y - num.height / 2)))


def gauge(canvas, t0, t, value=0.06, y=900, out_t=None):
    """Abonnés obtenus vs objectif d'un million."""
    if t < t0 or (out_t is not None and t > out_t + 0.3):
        return
    fade = _fade(t, out_t)
    p = R.ease_out((t - t0) / 1.0)
    d = ImageDraw.Draw(canvas)
    x0, x1 = 140, W - 140
    d.rounded_rectangle((x0, y - 40, x1, y + 40), radius=40, fill=(255, 255, 255, int(60 * fade)),
                        outline=(255, 255, 255, int(200 * fade)), width=4)
    d.rounded_rectangle((x0 + 8, y - 32, x0 + 8 + max(64, (x1 - x0 - 16) * value * p), y + 32), radius=32,
                        fill=R.RED + (int(255 * fade),))
    lab = R.text_sprite("OBJECTIF : 1 000 000", R.F_SMALL, R.WHITE, stroke=5)
    canvas.alpha_composite(_alpha(lab, fade), (int(x1 - lab.width), y + 60))


def img(name, **k):
    return lambda: R.ImageBG(A + name, **k)


BACKGROUNDS = {
    "orbit": img("orbit.jpg", pan=(0.45, 0.5), zoom=(1.1, 1.3), dark=0.15, pan_y=0.35),
    "lobby": img("lobby.jpg", pan=(0.62, 0.58), zoom=(1.05, 1.2), dark=0.3),
    "lab": img("lab.jpg", pan=(0.4, 0.55), zoom=(1.0, 1.15), dark=0.3),
    "lab_globe": img("lab.jpg", pan=(0.33, 0.33), zoom=(1.5, 1.75), dark=0.3, pan_y=0.65),
    "earth": img("orbit.jpg", pan=(0.6, 0.65), zoom=(1.3, 1.45), dark=0.2, pan_y=0.75),
    "ship": img("ship.jpg", pan=(0.55, 0.6), zoom=(1.1, 1.25), dark=0.25),
    "polar": img("polar.jpg", pan=(0.28, 0.3), zoom=(1.45, 1.6), dark=0.2, pan_y=0.3),
    "orbit_sat": img("orbit.jpg", pan=(0.48, 0.48), zoom=(1.6, 1.85), dark=0.2, pan_y=0.4),
    "orbit_ring": img("orbit.jpg", pan=(0.25, 0.3), zoom=(1.05, 1.15), dark=0.55),
    "rocket": img("rocket.jpg", pan=(0.75, 0.8), zoom=(1.05, 1.25), dark=0.3, pan_y=0.4),
    "rocket2": img("rocket.jpg", pan=(0.55, 0.45), zoom=(1.3, 1.1), dark=0.35),
    "lobby_dark": img("lobby.jpg", pan=(0.55, 0.6), zoom=(1.3, 1.45), dark=0.5, gray=0.6),
    "phone": img("phone.jpg", pan=(0.45, 0.5), zoom=(1.1, 1.25), dark=0.3),
    "phone2": img("phone.jpg", pan=(0.33, 0.35), zoom=(1.5, 1.7), dark=0.35, pan_y=0.6),
    "sky": img("orbit.jpg", pan=(0.85, 0.8), zoom=(1.05, 1.15), dark=0.25, pan_y=0.3),
    "lobby2": img("lobby.jpg", pan=(0.6, 0.66), zoom=(1.15, 1.05), dark=0.35),
    "city": img("lobby.jpg", pan=(0.2, 0.25), zoom=(1.0, 1.15), dark=0.35),
    "money": img("money.jpg", pan=(0.35, 0.6), zoom=(1.0, 1.25), dark=0.4),
    "office_g": img("office.jpg", pan=(0.75, 0.7), zoom=(1.1, 1.25), dark=0.45, gray=0.7),
    "trading_red": img("trading.jpg", pan=(0.45, 0.55), zoom=(1.1, 1.3), dark=0.6, gray=0.9),
    "money_g": img("money.jpg", pan=(0.5, 0.5), zoom=(1.15, 1.3), dark=0.6, gray=0.7),
    "burn": img("burn.jpg", pan=(0.35, 0.4), zoom=(1.1, 1.3), dark=0.2),
    "earth2": img("orbit.jpg", pan=(0.45, 0.35), zoom=(1.2, 1.1), dark=0.25, pan_y=0.7),
    "money2": img("money.jpg", pan=(0.7, 0.45), zoom=(1.3, 1.1), dark=0.4),
    "ship2": img("ship.jpg", pan=(0.62, 0.7), zoom=(1.6, 1.8), dark=0.3, pan_y=0.45),
    "orbit2": img("orbit.jpg", pan=(0.2, 0.25), zoom=(1.3, 1.2), dark=0.25, pan_y=0.25),
    "ship3": img("ship.jpg", pan=(0.4, 0.45), zoom=(1.0, 1.1), dark=0.3),
    "polar2": img("polar.jpg", pan=(0.15, 0.12), zoom=(1.1, 1.2), dark=0.25, pan_y=0.3),
    "lab_dark": img("lab.jpg", pan=(0.5, 0.45), zoom=(1.2, 1.35), dark=0.55, gray=0.4),
    "polar_end": img("polar.jpg", pan=(0.6, 0.65), zoom=(1.2, 1.3), dark=0.5, pan_y=0.3),
}

SCENES = [
    (0.0, 3.6, "orbit"),
    (3.6, 7.2, "lobby"),
    (7.2, 12.0, "lab"),
    (12.0, 17.2, "lab_globe"),
    (17.2, 18.1, "earth"),
    (18.1, 19.1, "ship"),
    (19.1, 20.2, "polar"),
    (20.2, 22.2, "orbit_sat"),
    (22.2, 25.7, "orbit_ring"),
    (25.7, 30.0, "rocket"),
    (30.0, 34.6, "rocket2"),
    (34.6, 36.4, "lobby_dark"),
    (36.4, 40.7, "phone"),
    (40.7, 45.4, "phone2"),
    (45.4, 48.3, "sky"),
    (48.3, 51.6, "lobby2"),
    (51.6, 56.3, "city"),
    (56.3, 60.4, "money"),
    (60.4, 64.8, "office_g"),
    (64.8, 68.4, "trading_red"),
    (68.4, 71.0, "money_g"),
    (71.0, 76.0, "burn"),
    (76.0, 79.3, "earth2"),
    (79.3, 84.5, "money2"),
    (84.5, 88.6, "ship2"),
    (88.6, 91.2, "orbit2"),
    (91.2, 92.6, "ship3"),
    (92.6, 95.4, "polar2"),
    (95.4, 100.6, "lab_dark"),
    (100.6, 107.6, "polar_end"),
]

SFX = [("hit", 50.3), ("hit", 67.6)]


def overlays(c, t):
    # accroche : le paradoxe
    R.big_number(c, 0.1, t, 5, lambda v: f"{int(round(v))} MILLIARDS $", None, color=R.YELLOW, y=640, dur=0.8,
                 out_t=3.4)
    R.pill(c, "66 SATELLITES", 1.6, t, y=820, color=R.WHITE, bg=(0, 0, 0, 170), out_t=3.4)
    R.pill(c, "ET UN TÉLÉPHONE…", 3.8, t, y=420, out_t=7.0)
    word_pop(c, "QUI NE CAPTE PAS", 5.1, t, 760, color=R.RED, out_t=7.0, size=110)
    word_pop(c, "CHEZ TOI", 5.9, t, 900, color=R.RED, out_t=7.0, size=110)
    # Motorola
    R.pill(c, "FIN DES ANNÉES 80 · MOTOROLA", 7.4, t, y=420, color=R.YELLOW, out_t=11.8)
    R.pill(c, "L'INVENTEUR DU TÉLÉPHONE PORTABLE", 9.6, t, y=1060, out_t=11.8)
    R.big_number(c, 14.1, t, 1, lambda v: "APPELER", "de n'importe où sur Terre", color=R.YELLOW, y=720,
                 dur=0.01, out_t=17.0)
    word_pop(c, "LE DÉSERT", 17.3, t, 740, out_t=18.0)
    word_pop(c, "L'OCÉAN", 18.2, t, 740, out_t=19.0)
    word_pop(c, "LE PÔLE NORD", 19.2, t, 740, out_t=20.1)
    # Iridium
    R.big_number(c, 20.8, t, 1, lambda v: "IRIDIUM", None, color=R.WHITE, y=720, dur=0.01, out_t=22.0)
    R.pill(c, "LE PLAN", 22.3, t, y=280, color=R.YELLOW, out_t=25.5)
    orbit_ring(c, 23.3, t, y=760, out_t=25.5)
    R.pill(c, "10 ANS DE TRAVAUX", 26.1, t, y=420, out_t=29.8)
    R.big_number(c, 27.8, t, 5, lambda v: f"{int(round(v))} MILLIARDS $", "environ", color=R.YELLOW, y=740,
                 dur=0.6, out_t=29.8)
    R.pill(c, "NOVEMBRE 1998 · LANCEMENT", 30.2, t, y=420, color=R.GREEN, out_t=34.4)
    # le problème
    R.big_number(c, 35.4, t, 1, lambda v: "PROBLÈME", None, color=R.RED, y=740, dur=0.01, out_t=36.3)
    R.pill(c, "UNE VRAIE BRIQUE", 38.4, t, y=420, color=R.YELLOW, out_t=40.5)
    R.big_number(c, 41.4, t, 3000, R.fmt_int, "le téléphone", suffix=" $", color=R.YELLOW, y=700, dur=0.7,
                 out_t=45.2)
    R.pill(c, "7 $ LA MINUTE D'APPEL", 44.3, t, y=1060, color=R.WHITE, bg=(0, 0, 0, 190), out_t=45.2)
    R.pill(c, "IL DOIT VOIR LE CIEL", 46.5, t, y=420, color=R.YELLOW, out_t=48.1)
    R.pill(c, "IMMEUBLE · VOITURE", 48.4, t, y=420, out_t=51.4)
    if 50.3 <= t < 51.6:
        R.stamp(c, "PAS DE RÉSEAU", 50.3, t, y=800, size=110)
    R.pill(c, "PENDANT CE TEMPS…", 51.7, t, y=420, out_t=56.1)
    word_pop(c, "LES PORTABLES", 52.6, t, 640, out_t=56.1, size=100)
    word_pop(c, "PETITS", 53.8, t, 790, color=R.GREEN, out_t=56.1, size=100)
    word_pop(c, "PAS CHERS", 54.6, t, 940, color=R.GREEN, out_t=56.1, size=100)
    # abonnés
    R.pill(c, "POUR ÊTRE RENTABLE", 56.5, t, y=420, out_t=60.2)
    R.big_number(c, 59.2, t, 1_000_000, R.fmt_int, "abonnés", color=R.YELLOW, y=740, dur=0.8, out_t=60.2)
    R.pill(c, "9 MOIS PLUS TARD", 60.5, t, y=420, out_t=64.6)
    R.big_number(c, 63.2, t, 60_000, R.fmt_int, "abonnés", color=R.RED, y=640, dur=0.6, out_t=64.6)
    gauge(c, 63.4, t, y=960, out_t=64.6)
    # faillite
    R.big_number(c, 65.0, t, 1, lambda v: "13 AOÛT 1999", None, color=R.WHITE, y=560, dur=0.01, out_t=68.2)
    if 67.6 <= t < 68.4:
        R.stamp(c, "FAILLITE", 67.6, t, y=820)
    R.big_number(c, 69.0, t, 4, lambda v: f"+ {int(round(v))} MILLIARDS $", "de dettes", color=R.RED, y=740,
                 dur=0.5, out_t=70.8)
    R.pill(c, "MOTOROLA VEUT LES FAIRE RETOMBER", 71.3, t, y=420, color=(255, 150, 150), bg=(20, 0, 0, 180),
           out_t=75.8)
    R.big_number(c, 74.4, t, 1, lambda v: "BRÛLÉS", "dans l'atmosphère", color=R.RED, y=1040, dur=0.01,
                 out_t=75.8)
    # le rachat
    R.pill(c, "AU DERNIER MOMENT…", 76.3, t, y=420, color=R.YELLOW, out_t=79.1)
    R.big_number(c, 81.0, t, 25, lambda v: f"{int(round(v))} M$", "pour tout le réseau", color=R.GREEN, y=700,
                 dur=0.6, out_t=84.3)
    R.pill(c, "200 FOIS MOINS CHER", 82.8, t, y=1060, color=R.YELLOW, bg=(0, 0, 0, 190), out_t=84.3)
    R.pill(c, "UN CLIENT INATTENDU", 84.7, t, y=420, out_t=88.4)
    R.big_number(c, 87.1, t, 1, lambda v: "L'ARMÉE US", None, color=R.YELLOW, y=740, dur=0.01, out_t=88.4)
    # aujourd'hui
    R.pill(c, "AUJOURD'HUI", 88.8, t, y=420, color=R.GREEN, out_t=91.0)
    R.big_number(c, 89.8, t, 1, lambda v: "TOUJOURS LÀ", None, color=R.GREEN, y=740, dur=0.01, out_t=91.0)
    word_pop(c, "BATEAUX", 91.3, t, 640, out_t=92.4)
    word_pop(c, "AVIONS", 92.0, t, 790, out_t=92.4)
    word_pop(c, "EXPÉDITIONS", 92.7, t, 740, out_t=95.2)
    # morale
    R.big_number(c, 96.2, t, 1, lambda v: "GÉNIALE", "la technologie", color=R.GREEN, y=600, dur=0.01,
                 out_t=100.4)
    word_pop(c, "MAUVAIS MOMENT", 98.5, t, 920, color=R.RED, out_t=100.4, size=100)
    word_pop(c, "MAUVAIS CLIENTS", 99.8, t, 1070, color=R.RED, out_t=100.4, size=100)
    # appel + nom
    if t >= 101.1:
        p = R.ease_out_back((t - 101.1) / 0.4)
        spr = R.text_sprite("Et toi ?", R.F_BIG, R.YELLOW, stroke=10)
        s2 = spr.resize((max(1, int(spr.width * p)), max(1, int(spr.height * p))))
        c.alpha_composite(s2, (int(W / 2 - s2.width / 2), int(620 - s2.height / 2)))
        R.pill(c, "3 000 $ pour appeler du désert ?", 101.8, t, y=800, color=R.WHITE, bg=(0, 0, 0, 170))
    if t >= 104.9:
        p = R.ease_out_back((t - 104.9) / 0.4)
        spr = R.text_sprite("REVERS", R.F("Inter-Black.otf", 120), R.WHITE, stroke=10)
        s2 = spr.resize((max(1, int(spr.width * p)), max(1, int(spr.height * p))))
        c.alpha_composite(s2, (int(W / 2 - s2.width / 2), int(1000 - s2.height / 2)))
    R.arrow_down(c, 105.1, t, y=1480)
