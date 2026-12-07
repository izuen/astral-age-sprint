#!/usr/bin/env python3
"""Astral Age Sprint: build a 60s vertical pilot video, fully procedural.

Everything is original: nebula skies, chrome geometry, glowing sigils and a
hooded traveller, drawn frame by frame with numpy + PIL; the synth-pad
soundtrack is synthesised from sine waves. No borrowed footage, art or music.

Outputs (in this directory):
  video.mp4   - 1080x1920 H.264 + AAC, 60 seconds
  audio.wav   - the synthesised soundtrack (intermediate)
  keyframes.jpg - the 8-still judging sheet, made with the kit's exact commands
"""
import math
import os
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 540, 960          # render size; ffmpeg upscales to 1080x1920
FPS = 24
DUR = 60                 # seconds, inside the 30-90s window
NFRAMES = FPS * DUR
SHOT = 12                # seconds per shot, 5 shots
SR = 44100

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(20261207)

# ---------------------------------------------------------------- sky setup
# Vertical base gradient: deep indigo top -> violet -> magenta -> teal bottom.
TOP = np.array([10, 6, 34], dtype=np.float64)
MID = np.array([64, 16, 96], dtype=np.float64)
BOT = np.array([8, 42, 66], dtype=np.float64)

# Nebula blobs: (x, y, sigma, colour, drift, pulse phase)
BLOBS = []
for _ in range(16):
    BLOBS.append((
        rng.uniform(0, W), rng.uniform(0, H),
        rng.uniform(70, 220),
        np.array([rng.uniform(40, 190), rng.uniform(10, 90),
                  rng.uniform(120, 235)], dtype=np.float64),
        rng.uniform(-6, 6), rng.uniform(0, 6.28),
    ))

# Starfield: (x, y, radius, twinkle phase, speed)
STARS = []
for _ in range(320):
    STARS.append((
        rng.uniform(0, W), rng.uniform(0, H),
        rng.uniform(0.6, 2.0), rng.uniform(0, 6.28),
        rng.uniform(0.4, 1.6),
    ))

yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)


def sky(t):
    """Nebula background for time t (seconds). Returns float64 RGB array."""
    f = np.linspace(0, 1, H)[:, None, None]
    base = TOP[None, None, :] * (1 - f) + MID[None, None, :] * np.minimum(f * 1.6, 1)
    base = base * (1 - f) + BOT[None, None, :] * np.clip((f - 0.55) * 2.2, 0, 1)
    img = np.repeat(base, W, axis=1)
    for (bx, by, sig, col, drift, ph) in BLOBS:
        cx = bx + drift * 8 * math.sin(t * 0.05 + ph)
        cy = by + 6 * math.sin(t * 0.07 + ph * 1.7)
        g = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * sig * sig)))
        pulse = 0.75 + 0.25 * math.sin(t * 0.25 + ph)
        img += g[:, :, None] * col[None, None, :] * 0.55 * pulse
    return np.clip(img, 0, 255)


def draw_stars(im, t):
    d = ImageDraw.Draw(im, "RGBA")
    for (sx, sy, r, ph, sp) in STARS:
        b = 0.45 + 0.55 * abs(math.sin(t * sp + ph))
        v = int(120 + 135 * b)
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(v, v, min(255, v + 40), 255))
    return d


def traveller(d, cx, cy, s, rim=(110, 240, 255)):
    """Hooded traveller silhouette, s = height in px, feet at (cx, cy)."""
    w = s * 0.34
    # cloak: tapered robe
    d.polygon([
        (cx - w * 0.28, cy - s * 0.62), (cx + w * 0.28, cy - s * 0.62),
        (cx + w * 0.62, cy), (cx - w * 0.62, cy),
    ], fill=(12, 8, 28, 255))
    # shoulders + hood
    d.ellipse([cx - w * 0.30, cy - s * 0.98, cx + w * 0.30, cy - s * 0.60],
              fill=(12, 8, 28, 255))
    d.polygon([
        (cx - w * 0.30, cy - s * 0.72), (cx, cy - s * 1.00),
        (cx + w * 0.30, cy - s * 0.72),
    ], fill=(12, 8, 28, 255))
    # face shadow with two faint glowing eyes
    d.ellipse([cx - w * 0.13, cy - s * 0.86, cx + w * 0.13, cy - s * 0.68],
              fill=(4, 2, 12, 255))
    for ex in (-w * 0.055, w * 0.055):
        d.ellipse([cx + ex - 2, cy - s * 0.79, cx + ex + 2, cy - s * 0.76],
                  fill=(150, 240, 255, 255))
    # cyan rim light on the cloak edge
    d.line([(cx - w * 0.28, cy - s * 0.62), (cx - w * 0.62, cy)],
           fill=rim + (255,), width=3)
    d.arc([cx - w * 0.30, cy - s * 0.98, cx + w * 0.30, cy - s * 0.60],
          180, 330, fill=rim + (255,), width=3)


