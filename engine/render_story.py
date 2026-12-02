#!/usr/bin/env python3
"""Rendu d'une vidéo « histoire business » 1080x1920 à partir d'un épisode Python (scènes + incrustations)
et des timings mot à mot de la voix off.

Usage : python3 render_story.py <dossier_episode> [--frames t1,t2,...] [--nosubs]
Le dossier contient : episode.py (SCENES, OVERLAYS, FIXES), words.json, assets/voice.mp3, assets/*.jpg
"""
import json, math, os, re, subprocess, sys, wave, importlib.util, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps

W, H, FPS = 1080, 1920, 30
FD = "/usr/share/fonts/opentype/inter/"
F = lambda name, size: ImageFont.truetype(FD + name, size)
F_SUB = F("Inter-Black.otf", 82)
F_BIG = F("Inter-Black.otf", 150)
F_MED = F("Inter-ExtraBold.otf", 64)
F_SMALL = F("Inter-Bold.otf", 44)
YELLOW = (255, 214, 10)
RED = (239, 45, 60)
GREEN = (52, 211, 120)
WHITE = (255, 255, 255)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_out_back(x):
    x = clamp(x)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def ease_in_out(x):
    x = clamp(x)
    return 3 * x * x - 2 * x * x * x


# ---------------------------------------------------------------- mots / sous-titres
def load_words(path, fixes):
    raw = json.load(open(path, encoding="utf-8"))
    # fusion des morceaux d'apostrophe (« d » + « 'acheter ») et de la ponctuation isolée
    words = []
    for w in raw:
        t = w["w"]
        glue = re.match(r"^[.,]\w", t) is not None  # « Pets » + « .com », « 1 » + « ,2 »
        if words and (t.startswith("'") or t.startswith("-") or glue or t in {"?", "!", ":", ";", ","}):
            words[-1]["w"] += ("\u202f" + t) if t in {"?", "!", ":", ";"} else t
            words[-1]["e"] = w["e"]
        else:
            words.append(dict(w))
    # nombres coupés (« 300 » + « 000 »)
    out = []
    for w in words:
        if out and re.fullmatch(r"0{3}[.,]?", w["w"]) and re.fullmatch(r"\d{1,3}", out[-1]["w"]):
            out[-1]["w"] += " " + w["w"]
            out[-1]["e"] = w["e"]
        else:
            out.append(w)
    seen = {}
    for w in out:
        orig = w["w"]
        n = seen.get(orig, 0)
        seen[orig] = n + 1
        for f in fixes:
            a, b = f[0], f[1]
            # (a, b) = toutes les occurrences ; (a, b, k) = seulement la k-ième (0 = première)
            if orig == a and (len(f) == 2 or f[2] == n):
                w["w"] = b
                break
    return out


def chunk_words(words, max_chars=16, max_words=3):
    chunks, cur = [], []
    for w in words:
        txt = " ".join(x["w"] for x in cur + [w])
        if cur and (len(txt) > max_chars or len(cur) >= max_words or w["s"] - cur[-1]["e"] > 0.45):
            chunks.append(cur)
            cur = []
        cur.append(w)
        if re.search(r"[.?!…]$", w["w"]):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    res = []
    for i, c in enumerate(chunks):
        end = c[-1]["e"] + 0.25
        if i + 1 < len(chunks):
            end = min(end, chunks[i + 1][0]["s"])
        res.append((c[0]["s"], end, c))
    return res


# --- sous-titres « phrases propres » (demande du 02/12) : jamais un mot seul, jamais un bout de phrase orphelin
FUNC = {"de", "du", "des", "la", "le", "les", "l'", "un", "une", "à", "au", "aux", "en", "et", "ou", "qui", "que",
        "qu'", "ce", "se", "sa", "son", "ses", "pour", "par", "sur", "dans", "avec", "d'", "n'", "ne", "y", "il",
        "ils", "est", "a", "mais", "plus", "très", "tu", "te", "on", "c'est"}


def _bare(w):
    return re.sub(r"[^\w'’]", "", w.lower())


