# Carrousel TikTok n°1 : Blockbuster aurait pu racheter Netflix pour 50 M$ (DA papier, 0 crédit)
import os, sys, math
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/business/ep08")
import slides as S
K = S.K
from slides_riche import Pen, INK, RED, GRN, SAND, SAND2, BLUE, BLUE2, PINK, YEL, LGRN, GREY, GREY2, WHITE, SHAD, F
OUT = "/home/claude/business/carousels/c01"; os.makedirs(OUT, exist_ok=True)
N = 8
MUTE = (150, 144, 134)

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) / 2 > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]

def block(p, text, y, size=78, col=INK, weight="InterDisplay-Black.otf", maxw=780, lh=1.18, hl=None):
    f = F(weight, size)
    lines = wrap(p.d, text, f, maxw)
    for i, ln in enumerate(lines):
        yy = y + i * size * lh
        if hl:  # mots en couleur
            x = 540 - p.d.textlength(ln, font=f) / 4
            for w in ln.split():
                c = hl.get(w.strip(",.…:"), col)
                p.text((x, yy), w, f, c, "lm"); x += p.d.textlength(w + " ", font=f) / 2
        else:
            p.text((540, yy), ln, f, col)
    return y + len(lines) * size * lh

def header(p, n):
    p.text((90, 150), "REVERS", F("InterDisplay-Black.otf", 34), INK, "lm")
    p.line([(90, 180), (150, 180)], RED, 5)
    p.text((990, 150), f"{n}/{N}", F("Inter-SemiBold.otf", 30), MUTE, "rm")

def swipe(p):
    p.text((540, 1560), "Glisse", F("Inter-SemiBold.otf", 36), MUTE, "rm")
    p.line([(560, 1560), (640, 1560)], MUTE, 5); p.line([(620, 1542), (642, 1560), (620, 1578)], MUTE, 5)

def save(p, n):
    p.im.resize((1080, 1920), Image.LANCZOS).save(f"{OUT}/slide_{n}.jpg", quality=93)

# 1 — accroche
p = Pen(); header(p, 1)
y = block(p, "En 2000, Blockbuster aurait pu racheter Netflix pour", 380, 74)
p.text((540, y + 90), "50 M$", F("InterDisplay-Black.otf", 230), RED)
block(p, "Il a dit non.", y + 300, 80)
S.envelope(p, 540, 1260, 260); S.disc(p, 540, 1150, 70); S.envelope(p, 540, 1260, 260)
swipe(p); save(p, 1)

# 2 — Blockbuster géant
p = Pen(); header(p, 2)
y = block(p, "En 2000, Blockbuster est le roi de la location de films.", 360, 72)
block(p, "9 000 magasins dans le monde.", y + 40, 72, hl={"9": RED, "000": RED})
S.storefront(p, 540, 1380, 520, 440)
swipe(p); save(p, 2)

# 3 — Netflix minuscule
p = Pen(); header(p, 3)
y = block(p, "Netflix, c'est une petite start-up qui envoie des DVD par la poste…", 360, 70)
block(p, "et qui perd de l'argent.", y + 30, 70, hl={"perd": RED})
S.envelope(p, 440, 1180, 300); S.disc(p, 440, 1060, 80); S.envelope(p, 440, 1180, 300)
for k in range(3): p.line([(700 + k * 50, 1080 + k * 40), (700 + k * 50, 1140 + k * 40)], RED, 7)
p.poly([(670, 1240), (790, 1240), (730, 1300)], fill=RED, c=INK, w=4)
swipe(p); save(p, 3)

# 4 — l'offre
p = Pen(); header(p, 4)
y = block(p, "Ses fondateurs filent à Dallas proposer un deal au patron de Blockbuster :", 360, 66)
block(p, "racheter Netflix pour 50 millions de dollars.", y + 30, 66, hl={"50": RED, "millions": RED})
S.tag(p, 540, 1220, 2.0, YEL)
p.text((520, 1220), "50 M$", F("InterDisplay-Black.otf", 70), INK)
swipe(p); save(p, 4)

# 5 — le refus
p = Pen(); header(p, 5)
y = block(p, "Le patron de Blockbuster les trouve trop petits.", 360, 72)
block(p, "D'après les fondateurs, ils ont failli être renvoyés en riant.", y + 30, 60, weight="Inter-SemiBold.otf", col=(70, 66, 60))
for (x, yy, w, col) in [(420, 1120, 300, PINK), (680, 1260, 260, BLUE)]:
    p.rect(x - w / 2, yy - 80, x + w / 2, yy + 80, 44, INK, 5, fill=col)
    p.text((x, yy), "HA HA", F("InterDisplay-Black.otf", 64), INK)
swipe(p); save(p, 5)

# 6 — la chute
p = Pen(); header(p, 6)
block(p, "2010 : Blockbuster fait faillite.", 380, 84, hl={"faillite": RED})
p.rect(150, 650, 930, 1380, 30, INK, 5, fill=WHITE)
pts = [(200, 900), (330, 820), (460, 760), (560, 740), (640, 780), (720, 950), (800, 1180), (870, 1320)]
p.line(pts[:4], INK, 7); p.line(pts[3:], RED, 7); p.circle(870, 1320, 16, None, 0, fill=RED)
swipe(p); save(p, 6)

# 7 — aujourd'hui
p = Pen(); header(p, 7)
y = block(p, "Aujourd'hui, Netflix compte plus de 325 millions d'abonnés.", 360, 68, hl={"325": GRN, "millions": GRN})
block(p, "Et il ne reste qu'un seul magasin Blockbuster au monde.", y + 30, 60, weight="Inter-SemiBold.otf", col=(70, 66, 60))
x0, y0, x1, y1 = S.tv(p, 380, 1180, 380); S.play(p, 380, (y0 + y1) / 2, 60, GRN)
S.storefront(p, 790, 1330, 280, 340)
swipe(p); save(p, 7)

# 8 — appel à l'action (flèche vers le « + » de l'avatar)
p = Pen(); header(p, 8)
block(p, "Et toi, tu aurais accepté l'offre ?", 380, 84)
block(p, "Réponds en commentaire", 620, 52, weight="Inter-SemiBold.otf", col=(70, 66, 60))
p.circle(540, 840, 90, INK, 6, fill=PINK)  # cœur = like
hx, hy = 540, 850
p.poly([(hx, hy + 50), (hx - 60, hy - 5), (hx - 55, hy - 40), (hx - 25, hy - 50), (hx, hy - 25), (hx + 25, hy - 50), (hx + 55, hy - 40), (hx + 60, hy - 5)], fill=RED, c=INK, w=4)
block(p, "Abonne-toi : une histoire business vraie chaque jour.", 960, 54)
pts = [(520 + 380 * (i / 40), 1215 - 117 * math.sin((i / 40) * math.pi / 2) ** 0.7) for i in range(41)]
for i in range(0, 40, 3): p.line(pts[i:i + 2], RED, 8)
p.line([(860, 1072), (897, 1098), (860, 1124)], RED, 8)
save(p, 8)

sheet = Image.new("RGB", (4 * 270 + 50, 2 * 480 + 30), (250, 249, 246))
for i in range(N):
    im = Image.open(f"{OUT}/slide_{i + 1}.jpg").resize((270, 480))
    sheet.paste(im, (10 + (i % 4) * 280, 10 + (i // 4) * 490))
sheet.save(f"{OUT}/planche.jpg", quality=90); print("ok")
