# Green-screen keyer for Hassan's setup: green/teal cloth, uneven light, grey or light clothes.
# FFmpeg's chromakey also removes grey clothes here; this keys on "green with almost no red" instead.
# usage: python3 scripts/greenscreen.py <in.mp4> <out.mov|still.png> [--ss t] [--t dur] [--left px] [--size 1920x1080]
#   .mov -> ProRes 4444 with alpha; .png -> one frame.   --left: source pixels at the left edge that are not cloth
import argparse, os, subprocess, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom, binary_opening, label
ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--ss", type=float, default=0); ap.add_argument("--t", type=float, default=0)
ap.add_argument("--left", type=int, default=0); ap.add_argument("--size", default="1920x1080")
ap.add_argument("--fps", type=int, default=30); ap.add_argument("--lo", type=float, default=0.24); ap.add_argument("--hi", type=float, default=0.62)
a = ap.parse_args()
W, H = map(int, a.size.split("x"))
still = a.out.endswith(".png")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RVM = os.path.join(ROOT, "models/rvm.onnx")              # person matting: removes the dark shadow on the cloth
sess = None
if os.path.exists(RVM):
    import onnxruntime as ort
    sess = ort.InferenceSession(RVM, providers=["CPUExecutionProvider"]); rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
def person(f):
    global rec
    src = (f / 255).transpose(2, 0, 1)[None].astype(np.float32)
    _, pha, *rec = sess.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": np.array([0.5], np.float32)})
    return pha[0, 0]
w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", a.src],
                               capture_output=True, text=True).stdout.strip().split("x")[:2])

def matte(f):
    """f: float rgb at source size -> alpha 0..1 (1 = person)"""
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    k = (g - r) / (g + 12)                                   # cloth ~0.8, skin / grey / black ~0
    al = 1 - np.clip((gaussian_filter(k, 0.6) - a.lo) / (a.hi - a.lo), 0, 1)
    if a.left: al[:, :a.left] = 0
    lab, n = label(binary_opening(al > 0.5, iterations=2))    # keep only the person (largest blob), drop specks
    if n:
        big = 1 + np.argmax(np.bincount(lab.ravel())[1:])
        near = gaussian_filter((lab == big).astype(np.float32), 5) > 0.02
        al = al * near
    if sess is not None:
        # near-black pixels (shadow vs hair/beard) can't be told apart by colour: trust the model there
        p = person(f); dark = np.clip((62 - f.max(-1)) / 22, 0, 1); dark = gaussian_filter(dark, 1)
        al = al * (1 - dark) + np.minimum(al, p) * dark
    return al
def despill(f):
    f = f.copy(); lim = np.maximum(f[..., 0], f[..., 2] * 0.5 + f[..., 0] * 0.5)
    f[..., 1] = np.minimum(f[..., 1], lim * 1.02); return f

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(a.ss), "-i", a.src] + (["-frames:v", "1"] if still else ["-t", str(a.t)] if a.t else []) +
                       ["-r", str(a.fps), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = None if still else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(a.fps), "-i", "-",
       "-vf", f"scale={W}:{H}:flags=lanczos", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-qscale:v", "9", a.out], stdin=subprocess.PIPE)
n = 0
while True:
    buf = dec.stdout.read(w * h * 3)
    if len(buf) < w * h * 3: break
    f = np.frombuffer(buf, np.uint8).reshape(h, w, 3).astype(np.float32)
    out = np.dstack([np.clip(despill(f), 0, 255), matte(f) * 255]).astype(np.uint8)
    if still: Image.fromarray(out).resize((W, H), Image.LANCZOS).save(a.out); break
    enc.stdin.write(out.tobytes()); n += 1
if enc: enc.stdin.close(); enc.wait(); print(n, "frames ->", a.out)