def chunk_phrases(words, max_chars=26, min_words=2):
    # 1) propositions coupées sur la ponctuation
    clauses, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[,.:;?!…]$", w["w"]):
            clauses.append(cur)
            cur = []
    if cur:
        clauses.append(cur)
    # 2) une proposition d'un seul mot se colle à sa voisine (« Londres, 1999. », « Novembre 1999, le site… »)
    merged = []
    i = 0
    while i < len(clauses):
        c = clauses[i]
        if sum(len(x["w"].split("-")) for x in c) < min_words and i + 1 < len(clauses) and not re.search(r"[.?!…]$", c[-1]["w"]):
            clauses[i + 1] = c + clauses[i + 1]
        elif sum(len(x["w"].split("-")) for x in c) < min_words and merged:
            merged[-1] = merged[-1] + c
        else:
            merged.append(c)
        i += 1
    # 3) découpe équilibrée des propositions longues (programmation dynamique)
    def cost(part):
        txt = " ".join(x["w"] for x in part)
        k = 0.0
        nw = sum(len(x["w"].split("-")) for x in part)  # « Abonne-toi » compte pour 2 mots
        if nw < min_words:
            k += 100
        if len(txt) > max_chars:
            k += (len(txt) - max_chars) * 1.5 + (100 if len(txt) > 34 else 0)  # au-delà : 2 lignes max
        last = _bare(part[-1]["w"])
        if last in FUNC or re.match(r"^(qu|d|l|n|c|s)'\w{0,4}$", last):
            k += 12
        if re.fullmatch(r"\d+", part[-1]["w"]):  # jamais « 25 » séparé de « millions »
            k += 25
        if re.search(r"[,.:;?!…]$", part[-1]["w"]):
            k -= 2
        return k + 4 + abs(len(txt) - 18) * 0.08
    out = []
    for c in merged:
        n = len(c)
        best = [(0.0, [])] + [(1e9, None)] * n
        for j in range(1, n + 1):
            for i0 in range(max(0, j - 6), j):
                if best[i0][1] is None:
                    continue
                v = best[i0][0] + cost(c[i0:j])
                if v < best[j][0]:
                    best[j] = (v, best[i0][1] + [(i0, j)])
        out += [c[a:b] for a, b in best[n][1]]
    res = []
    for i, c in enumerate(out):
        end = c[-1]["e"] + 0.3
        if i + 1 < len(out):
            end = min(end, out[i + 1][0]["s"])
        res.append((c[0]["s"], end, c))
    return res


def chunk_from_phrases(words, phrases):
    """Sous-titres écrits à la main par l'épisode (SUB_PHRASES) : on aligne chaque phrase sur les mots de la voix."""
    norm = lambda x: re.sub(r"[\W_]", "", x.lower())
    out, i = [], 0
    for ph in phrases:
        target, acc, part = norm(ph), "", []
        while i < len(words) and len(acc) < len(target):
            acc += norm(words[i]["w"])
            part.append(words[i])
            i += 1
        if acc != target:
            raise ValueError(f"sous-titre mal aligné : « {ph} » ≠ « {' '.join(x['w'] for x in part)} »")
        out.append((ph, part))
    if i != len(words):
        raise ValueError("mots non couverts : " + " ".join(x["w"] for x in words[i:]))
    res = []
    for k, (ph, c) in enumerate(out):
        end = c[-1]["e"] + 0.3
        if k + 1 < len(out):
            end = min(end, out[k + 1][1][0]["s"])
        res.append((c[0]["s"], end, ph))
    return res


_sub_cache = {}


def text_sprite(txt, font, fill, stroke=8, shadow=True):
    key = (txt, font.size, fill, stroke)
    if key in _sub_cache:
        return _sub_cache[key]
    asc, desc = font.getmetrics()
    pad = 30 + stroke
    wd = int(font.getlength(txt)) + pad * 2
    ht = asc + desc + pad * 2
    im = Image.new("RGBA", (wd, ht), (0, 0, 0, 0))
    pos = (pad, pad + asc)
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pos[0], pos[1] + 8), txt, font=font, fill=(0, 0, 0, 160), anchor="ls",
                                stroke_width=stroke, stroke_fill=(0, 0, 0, 160))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(im).text(pos, txt, font=font, fill=fill, anchor="ls", stroke_width=stroke, stroke_fill=(0, 0, 0))
    _sub_cache[key] = im
    return im


SUB_CX = 480  # centre des sous-titres, décalé à gauche (calibrage du 02/12)


