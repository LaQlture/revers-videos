import os
import render_story as R

OUTPUT = "histoire01_blockbuster_netflix.mp4"
TOTAL = 68.0
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets") + "/"

FIXES = [("n'y", "ne lui"), ("ces", "ses"), ("DVDs", "DVD"), ("Antiocho,", "Antioco,"), ("qu'ils", "qu'il"),
         ("retenaient", "retenait"), ("internet", "Internet"), ("9000.", "9 000."), ("5000", "5 000"),
         ("proposition?", "proposition :"), ("acheté?", "acheté ?")]

BACKGROUNDS = {
    "store_gray": lambda: R.ImageBG(A + "store.jpg", pan=(0.62, 0.48), zoom=(1.25, 1.12), gray=0.85, dark=0.5),
    "store": lambda: R.ImageBG(A + "store.jpg", pan=(0.25, 0.7), zoom=(1.05, 1.15), dark=0.22),
    "office": lambda: R.ImageBG(A + "office.jpg", pan=(0.62, 0.22), zoom=(1.05, 1.15), dark=0.25),
    "board_wide": lambda: R.ImageBG(A + "boardroom.jpg", pan=(0.3, 0.5), zoom=(1.0, 1.08), dark=0.25),
    "board_close": lambda: R.ImageBG(A + "boardroom.jpg", pan=(0.5, 0.5), zoom=(1.2, 1.45), dark=0.35),
    "dead": lambda: R.ImageBG(A + "store.jpg", pan=(0.7, 0.75), zoom=(1.1, 1.3), gray=1.0, dark=0.6),
    "grad_red": lambda: R.GradBG((22, 6, 10), (70, 8, 16)),
    "grad_blue": lambda: R.GradBG((8, 14, 34), (20, 30, 70)),
    "grad_dark": lambda: R.GradBG((10, 10, 18), (30, 24, 8)),
}

SCENES = [
    (0.0, 7.7, "store_gray"),
    (7.7, 16.6, "store"),
    (16.6, 24.2, "office"),
    (24.2, 34.0, "board_wide"),
    (34.0, 45.7, "board_close"),
    (45.7, 50.0, "grad_red"),
    (50.0, 52.6, "dead"),
    (52.6, 56.9, "grad_blue"),
    (56.9, 63.5, "grad_dark"),
    (63.5, 68.0, "grad_blue"),
]

SFX = [("hit", 1.0), ("hit", 38.15), ("hit", 51.55)] + [("whoosh", t - 0.2) for t in
                                                        (7.7, 16.6, 24.2, 45.7, 50.0, 52.6, 56.9, 63.5)]


def millions(v):
    return R.fmt_int(v)


def overlays(c, t):
    # 0 — accroche
    R.pill(c, "L'ERREUR À 250 MILLIARDS", 0.15, t, y=420, color=R.YELLOW, out_t=7.4)
    R.big_number(c, 0.25, t, 50_000_000, millions, "pour racheter Netflix", suffix=" $", y=700, dur=0.7,
                 out_t=5.3)
    if 1.0 <= t < 5.6:
        R.stamp(c, "REFUSÉ", 1.0, t, y=1050, size=120)
    R.big_number(c, 5.8, t, 1, lambda v: "1", "seul magasin restant", y=740, dur=0.01, out_t=7.4)
    # 1 — l'empire Blockbuster
    R.pill(c, "ÉTATS-UNIS · ANNÉE 2000", 8.2, t, y=420, out_t=16.3)
    R.big_number(c, 15.2, t, 9000, R.fmt_int, "magasins dans le monde", prefix="+ ", y=740, dur=0.9, out_t=16.3)
    # 2 — la start-up Netflix
    R.pill(c, "NETFLIX · DES DVD PAR LA POSTE", 17.0, t, y=420, out_t=23.9)
    R.big_number(c, 21.3, t, 300_000, R.fmt_int, "abonnés", y=720, dur=0.8, out_t=23.9)
    R.pill(c, "−57 millions $ de pertes cette année-là", 22.9, t, y=990, color=(255, 120, 120),
           bg=(20, 0, 0, 190), out_t=23.9)
    # 3 — Dallas
    R.pill(c, "REED HASTINGS & MARC RANDOLPH", 25.7, t, y=420, out_t=28.0)
    R.pill(c, "DIRECTION : DALLAS, TEXAS", 28.1, t, y=420, out_t=33.7)
    R.big_number(c, 32.6, t, 50, lambda v: f"{int(round(v))} M$", "« Rachetez-nous »", y=740, dur=0.5,
                 out_t=33.7)
    # 4 — le refus
    R.pill(c, "JOHN ANTIOCO · PDG DE BLOCKBUSTER", 35.3, t, y=420, out_t=45.4)
    if 38.15 <= t < 39.8:
        R.stamp(c, "REFUSÉ", 38.15, t, y=760)
    R.quote(c, "La folie Internet est très exagérée.", 39.8, t, y=760, out_t=42.3)
    # 5 — le streaming
    R.play_icon(c, 45.9, t, y=700, out_t=49.7)
    R.pill(c, "2007 · NETFLIX LANCE LE STREAMING", 48.6, t, y=950, color=R.WHITE, bg=(0, 0, 0, 170), out_t=49.7)
    # 6 — la faillite
    R.big_number(c, 50.1, t, 2010, lambda v: str(int(round(v))), None, color=R.WHITE, y=560, dur=0.6, out_t=52.3)
    R.falling_chart(c, 50.3, t, y=930, out_t=52.3)
    if 51.55 <= t < 52.6:
        R.stamp(c, "FAILLITE", 51.55, t, y=760)
    # 7 — le dernier magasin
    R.pin(c, 53.9, t, "Bend, Oregon", "le dernier Blockbuster au monde", y=760, out_t=56.9)
    # 8 — la valeur de Netflix
    R.pill(c, "ET NETFLIX AUJOURD'HUI ?", 57.0, t, y=420, out_t=63.2)
    R.big_number(c, 58.6, t, 250, lambda v: f"{int(round(v))} Mds $", "valeur de Netflix en bourse", color=R.GREEN,
                 prefix="+", y=700, dur=1.4, out_t=61.2)
    R.big_number(c, 61.5, t, 5000, R.fmt_int, "le prix refusé", prefix="× ", color=R.YELLOW, y=720, dur=0.8,
                 out_t=63.2)
    # 9 — appel à commenter
    if t >= 63.7:
        p = R.ease_out_back((t - 63.7) / 0.4)
        spr = R.text_sprite("Et toi ?", R.F_BIG, R.YELLOW, stroke=10)
        s2 = spr.resize((max(1, int(spr.width * p)), max(1, int(spr.height * p))))
        c.alpha_composite(s2, (int(R.W / 2 - s2.width / 2), int(700 - s2.height / 2)))
        R.pill(c, "Tu aurais acheté Netflix ?", 64.6, t, y=880, color=R.WHITE, bg=(0, 0, 0, 170))
    R.arrow_down(c, 66.2, t, y=1480)
