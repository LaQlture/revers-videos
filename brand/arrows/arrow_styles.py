"""Styles de flèche « s'abonner » (essais esthétiques)."""
import math, sys
sys.argv = ["x"]
sys.path.insert(0, "/home/claude/business")
import render_story as R
from PIL import Image, ImageDraw, ImageFilter

S = 2


def catmull(pts, n=30):
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(pts[-1])
    return out


def resample(path, step=2.0):
    out = [path[0]]
    acc = 0
    for a, b in zip(path, path[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        while acc + seg >= step:
            u = (step - acc) / seg
            a = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
            out.append(a)
            seg = math.hypot(b[0] - a[0], b[1] - a[1])
            acc = 0
        acc += seg
    return out


def chevron(d, tip, ang, size, width, fill):
    for s in (1, -1):
        a = ang + math.pi - s * math.radians(38)
        e = (tip[0] + size * math.cos(a), tip[1] + size * math.sin(a))
        d.line([(tip[0] * S, tip[1] * S), (e[0] * S, e[1] * S)], fill=fill, width=int(width * S))
        for q in (tip, e):
            r = width / 2
            d.ellipse(((q[0] - r) * S, (q[1] - r) * S, (q[0] + r) * S, (q[1] + r) * S), fill=fill)


def draw_arrow(layer, waypoints, style="taper", color=R.YELLOW, r0=5, r1=13, head=58, dotted=False):
    path = resample(catmull(waypoints), 2.0)
    tip = path[-1]
    ang = math.atan2(path[-1][1] - path[-8][1], path[-1][0] - path[-8][0])
    body = path[:-int(head * 0.35 / 2)]
    for pass_ in ("shadow", "main"):
        im = Image.new("RGBA", (R.W * S, R.H * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        fill = (0, 0, 0, 170) if pass_ == "shadow" else color + (255,)
        extra = 6 if pass_ == "shadow" else 0
        N = len(body)
        for i, q in enumerate(body):
            if dotted and (i // 9) % 2:
                continue
            r = r0 + (r1 - r0) * (i / max(1, N - 1)) + extra
            d.ellipse(((q[0] - r) * S, (q[1] - r) * S, (q[0] + r) * S, (q[1] + r) * S), fill=fill)
        chevron(d, tip, ang, head, 2 * r1 + 2 * extra, fill)
        im = im.resize((R.W, R.H), Image.LANCZOS)
        if pass_ == "shadow":
            im = im.filter(ImageFilter.GaussianBlur(6))
        layer.alpha_composite(im)


T = (R.FOLLOW_TARGET[0] - R.FOLLOW_RADIUS - 10, R.FOLLOW_TARGET[1])
STYLES = {
    "A": dict(waypoints=[(470, 1250), (590, 1215), (660, 1140), (615, 1075), (560, 1110), (600, 1170), (720, 1135), (820, 1100), T]),
    "B": dict(waypoints=[(440, 1265), (520, 1235), (640, 1170), (760, 1112), T]),
    "C": dict(waypoints=[(500, 1255), (565, 1165), (660, 1115), (780, 1096), T], dotted=True, r0=7, r1=11),
}
