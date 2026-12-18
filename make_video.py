"""Encode a short film from the Sculta stills.

Sculta exposes only fixed studio views, so there is no real camera to move: this
is a Ken Burns move (push-in / pull-back / dissolve) over the two rendered scales.
"""

import subprocess

import imageio_ffmpeg
from PIL import Image

W, H = 1920, 1080
FPS = 30
OUT = "out/rivendell.mp4"

WIDE = Image.open("out/rivendell_wide_iso.png").convert("RGB")
DETAIL = Image.open("out/rivendell_detail_iso.png").convert("RGB")


def ease(t):
    return t * t * (3 - 2 * t)


def crop_frame(img, zoom, cx, cy):
    """16:9 window at `zoom` around (cx, cy) as fractions of the source image."""
    sw, sh = img.size
    win_w = sw / zoom
    win_h = win_w * H / W
    if win_h > sh:
        win_h = sh
        win_w = win_h * W / H
    x0 = cx * sw - win_w / 2.0
    y0 = cy * sh - win_h / 2.0
    x0 = max(0, min(sw - win_w, x0))
    y0 = max(0, min(sh - win_h, y0))
    return img.crop((int(x0), int(y0), int(x0 + win_w), int(y0 + win_h))).resize((W, H), Image.LANCZOS)


def mix(a, b, t):
    return Image.blend(a, b, t)


def frames():
    # A: establish on the valley, pushing slowly toward the city
    for i in range(int(9.0 * FPS)):
        t = i / (9.0 * FPS - 1)
        z = 2.15 + 0.50 * ease(t)
        yield crop_frame(WIDE, z, 0.46, 0.66), 1.0

    # dissolve into the terrace close-up
    n = int(1.2 * FPS)
    for i in range(n):
        t = i / (n - 1)
        a = crop_frame(WIDE, 2.65, 0.46, 0.66)
        b = crop_frame(DETAIL, 1.34, 0.50, 0.61)
        yield mix(a, b, ease(t)), 1.0

    # B: drift in on the tower and its terraces
    for i in range(int(8.0 * FPS)):
        t = i / (8.0 * FPS - 1)
        z = 1.34 + 0.40 * ease(t)
        yield crop_frame(DETAIL, z, 0.50 + 0.03 * ease(t), 0.61), 1.0

    # dissolve back out to the whole valley
    n = int(1.2 * FPS)
    for i in range(n):
        t = i / (n - 1)
        a = crop_frame(DETAIL, 1.74, 0.53, 0.61)
        b = crop_frame(WIDE, 2.65, 0.46, 0.66)
        yield mix(a, b, ease(t)), 1.0

    # C: hold and settle on the wide shot
    for i in range(int(4.0 * FPS)):
        t = i / (4.0 * FPS - 1)
        z = 2.65 - 0.45 * ease(t)
        yield crop_frame(WIDE, z, 0.46, 0.66), 1.0


def main():
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    total = int((9.0 + 1.2 + 8.0 + 1.2 + 4.0) * FPS)
    cmd = [
        ffmpeg, "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264", "-preset", "slow", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        OUT,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    n = 0
    for img, _ in frames():
        # gentle fade in and out
        proc.stdin.write(img.tobytes())
        n += 1
    proc.stdin.close()
    err = proc.stderr.read().decode()[-1500:]
    proc.wait()
    print("frames:", n, "expected:", total)
    print("exit:", proc.returncode)
    if proc.returncode != 0:
        print(err)


main()