def draw_subtitle(canvas, chunks, t, y_center=1330):
    for s, e, ws in chunks:
        if s <= t < e:
            p = ease_out_back((t - s) / 0.18)
            space = F_SUB.getlength(" ") + 26
            widths = [F_SUB.getlength(w["w"]) for w in ws]
            total = sum(widths) + space * (len(ws) - 1)
            # zone sûre : à gauche de la colonne de boutons TikTok (x < 880)
            scale = min(1.0, 760 / total)
            x = SUB_CX - total * scale / 2
            for w, wd in zip(ws, widths):
                active = w["s"] <= t + 0.03
                current = w["s"] <= t + 0.03 < w["e"] + 0.08
                col = YELLOW if current else (WHITE if active else (225, 225, 225))
                spr = text_sprite(w["w"], F_SUB, col)
                sc = scale * (0.85 + 0.15 * p) * (1.08 if current else 1.0)
                if abs(sc - 1) > 0.01:
                    spr = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.BILINEAR)
                cx = x + wd * scale / 2
                canvas.alpha_composite(spr, (int(cx - spr.width / 2), int(y_center - spr.height / 2)))
                x += (wd + space) * scale
            return


# ---------------------------------------------------------------- style « v2 » (test du 02/12, issu de l'analyse de la niche)
STYLE2 = False
F_SUB2 = None
SUB_COLORS = {}  # mot (minuscule, sans ponctuation) -> couleur ; défini par l'épisode


def _key(w):
    return re.sub(r"[^\w$€%]", "", w.lower())


def draw_subtitle_v2(canvas, chunks, t, y_center=1310):
    """1 à 2 mots, plus gros, couleur selon le sens (vert = gain, rouge = perte), sinon blanc."""
    for s, e, ws in chunks:
        if s <= t < e:
            p = ease_out_back((t - s) / 0.16)
            space = F_SUB2.getlength(" ") + 24
            widths = [F_SUB2.getlength(w["w"]) for w in ws]
            total = sum(widths) + space * (len(ws) - 1)
            scale = min(1.0, 760 / total)
            x = SUB_CX - total * scale / 2
            for w, wd in zip(ws, widths):
                col = SUB_COLORS.get(_key(w["w"]), WHITE)
                if col == WHITE and re.search(r"\d", w["w"]):
                    col = YELLOW
                spr = text_sprite(w["w"], F_SUB2, col, stroke=10)
                sc = scale * (0.8 + 0.2 * p)
                if abs(sc - 1) > 0.01:
                    spr = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.BILINEAR)
                cx = x + wd * scale / 2
                canvas.alpha_composite(spr, (int(cx - spr.width / 2), int(y_center - spr.height / 2)))
                x += (wd + space) * scale
            return


def title_box(canvas, text, t, t_end=3.4, y=330):
    """Titre d'ouverture : boîte blanche, texte noir, 1 à 2 lignes, visible dès la 1re image."""
    if t > t_end + 0.3:
        return
    fade = 1 - clamp((t - t_end) / 0.3)
    f = F("Inter-ExtraBold.otf", 58)
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if f.getlength(test) > 760 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = test
    lines.append(cur)
    lh = 72
    bw = max(f.getlength(l) for l in lines) + 70
    bh = lh * len(lines) + 44
    box = Image.new("RGBA", (int(bw), int(bh)), (0, 0, 0, 0))
    d = ImageDraw.Draw(box)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=26, fill=(255, 255, 255, int(250 * fade)))
    for i, l in enumerate(lines):
        d.text((bw / 2, 22 + lh * i + lh / 2), l, font=f, fill=(12, 12, 16, int(255 * fade)), anchor="mm")
    canvas.alpha_composite(box, (int(SUB_CX - bw / 2), int(y)))


# ---------------------------------------------------------------- fonds
class ImageBG:
    def __init__(self, path, pan=(0.2, 0.8), zoom=(1.08, 1.18), gray=0.0, dark=0.35, warm=None, pan_y=0.5):
        im = Image.open(path).convert("RGB")
        if gray:
            g = ImageOps.grayscale(im).convert("RGB")
            im = Image.blend(im, g, gray)
        self.src = im
        self.pan, self.zoom, self.dark, self.pan_y = pan, zoom, dark, pan_y
        # dégradé assombrissant (haut et bas) pour la lisibilité
        grad = np.zeros((H, 1), np.float32)
        y = np.linspace(0, 1, H)[:, None]
        grad = np.clip(0.55 * (1 - y / 0.25), 0, 1) + np.clip(0.75 * (y - 0.55) / 0.45, 0, 1)
        a = np.clip(grad + dark, 0, 0.92) * 255
        self.shade = Image.fromarray(np.repeat(a, W, axis=1).astype(np.uint8))
        self.black = Image.new("RGBA", (W, H), (5, 5, 12, 255))

    def frame(self, p):
        sw, sh = self.src.size
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * ease_in_out(p)
        if sw / sh >= W / H:
            ch = sh / z
            cw = ch * W / H
        else:
            cw = sw / z
            ch = cw * H / W
        cx = sw * (self.pan[0] + (self.pan[1] - self.pan[0]) * ease_in_out(p))
        cx = clamp(cx, cw / 2, sw - cw / 2)
        cy = clamp(sh * self.pan_y, ch / 2, sh - ch / 2)
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        im = self.src.resize((W, H), Image.BILINEAR, box=box).convert("RGBA")
        ov = self.black.copy()
        ov.putalpha(self.shade)
        return Image.alpha_composite(im, ov)


