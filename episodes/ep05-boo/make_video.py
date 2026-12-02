# Assemble Boo.com « illustré » : plans fixes + léger zoom + fondu crème + sous-titres en phrases + voix/musique
import os, sys, subprocess
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import slides_riche as Rr, slides_mini as M
R = M.R
W, H, FPS = 1080, 1920, 30
TOTAL = M.ep.TOTAL
OUT = os.path.join(HERE, "revers06_boo_illustre.mp4")
WORK = os.path.join(HERE, "work_ill"); os.makedirs(WORK, exist_ok=True)

subs = R.chunk_from_phrases(R.load_words(os.path.join(HERE, "words.json"), M.ep.FIXES), M.ep.SUB_PHRASES)
if getattr(M.ep, "SUB_TITLE_FIRST", False):
    subs = subs[1:]
bases = [Rr.draw_plan(fn).im.resize((W, H), Image.LANCZOS) for _, _, fn in Rr.PLANS]
layers = []
for s0, e0, ph in subs:
    p = Rr.Pen(); p.im = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); p.d = ImageDraw.Draw(p.im)
    M.subtitle(p, ph)
    layers.append((s0, e0, p.im.resize((W, H), Image.LANCZOS)))
bg = Image.new("RGB", (W, H), M.BG)

def frame(t, n):
    t0, t1, _ = Rr.PLANS[n]
    k = (t - t0) / (t1 - t0)
    z = 1.0 + 0.04 * k  # zoom lent
    b = bases[n]
    cw, ch = W / z, H / z
    im = b.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2 - 20 * k, (W + cw) / 2, (H + ch) / 2 - 20 * k))
    f = min(1.0, (t - t0) / 0.2)
    if f < 1 and n > 0:
        im = Image.blend(bg, im, f)
    for s0, e0, L in layers:
        if s0 <= t < e0:
            im.paste(L, (0, 0), L)
            break
    return im

files = []
for n, (t0, t1, _) in enumerate(Rr.PLANS):
    final = os.path.join(WORK, f"plan_{n:02d}.mp4"); tmp = final.replace(".mp4", ".tmp.mp4")
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast",
                           "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for fi in range(int(round(t0 * FPS)), int(round(t1 * FPS))):
        pr.stdin.write(frame(fi / FPS, n).tobytes())
    pr.stdin.close()
    assert pr.wait() == 0
    os.replace(tmp, final); files.append(final)
lst = os.path.join(WORK, "list.txt")
open(lst, "w").writelines(f"file '{f}'\n" for f in files)
silent = os.path.join(WORK, "video.mp4")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
mix = R.build_audio(HERE, TOTAL, [])
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", silent, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", "loudnorm=I=-14:TP=-1.5,volume=2.3dB,alimiter=limit=0.89:level=false", "-ar", "44100",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
print("OK", OUT)
