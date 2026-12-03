# Netflix / Qwikster — version « images Canva » (ancienne DA photo) avec la même voix v4 et les sous-titres en phrases
import os, sys, re, subprocess, colorsys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import slides as SL
R = SL.M.R
W, H, FPS = 1080, 1920, 30
TOTAL = SL.ep.TOTAL
OUT = os.path.join(HERE, "revers07_netflix_canva.mp4")
A = os.path.join(HERE, "canva") + "/"
WORK = os.path.join(HERE, "work_canva"); os.makedirs(WORK, exist_ok=True)
FI = "/usr/share/fonts/opentype/inter/"
def F(n, s): return ImageFont.truetype(FI + n, int(s))
WHITE, BLACK = (255, 255, 255), (0, 0, 0)
RED, GRN, YEL = (240, 64, 74), (70, 215, 130), (255, 214, 10)

def load(name):
    return Image.open(A + name).convert("RGB")

IMG = {k: load(f"img{k:02d}.png") for k in range(1, 13)}

def split_screen():  # deux offres séparées : enveloppe en haut, télé en bas
    top = IMG[3].resize((W, int(IMG[3].height * W / IMG[3].width))).crop((0, 500, W, 500 + H // 2))
    bot = IMG[4].resize((W, int(IMG[4].height * W / IMG[4].width))).crop((0, 250, W, 250 + H // 2))
    im = Image.new("RGB", (W, H)); im.paste(top, (0, 0)); im.paste(bot, (0, H // 2))
    d = ImageDraw.Draw(im); d.rectangle((0, H // 2 - 6, W, H // 2 + 6), fill=RED)
    return im

# (image, zoom début, zoom fin, centre x, centre y) — centre en fraction de l'image
SHOTS = [
    (1, 1.00, 1.08, .5, .45), (2, 1.05, 1.15, .45, .55), (3, 1.00, 1.08, .5, .5), (4, 1.00, 1.06, .5, .45),
    (3, 1.35, 1.45, .62, .68), (4, 1.45, 1.55, .5, .3), (5, 1.00, 1.08, .5, .5), ("split", 1.0, 1.04, .5, .5),
    (6, 1.00, 1.08, .5, .5), (6, 1.40, 1.55, .55, .7), (7, 1.00, 1.08, .45, .45), (5, 1.40, 1.50, .5, .55),
    (8, 1.00, 1.08, .5, .5), (7, 1.50, 1.65, .75, .65), (7, 1.30, 1.40, .4, .35), (1, 1.30, 1.40, .5, .6),
    (9, 1.00, 1.10, .5, .45), (10, 1.00, 1.08, .5, .5), (8, 1.40, 1.50, .5, .6), (5, 1.15, 1.05, .5, .45),
    (4, 1.00, 1.08, .5, .4), (12, 1.00, 1.10, .5, .5), (6, 1.15, 1.25, .45, .45), (1, 1.15, 1.20, .5, .5),
]
SRC = {k: v for k, v in IMG.items()}; SRC["split"] = split_screen()

def shot_frame(i, k):
    key, z0, z1, cx, cy = SHOTS[i]
    src = SRC[key]
    z = z0 + (z1 - z0) * k
    sw, sh = src.size
    base = max(W / sw, H / sh)  # couvre 1080x1920
    cw, ch = W / (base * z), H / (base * z)
    x0 = min(max(cx * sw - cw / 2, 0), sw - cw); y0 = min(max(cy * sh - ch / 2, 0), sh - ch)
    return src.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

# assombrissement + dégradé bas pour la lisibilité des sous-titres
grad = np.zeros((H, W, 1), np.float32)
for y in range(H):
    grad[y] = 0.72 + 0.28 * (1 - min(1, max(0, (y - 900) / 500)) * 0.6) if y > 900 else 0.78
GRAD = grad

def darken(im):
    a = np.asarray(im).astype(np.float32) * GRAD
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

SUBCOL = {"furieux": RED, "pire": RED, "seffondre": RED, "abandonné": RED, "perdus": RED, "cher": RED,
          "raison": GRN, "bien": GRN}

def subtitle_layer(txt, cy=1330, maxw=680):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    size = 80; f = F("InterDisplay-Bold.otf", size)
    words = txt.split(" ")
    if d.textlength(txt, font=f) <= maxw:
        lines = [words]
    else:
        best = min(range(1, len(words)), key=lambda k: max(d.textlength(" ".join(words[:k]), font=f), d.textlength(" ".join(words[k:]), font=f)))
        lines = [words[:best], words[best:]]
    while max(d.textlength(" ".join(l), font=f) for l in lines) > maxw and size > 56:
        size -= 4; f = F("InterDisplay-Bold.otf", size)
    for li, ln in enumerate(lines):
        y = cy + (li - (len(lines) - 1) / 2) * 96
        x = W / 2 - d.textlength(" ".join(ln), font=f) / 2
        for w in ln:
            k = re.sub(r"[^\w]", "", w.lower())
            d.text((x, y), w, font=f, fill=SUBCOL.get(k, WHITE), anchor="lm", stroke_width=8, stroke_fill=BLACK)
            x += d.textlength(w + " ", font=f)
    return L

def title_layer():
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f = F("InterDisplay-Black.otf", 112)
    w1 = d.textlength("800 000 ", font=f); wt = d.textlength("800 000 abonnés", font=f)
    d.text((W / 2 - wt / 2, 300), "800 000", font=f, fill=RED, anchor="lm", stroke_width=10, stroke_fill=BLACK)
    d.text((W / 2 - wt / 2 + w1, 300), "abonnés", font=f, fill=WHITE, anchor="lm", stroke_width=10, stroke_fill=BLACK)
    d.text((W / 2, 430), "perdus en 3 mois", font=f, fill=WHITE, anchor="mm", stroke_width=10, stroke_fill=BLACK)
    return L

TITLE = title_layer()
SUBS = [(s, e, subtitle_layer(ph)) for s, e, ph in SL.subs()]
END = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(END).text((W / 2, 940), "REVERS", font=F("InterDisplay-Black.otf", 120), fill=WHITE, anchor="mm", stroke_width=10, stroke_fill=BLACK)
PLANS = SL.PLANS

def frame(t, n):
    t0, t1, _ = PLANS[n]; k = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
    im = darken(shot_frame(n, k))
    if n > 0 and t - t0 < 0.15:
        prev = darken(shot_frame(n - 1, 1.0)); im = Image.blend(prev, im, (t - t0) / 0.15)
    c = im.convert("RGBA")
    if n == 0:
        c.alpha_composite(TITLE)
    for s0, e0, L in SUBS:
        if s0 <= t < e0:
            c.alpha_composite(L); break
    if n == len(PLANS) - 1:
        if t >= t0 + 1.2:
            c.alpha_composite(END)
        R.arrow_follow(c, t0 + 1.4, t)
    return c.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--frames":
        for ts in sys.argv[2].split(","):
            t = float(ts); n = next(i for i, (a, b, _) in enumerate(PLANS) if a <= t < b)
            frame(t, n).save(os.path.join(WORK, f"preview_{t:05.2f}.jpg"), quality=88)
        sys.exit()
    files = []
    for n, (t0, t1, _) in enumerate(PLANS):
        final = os.path.join(WORK, f"plan_{n:02d}.mp4"); tmp = final.replace(".mp4", ".tmp.mp4")
        pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                               "-i", "-", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for fi in range(int(round(t0 * FPS)), int(round(t1 * FPS))):
            pr.stdin.write(frame(fi / FPS, n).tobytes())
        pr.stdin.close(); assert pr.wait() == 0
        os.replace(tmp, final); files.append(final)
    lst = os.path.join(WORK, "list.txt"); open(lst, "w").writelines(f"file '{f}'\n" for f in files)
    silent = os.path.join(WORK, "video.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    mix = os.path.join(HERE, "work", "mix.wav")
    if not os.path.exists(mix):
        mix = R.build_audio(HERE, TOTAL, [])
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", silent, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "loudnorm=I=-14:TP=-1.5,volume=2.3dB,alimiter=limit=0.89:level=false", "-ar", "44100",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
    print("OK", OUT)