class GradBG:
    def __init__(self, top=(14, 12, 28), bottom=(40, 8, 18)):
        t = np.linspace(0, 1, H)[:, None, None]
        g = np.array(top, float) * (1 - t) + np.array(bottom, float) * t
        base = Image.fromarray(np.repeat(g, W, axis=1).astype(np.uint8)).convert("RGBA")
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse((-150, 450, 1230, 1450), fill=top[:0] + (255, 255, 255, 18))
        self.base = Image.alpha_composite(base, glow.filter(ImageFilter.GaussianBlur(120)))

    def frame(self, p):
        return self.base.copy()


# ---------------------------------------------------------------- incrustations
def stamp(canvas, txt, t0, t, color=RED, y=820, angle=-12, size=150):
    dt = t - t0
    if dt < 0:
        return
    p = ease_out(dt / 0.22)
    sc = 1.9 - 0.9 * p
    font = F("Inter-Black.otf", size)
    tw = font.getlength(txt)
    pad = 40
    im = Image.new("RGBA", (int(tw + pad * 2 + 20), int(size * 1.45 + 20)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, im.width - 10, im.height - 10), radius=24, outline=color + (255,), width=14)
    d.text((im.width / 2, im.height / 2), txt, font=font, fill=color + (255,), anchor="mm")
    im = im.rotate(angle, expand=True, resample=Image.BICUBIC)
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR)
    a = im.split()[3].point(lambda v: int(v * clamp(p * 1.4)))
    im.putalpha(a)
    canvas.alpha_composite(im, (int(W / 2 - im.width / 2), int(y - im.height / 2)))


def big_number(canvas, t0, t, value, fmt, label, color=YELLOW, y=700, dur=1.1, prefix="", suffix="",
               label_color=WHITE, out_t=None):
    dt = t - t0
    if dt < 0 or (out_t is not None and t > out_t + 0.3):
        return
    fade = 1 - (clamp((t - out_t) / 0.3) if out_t is not None else 0)
    p = ease_out(dt / dur)
    v = value * p
    txt = prefix + fmt(v) + suffix
    pop = ease_out_back(dt / 0.35)
    spr = text_sprite(txt, F_BIG, color, stroke=10)
    sc = 0.6 + 0.4 * pop
    sc = min(sc, 960 / spr.width * 1.0) if spr.width * sc > 960 else sc
    s2 = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.BILINEAR)
    if fade < 1:
        s2.putalpha(s2.split()[3].point(lambda a: int(a * fade)))
    canvas.alpha_composite(s2, (int(W / 2 - s2.width / 2), int(y - s2.height / 2)))
    if label:
        lp = ease_out((dt - 0.2) / 0.3)
        if lp > 0:
            ls = text_sprite(label, F_MED, label_color, stroke=7)
            ls = ls.copy()
            ls.putalpha(ls.split()[3].point(lambda a: int(a * lp * fade)))
            canvas.alpha_composite(ls, (int(W / 2 - ls.width / 2), int(y + 110 + 20 * (1 - lp))))


def fmt_int(v):
    return f"{int(round(v)):,}".replace(",", " ")


def pill(canvas, txt, t0, t, y=380, color=(255, 255, 255), bg=(0, 0, 0, 150), out_t=None):
    dt = t - t0
    if dt < 0 or (out_t is not None and t > out_t + 0.3):
        return
    fade = 1 - (clamp((t - out_t) / 0.3) if out_t is not None else 0)
    p = ease_out(dt / 0.35) * fade
    tw = F_SMALL.getlength(txt)
    im = Image.new("RGBA", (int(tw + 70), 86), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 85), radius=43, fill=bg[:3] + (int(bg[3] * p),))
    d.text((im.width / 2, 43), txt, font=F_SMALL, fill=color + (int(255 * p),), anchor="mm")
    canvas.alpha_composite(im, (int(W / 2 - im.width / 2), int(y - 43 + 25 * (1 - p))))