def chrome_pyramid(d, cx, cy, s, t):
    """Floating chrome pyramid: gradient faces + bright edges."""
    pts_top = (cx, cy - s)
    pts_l = (cx - s * 0.85, cy + s * 0.55)
    pts_r = (cx + s * 0.85, cy + s * 0.55)
    pts_b = (cx, cy + s * 0.28)
    d.polygon([pts_top, pts_l, pts_b], fill=(150, 170, 205, 255))
    d.polygon([pts_top, pts_b, pts_r], fill=(70, 80, 120, 255))
    d.polygon([pts_l, pts_b, pts_r], fill=(30, 34, 60, 255))
    for a, b in [(pts_top, pts_l), (pts_top, pts_r), (pts_l, pts_r),
                 (pts_top, pts_b)]:
        d.line([a, b], fill=(190, 240, 255, 255), width=3)
    # slow bob + glow ring underneath
    gy = cy + s * 0.72 + 4 * math.sin(t * 0.9)
    d.ellipse([cx - s * 0.7, gy - 6, cx + s * 0.7, gy + 6],
              outline=(120, 230, 255, 200), width=3)


def sigil(d, cx, cy, r, t):
    """Rotating glowing rune circle."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r],
              outline=(140, 240, 255, 255), width=4)
    d.ellipse([cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78],
              outline=(200, 120, 255, 220), width=2)
    for k in range(12):
        a = t * 0.25 + k * math.pi / 6
        x1, y1 = cx + r * 0.86 * math.cos(a), cy + r * 0.86 * math.sin(a)
        x2, y2 = cx + r * 1.02 * math.cos(a), cy + r * 1.02 * math.sin(a)
        d.line([(x1, y1), (x2, y2)], fill=(160, 240, 255, 255), width=3)
        # rune tick: short cross bar
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        d.line([(mx - 8 * math.sin(a), my + 8 * math.cos(a)),
                (mx + 8 * math.sin(a), my - 8 * math.cos(a))],
               fill=(255, 190, 120, 255), width=2)
    for k in range(3):
        a = -t * 0.4 + k * 2 * math.pi / 3
        x, y = cx + r * 0.55 * math.cos(a), cy + r * 0.55 * math.sin(a)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(255, 220, 150, 255))


def text_center(d, y, s, fill, font_size=64, stroke=2):
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                               font_size)
    except OSError:
        f = ImageFont.load_default()
    bb = d.textbbox((0, 0), s, font=f)
    d.text((W / 2 - (bb[2] - bb[0]) / 2, y), s, font=f, fill=fill,
           stroke_width=stroke, stroke_fill=(10, 6, 30, 255))


def frame(i):
    t = i / FPS
    shot = min(int(t // SHOT), 4)
    st = t - shot * SHOT            # seconds inside the shot
    arr = sky(t)
    im = Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")
    d = draw_stars(im, t)
    fade = min(1.0, st / 1.0, (SHOT - st) / 1.0) if shot < 4 else min(1.0, st / 1.0, (SHOT - st) / 2.0)
    if shot == 0:
        # Opening: traveller under the stars, title fades in.
        # A shooting star streaks across early in the shot.
        if 2.0 < st < 3.2:
            p = (st - 2.0) / 1.2
            sx, sy = W * (0.15 + 0.6 * p), H * (0.10 + 0.22 * p)
            d.line([(sx, sy), (sx - 46, sy - 18)],
                   fill=(220, 240, 255, int(255 * (1 - p))), width=3)
        traveller(d, W / 2, H * 0.82, 300)
        a = int(255 * min(1.0, max(0.0, (st - 1.5) / 2.0)))
        if a > 0:
            text_center(d, H * 0.16, "ASTRAL AGE", (235, 220, 255, a), 72)
            text_center(d, H * 0.16 + 96, "a pilot in star magic",
                        (150, 230, 255, a), 30)
    elif shot == 1:
        # Chrome geometry: pyramid floats, traveller walks across.
        chrome_pyramid(d, W / 2, H * 0.34 + 10 * math.sin(t * 0.6), 120, t)
        d.ellipse([W * 0.12, H * 0.60, W * 0.88, H * 0.64],
                  outline=(120, 220, 255, 160), width=2)
        tx = W * (0.15 + 0.7 * (st / SHOT))
        traveller(d, tx, H * 0.82, 240)
        text_center(d, H * 0.86, "chrome geometry, old magic",
                    (200, 220, 255, 220), 28)
    elif shot == 2:
        # Sigil ritual: rotating rune circle, traveller kneeling before it.
        sigil(d, W / 2, H * 0.42, 190 + 8 * math.sin(t * 0.8), t)
        traveller(d, W / 2, H * 0.86, 210)
        text_center(d, H * 0.10, "the sigil wakes",
                    (220, 200, 255, 230), 34)
    elif shot == 3:
        # Close-up: traveller raises a glowing staff orb.
        traveller(d, W / 2, H * 0.78, 430)
        ox, oy = W / 2 + 95, H * 0.78 - 430 * 0.72
        d.line([(W / 2 + 60, H * 0.78 - 60), (ox, oy)],
               fill=(140, 240, 255, 255), width=6)
        glow = 26 + 6 * math.sin(t * 2.2)
        d.ellipse([ox - glow, oy - glow, ox + glow, oy + glow],
                  fill=(190, 245, 255, 255))
        d.ellipse([ox - glow * 2.1, oy - glow * 2.1,
                   ox + glow * 2.1, oy + glow * 2.1],
                  outline=(120, 230, 255, 150), width=3)
        text_center(d, H * 0.88, "one light, carried home",
                    (200, 225, 255, 220), 28)
    else:
        # Finale: traveller walks into the light; end card.
        glow = min(1.0, st / 6.0)
        d.ellipse([W / 2 - 90, H * 0.30 - 90, W / 2 + 90, H * 0.30 + 90],
                  fill=(255, 240, 200, int(90 * glow)))
        traveller(d, W / 2, H * 0.82, 260)
        a = int(255 * min(1.0, max(0.0, (st - 4.0) / 2.0)))
        if a > 0:
            text_center(d, H * 0.14, "THE JOURNEY", (240, 225, 255, a), 56)
            text_center(d, H * 0.14 + 78, "BEGINS", (150, 235, 255, a), 56)
    # 80s grade: vignette + light grain, then shot fade.
    arr = np.asarray(im).astype(np.float64)
    vx = np.linspace(-1, 1, W)[None, :, None]
    vy = np.linspace(-1, 1, H)[:, None, None]
    vig = 1 - 0.28 * np.clip(vx ** 2 + vy ** 2, 0, 1)
    arr *= vig
    arr += rng.normal(0, 3.0, arr.shape)
    arr = np.clip(arr * fade + 8 * (1 - fade), 0, 255).astype(np.uint8)
    return arr[:, :, :3].tobytes()


# ---------------------------------------------------------------- audio
def make_audio(path):
    n = SR * DUR
    tt = np.arange(n) / SR
    # Chord progression, one chord per shot: Am9 - Fmaj7 - Cmaj7 - G6 - Am9
    chords = [
        [110.0, 164.81, 196.0, 246.94, 293.66],
        [87.31, 174.61, 220.0, 261.63, 329.63],
        [130.81, 196.0, 246.94, 293.66, 329.63],
        [98.0, 146.83, 196.0, 246.94, 293.66],
        [110.0, 164.81, 196.0, 246.94, 293.66],
    ]
    sig = np.zeros(n)
    for s, chord in enumerate(chords):
        a, b = int(s * SHOT * SR), int(min((s + 1) * SHOT, DUR) * SR)
        seg = tt[a:b] - s * SHOT
        env = np.minimum(1.0, seg / 2.0) * np.minimum(1.0, (SHOT - seg) / 2.0)
        for f in chord:
            for det in (-0.4, 0.0, 0.4):
                sig[a:b] += 0.05 * env * np.sin(2 * np.pi * (f + det) * seg)
        # slow shimmer: high sine an octave up, very quiet
        sig[a:b] += 0.012 * env * np.sin(2 * np.pi * chord[0] * 4 * seg)
    # Gentle arpeggio plucks, one note every 0.75s.
    scale = [220.0, 261.63, 293.66, 329.63, 392.0, 440.0, 523.25, 587.33]
    for k in range(int(DUR / 0.75)):
        start = int(k * 0.75 * SR)
        f = scale[(k * 3 + 1) % len(scale)]
        ln = int(0.7 * SR)
        e = np.exp(-np.arange(ln) / (SR * 0.18))
        sig[start:start + ln] += 0.10 * e * np.sin(2 * np.pi * f *
                                                  np.arange(ln) / SR)
    sig /= np.max(np.abs(sig)) * 1.15
    stereo = np.stack([sig, sig * 0.96], axis=1)
    pcm = (np.clip(stereo, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return path


def main():
    audio = os.path.join(HERE, "audio.wav")
    make_audio(audio)
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "pipe:0",
        "-i", audio,
        "-vf", "scale=1080:1920",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
        "-preset", "medium", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "128k", "-shortest",
        os.path.join(HERE, "video.mp4"),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(NFRAMES):
        proc.stdin.write(frame(i))
        if (i + 1) % 240 == 0:
            print(f"frame {i + 1}/{NFRAMES}", flush=True)
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise SystemExit(f"ffmpeg failed: {proc.returncode}")
    print("video.mp4 written")


if __name__ == "__main__":
    main()