def quote(canvas, txt, t0, t, y=760, out_t=None):
    dt = t - t0
    if dt < 0 or (out_t is not None and t > out_t + 0.3):
        return
    fade = 1 - (clamp((t - out_t) / 0.3) if out_t is not None else 0)
    p = ease_out(dt / 0.4) * fade
    font = F("Inter-ExtraBold.otf", 66)
    lines, cur = [], ""
    for w in txt.split():
        if font.getlength((cur + " " + w).strip()) > 800:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    lh = 84
    bh = len(lines) * lh + 110
    im = Image.new("RGBA", (920, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 919, bh - 1), radius=36, fill=(255, 255, 255, int(235 * p)))
    d.text((50, 0), "“", font=F("Inter-Black.otf", 160), fill=RED + (int(255 * p),))
    for i, l in enumerate(lines):
        d.text((460, 70 + i * lh + lh / 2), l, font=font, fill=(20, 20, 30, int(255 * p)), anchor="mm")
    canvas.alpha_composite(im, (int(W / 2 - 460), int(y - bh / 2 + 30 * (1 - p))))


def pin(canvas, t0, t, label, sub, y=720, out_t=None):
    dt = t - t0
    if dt < 0 or (out_t is not None and t > out_t):
        return
    p = ease_out_back(dt / 0.45)
    S = 2
    size = 220
    im = Image.new("RGBA", (size * S, int(size * 1.35) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = size * S * 0.36
    cx = size * S / 2
    d.ellipse((cx - r, 20, cx + r, 20 + 2 * r), fill=RED + (255,))
    d.polygon([(cx - r * 0.82, 20 + r * 1.45), (cx, im.height - 10), (cx + r * 0.82, 20 + r * 1.45)], fill=RED + (255,))
    d.ellipse((cx - r * 0.42, 20 + r * 0.58, cx + r * 0.42, 20 + r * 1.42), fill=(255, 255, 255, 255))
    im = im.resize((int(size * p), int(size * 1.35 * p)), Image.LANCZOS) if p > 0.02 else None
    bounce = -abs(math.sin(dt * 3.2)) * 18 * clamp(dt - 0.5)
    if im:
        canvas.alpha_composite(im, (int(W / 2 - im.width / 2), int(y - im.height + bounce)))
    lp = ease_out((dt - 0.25) / 0.35)
    if lp > 0:
        a = text_sprite(label, F_MED, WHITE, stroke=7).copy()
        a.putalpha(a.split()[3].point(lambda v: int(v * lp)))
        canvas.alpha_composite(a, (int(W / 2 - a.width / 2), y + 30))
        b = text_sprite(sub, F_SMALL, (210, 210, 220), stroke=5).copy()
        b.putalpha(b.split()[3].point(lambda v: int(v * lp)))
        canvas.alpha_composite(b, (int(W / 2 - b.width / 2), y + 125))


def arrow_down(canvas, t0, t, y=1520, out_t=None):
    dt = t - t0
    if dt < 0:
        return
    p = ease_out(dt / 0.3)
    bob = 18 * math.sin(dt * 6)
    d = ImageDraw.Draw(canvas)
    cx = W / 2
    yy = y + bob
    col = YELLOW + (int(255 * p),)
    d.polygon([(cx - 60, yy), (cx + 60, yy), (cx, yy + 70)], fill=col)
    d.rectangle((cx - 18, yy - 70, cx + 18, yy), fill=col)


# Cible du bouton « s'abonner » (avatar + « + ») dans la colonne de droite de TikTok,
# calibrée le 02/12/2026 sur une capture iPhone en mode spectateur : la vidéo est
# agrandie (x1,22) et rognée d'environ 53 px de chaque côté ; avatar ≈ (957, 1069).
# Zone sûre pour le texte : x 60 → 880, y 150 → 1650 (au-delà : boutons et légende TikTok).
FOLLOW_TARGET = (957, 1095)  # entre le centre de l'avatar (y≈1068) et le « + » (y≈1119)
FOLLOW_RADIUS = 52            # rayon de l'avatar à l'écran, en pixels vidéo


def _catmull(pts, n=30):
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2
                                    + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def _resample(path, step=2.0):
    out = [path[0]]
    acc = 0.0
    for a, b in zip(path, path[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        while seg > 0 and acc + seg >= step:
            u = (step - acc) / seg
            a = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
            out.append(a)
            seg = math.hypot(b[0] - a[0], b[1] - a[1])
            acc = 0.0
        acc += seg
    return out


def arrow_follow(canvas, t0, t, color=None, draw_time=0.7):
    """Flèche « s'abonner » style C (validé le 02/12) : courbe en pointillés qui arrive à
    l'horizontale sur l'avatar. Animation : les tirets se dessinent, puis défilent vers le
    bouton pendant que la pointe fait un petit rebond."""
    dt = t - t0
    if dt < 0:
        return
    color = color or YELLOW
    nudge = 10 * max(0.0, math.sin(max(0.0, dt - draw_time) * 6))  # rebond vers l'avatar
    tip = (FOLLOW_TARGET[0] - FOLLOW_RADIUS - 10 + nudge, FOLLOW_TARGET[1])
    way = [(500, 1255), (565, 1165), (660, 1115), (780, 1096), tip]
    path = _resample(_catmull(way), 2.0)
    head, r0, r1 = 58, 7, 11
    body = path[:-10]
    N = len(body)
    shown = int(N * ease_out(dt / draw_time))
    march = int(max(0.0, dt - draw_time) * 40)  # les tirets avancent vers le bouton
    ang = math.atan2(path[-1][1] - path[-8][1], path[-1][0] - path[-8][0])
    S = 2
    for pass_ in ("shadow", "main"):
        im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        fill = (0, 0, 0, 170) if pass_ == "shadow" else color + (255,)
        extra = 6 if pass_ == "shadow" else 0
        for k in range(shown):
            if ((k - march) // 9) % 2:
                continue
            q = body[k]
            r = r0 + (r1 - r0) * k / max(1, N - 1) + extra
            d.ellipse(((q[0] - r) * S, (q[1] - r) * S, (q[0] + r) * S, (q[1] + r) * S), fill=fill)
        if shown >= N - 1:
            for sg in (1, -1):
                a = ang + math.pi - sg * math.radians(38)
                e = (tip[0] + head * math.cos(a), tip[1] + head * math.sin(a))
                wdt = 2 * r1 + 2 * extra
                d.line([(tip[0] * S, tip[1] * S), (e[0] * S, e[1] * S)], fill=fill, width=int(wdt * S))
                for q in (tip, e):
                    rr = wdt / 2
                    d.ellipse(((q[0] - rr) * S, (q[1] - rr) * S, (q[0] + rr) * S, (q[1] + rr) * S), fill=fill)
        im = im.resize((W, H), Image.LANCZOS)
        if pass_ == "shadow":
            im = im.filter(ImageFilter.GaussianBlur(6))
        canvas.alpha_composite(im)

def falling_chart(canvas, t0, t, y=760, out_t=None):
    dt = t - t0
    if dt < 0 or (out_t is not None and t > out_t + 0.3):
        return
    fade = 1 - (clamp((t - out_t) / 0.3) if out_t is not None else 0)
    p = ease_out(dt / 1.2)
    S = 2
    w, h = 760, 380
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(0, 0.25), (0.15, 0.18), (0.3, 0.1), (0.42, 0.14), (0.55, 0.3), (0.68, 0.5), (0.8, 0.72), (1.0, 0.95)]
    n = max(2, int(len(pts) * p) + 1)
    seg = [(x * w * S, y_ * h * S) for x, y_ in pts[:n]]
    if p < 1 and n <= len(pts):
        # interpolation du dernier segment
        k = len(pts) * p - (n - 1)
        if n < len(pts):
            x0, y0 = pts[n - 1]
            x1, y1 = pts[n]
            seg.append(((x0 + (x1 - x0) * clamp(k)) * w * S, (y0 + (y1 - y0) * clamp(k)) * h * S))
    d.line(seg, fill=RED + (int(255 * fade),), width=18 * S // 2, joint="curve")
    ex, ey = seg[-1]
    d.ellipse((ex - 16 * S, ey - 16 * S, ex + 16 * S, ey + 16 * S), fill=RED + (int(255 * fade),))
    im = im.resize((w, h), Image.LANCZOS)
    canvas.alpha_composite(im, (int(W / 2 - w / 2), int(y - h / 2)))


def play_icon(canvas, t0, t, y=700, out_t=None):
    dt = t - t0
    if dt < 0 or (out_t is not None and t > out_t + 0.3):
        return
    fade = 1 - (clamp((t - out_t) / 0.3) if out_t is not None else 0)
    p = ease_out_back(dt / 0.45)
    r = int(150 * p)
    if r < 4:
        return
    S = 2
    im = Image.new("RGBA", (r * 2 * S, r * 2 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, r * 2 * S - 1, r * 2 * S - 1), fill=(255, 255, 255, int(40 * fade)),
              outline=(255, 255, 255, int(255 * fade)), width=10 * S)
    c = r * S
    d.polygon([(c - r * S * 0.32, c - r * S * 0.45), (c - r * S * 0.32, c + r * S * 0.45), (c + r * S * 0.5, c)],
              fill=(255, 255, 255, int(255 * fade)))
    im = im.resize((r * 2, r * 2), Image.LANCZOS)
    canvas.alpha_composite(im, (int(W / 2 - r), int(y - r)))


# ---------------------------------------------------------------- grain + vignette
def make_grain(seed=1):
    rnd = np.random.default_rng(seed)
    return [Image.fromarray((rnd.normal(0, 9, (H // 2, W // 2)) + 128).clip(0, 255).astype(np.uint8)).resize((W, H))
            for _ in range(6)]


# ---------------------------------------------------------------- musique de fond + bruitages
def synth_music(total, sr=44100, seed=4):
    n = int(total * sr)
    t = np.arange(n) / sr
    out = np.zeros(n)
    f = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = [45, 41, 48, 43]  # Am F C G (basses)
    bar = 2.4
    for k in range(int(total / bar) + 2):
        s0 = int(k * bar * sr)
        if s0 >= n:
            break
        root = prog[k % 4]
        L = min(int(bar * 1.4 * sr), n - s0)
        tt = np.arange(L) / sr
        env = np.minimum(tt / 0.6, 1) * np.exp(-tt / 3.0)
        for m in (root + 12, root + 19, root + 24, root + 28 if k % 4 in (0,) else root + 27):
            out[s0:s0 + L] += 0.035 * env * np.sin(2 * np.pi * f(m) * tt + 0.3 * np.sin(2 * np.pi * 0.3 * tt))
        out[s0:s0 + L] += 0.07 * env * np.sin(2 * np.pi * f(root) * tt)
        # pulsation (croches)
        for j in range(8):
            a0 = s0 + int(j * bar / 8 * sr)
            La = min(int(0.12 * sr), n - a0)
            if La <= 0:
                continue
            ta = np.arange(La) / sr
            out[a0:a0 + La] += (0.05 if j % 2 == 0 else 0.03) * np.exp(-ta / 0.03) * np.sin(2 * np.pi * f(root + 24) * ta)
    fade = np.clip(np.minimum(t / 1.0, (total - t) / 1.5), 0, 1)
    out *= fade
    return out / (np.abs(out).max() + 1e-9)


def hit(sr=44100, dur=0.5, seed=0):
    rnd = np.random.default_rng(seed)
    n = int(dur * sr)
    tt = np.arange(n) / sr
    thump = np.sin(2 * np.pi * (90 - 50 * tt / dur) * tt) * np.exp(-tt / 0.12)
    noise = rnd.normal(0, 1, n) * np.exp(-tt / 0.05) * 0.3
    return (thump + noise) * 0.9


def whoosh(sr=44100, dur=0.45, seed=1):
    rnd = np.random.default_rng(seed)
    n = int(dur * sr)
    tt = np.arange(n) / sr
    env = np.sin(np.pi * tt / dur) ** 2
    x = rnd.normal(0, 1, n)
    # filtre passe-bas progressif simple
    y = np.zeros(n)
    a = 0.0
    for i in range(n):
        k = 0.02 + 0.25 * (i / n)
        a += k * (x[i] - a)
        y[i] = a
    return y * env * 1.2


def build_audio(ep_dir, total, sfx_times, music_db=-29):  # -29 dB = musique à 50 % (demande du 01/12)
    voice = os.path.join(ep_dir, "assets", "voice.mp3")
    vwav = os.path.join(ep_dir, WORK, "voice44.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", voice, "-ac", "1", "-ar", "44100", vwav], check=True)
    with wave.open(vwav) as wf:
        v = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
    sr = 44100
    n = int(total * sr)
    mix = np.zeros(n)
    vv = v[:n]
    mix[:len(vv)] += vv
    music = synth_music(total) * (10 ** (music_db / 20))
    # ducking léger : la musique baisse quand la voix parle
    env = np.convolve(np.abs(np.pad(vv, (0, n - len(vv)))), np.ones(4410) / 4410, mode="same")
    duck = 1 - 0.35 * np.clip(env / 0.05, 0, 1)
    mix += music * duck
    for kind, tt in sfx_times:
        if kind != "hit":
            continue  # plus de bruit de transition
        s = hit() * 0.18
        i0 = int(tt * sr)
        L = min(len(s), n - i0)
        if L > 0:
            mix[i0:i0 + L] += s[:L]
    peak = np.abs(mix).max()
    mix = mix / peak * 0.89
    out = os.path.join(ep_dir, WORK, "mix.wav")
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(out, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return out


# ---------------------------------------------------------------- principal
NOSUBS = False
WORK = "work"  # dossier de travail ; "work_v2" pour la version --v2 (rendus en parallèle)


def main():
    ep_dir = sys.argv[1]
    global NOSUBS
    NOSUBS = "--nosubs" in sys.argv  # test : vidéo sans sous-titres
    global STYLE2, F_SUB2, SUB_COLORS
    STYLE2 = "--v2" in sys.argv  # test : nouvelle ouverture + sous-titres v2
    global WORK
    WORK = "work_v2" if STYLE2 else "work"
    F_SUB2 = F("Inter-Black.otf", 108)
    spec = importlib.util.spec_from_file_location("episode", os.path.join(ep_dir, "episode.py"))
    ep = importlib.util.module_from_spec(spec)
    sys.modules["render_story"] = sys.modules[__name__]
    spec.loader.exec_module(ep)
    words = load_words(os.path.join(ep_dir, "words.json"), ep.FIXES)
    chunks = chunk_words(words, 12, 2) if STYLE2 else chunk_words(words)
    SUB_COLORS = getattr(ep, "SUB_COLORS", {})
    total = ep.TOTAL
    os.makedirs(os.path.join(ep_dir, WORK), exist_ok=True)
    grains = make_grain()
    bgs = {k: v() for k, v in ep.BACKGROUNDS.items()}

    def frame_at(t):
        for (s, e, bgk) in ep.SCENES:
            if s <= t < e:
                p = (t - s) / (e - s)
                canvas = bgs[bgk].frame(p)
                # fondu au noir court entre scènes
                fin = clamp((t - s) / 0.18)
                if fin < 1:
                    blk = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - fin))))
                    canvas = Image.alpha_composite(canvas, blk)
                break
        else:
            canvas = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        ep.overlays(canvas, t)
        if STYLE2 and getattr(ep, "TITLE", None):
            title_box(canvas, ep.TITLE, t)
        if not NOSUBS:
            (draw_subtitle_v2 if STYLE2 else draw_subtitle)(canvas, chunks, t)
        g = grains[int(t * FPS) % len(grains)]
        rgb = canvas.convert("RGB")
        rgb = Image.blend(rgb, Image.merge("RGB", (g, g, g)), 0.06)
        return rgb

    if "--frames" in sys.argv:
        for x in sys.argv[sys.argv.index("--frames") + 1].split(","):
            T = float(x)
            p = os.path.join(ep_dir, WORK, f"preview_{T:05.2f}.jpg")
            frame_at(T).save(p, quality=90)
            print(p)
        return

    files = []
    for si, (s, e, _) in enumerate(ep.SCENES):
        f0, f1 = int(round(s * FPS)), int(round(e * FPS))
        final = os.path.join(ep_dir, WORK, f"scene_{si:02d}.mp4")
        tmp = os.path.join(ep_dir, WORK, f"scene_{si:02d}.tmp.mp4")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast",
               "-pix_fmt", "yuv420p", "-r", str(FPS), tmp]
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for fi in range(f0, f1):
            pr.stdin.write(frame_at(fi / FPS).tobytes())
        pr.stdin.close()
        if pr.wait() != 0:
            sys.exit(f"échec scène {si}")
        os.replace(tmp, final)
        files.append(final)
        print(f"scène {si + 1}/{len(ep.SCENES)}", flush=True)
    lst = os.path.join(ep_dir, WORK, "list.txt")
    open(lst, "w").writelines(f"file '{os.path.abspath(f)}'\n" for f in files)
    silent = os.path.join(ep_dir, WORK, "video.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent],
                   check=True)
    mix = build_audio(ep_dir, total, ep.SFX)
    out = os.path.join(ep_dir, ep.OUTPUT)
    if NOSUBS:
        out = out.replace(".mp4", "_sans-sous-titres.mp4")
    if STYLE2:
        out = out.replace(".mp4", "_v2.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", silent, "-i", mix, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out],
                   check=True)
    print("OK", out)


if __name__ == "__main__":
    main()
