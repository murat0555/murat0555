#!/usr/bin/env python3
"""Original Instagram Reels — only customer's real products (Dahua cam + NVR)."""

from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path("/agent/repos/murat0555/reels")
ORIG = ROOT / "batch-install-home" / "orig"
SRC = ROOT / "batch-install-home" / "src"
BRAND = ROOT / "brand"
AUDIO = ROOT / "audio" / "bed.m4a"
WORK = ROOT / "batch_work_orig"
REPO_OUT = ROOT / "batch-install-home"
ART_OUT = Path("/opt/cursor/artifacts/sahin-bilisim-reels/batch-install-home")

W, H = 1080, 1920
WHITE = (250, 248, 244)
MUTED = (200, 195, 188)
RED = (180, 36, 42)  # brand-aligned
CREAM = (245, 236, 220)

FONT_SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FONT_SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"


def fnt(kind: str, size: int):
    return ImageFont.truetype({"serif": FONT_SERIF, "sans": FONT_SANS, "sansb": FONT_SANS_B}[kind], size)


def load(path: Path) -> Image.Image:
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    scale = max(W / sw, H / sh)
    nw, nh = int(sw * scale), int(sh * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left, top = (nw - W) // 2, (nh - H) // 2
    return im.crop((left, top, left + W, top + H))


def grade(im: Image.Image, bright=0.78, contrast=1.12) -> Image.Image:
    im = ImageEnhance.Brightness(im).enhance(bright)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for y in range(H):
        t = abs(y - H / 2) / (H / 2)
        a = int(110 * (0.15 + 0.85 * t**1.1))
        d.line([(0, y), (W, y)], fill=(12, 10, 8, a))
    return Image.alpha_composite(im.convert("RGBA"), overlay)


def watermark(base: Image.Image, emblem: Image.Image, opacity=0.38) -> Image.Image:
    ew = int(W * 1.05)
    eh = int(ew * emblem.height / emblem.width)
    em = emblem.resize((ew, eh), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(0.5))
    if em.mode != "RGBA":
        em = em.convert("RGBA")
    arr = np.array(em).astype(np.float32)
    lum = arr[:, :, :3].mean(axis=2)
    arr[:, :, 3] = np.clip((lum - 10) / 180.0, 0, 1) * 255 * opacity
    em = Image.fromarray(arr.astype(np.uint8), "RGBA")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(em, ((W - ew) // 2, int(H * 0.38 - eh / 2)), em)
    return Image.alpha_composite(base, layer)


def shadow_text(d, text, font, xy, fill=WHITE):
    x, y = xy
    d.text((x + 2, y + 3), text, font=font, fill=(0, 0, 0, 200))
    d.text((x, y), text, font=font, fill=fill)


def block_bottom(base, title, sub, end=False):
    plate = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plate)
    start = 980 if not end else 700
    for y in range(start, H):
        a = int(230 * ((y - start) / (H - start)) ** 0.55)
        pd.line([(0, y), (W, y)], fill=(10, 8, 7, a))
    base = Image.alpha_composite(base, plate)
    d = ImageDraw.Draw(base, "RGBA")
    y = 1180 if not end else 860
    # red accent tick
    d.rectangle([W // 2 - 70, y - 28, W // 2 + 70, y - 22], fill=RED)
    font_t = fnt("serif", 58 if not end else 62)
    bb = d.textbbox((0, 0), title, font=font_t)
    tw = bb[2] - bb[0]
    shadow_text(d, title, font_t, ((W - tw) // 2, y))
    y += (bb[3] - bb[1]) + 18
    font_s = fnt("sans", 32)
    bb = d.textbbox((0, 0), sub, font=font_s)
    tw = bb[2] - bb[0]
    shadow_text(d, sub, font_s, ((W - tw) // 2, y), MUTED)
    return base


def block_top(base, title, sub):
    plate = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plate)
    for y in range(0, 520):
        a = int(190 * (1 - y / 520))
        pd.line([(0, y), (W, y)], fill=(10, 8, 7, a))
    base = Image.alpha_composite(base, plate)
    d = ImageDraw.Draw(base, "RGBA")
    d.rectangle([W // 2 - 70, 150, W // 2 + 70, 156], fill=RED)
    font_t = fnt("serif", 56)
    bb = d.textbbox((0, 0), title, font=font_t)
    tw = bb[2] - bb[0]
    shadow_text(d, title, font_t, ((W - tw) // 2, 180))
    font_s = fnt("sans", 32)
    bb = d.textbbox((0, 0), sub, font=font_s)
    tw = bb[2] - bb[0]
    shadow_text(d, sub, font_s, ((W - tw) // 2, 260), MUTED)
    return base


def draw_contact(base: Image.Image) -> Image.Image:
    d = ImageDraw.Draw(base, "RGBA")
    y = 1180
    items = [
        ("Darıca / Kocaeli", fnt("sansb", 36), RED),
        ("0542 400 95 25", fnt("sansb", 38), WHITE),
        ("sahinbilisim.net", fnt("sans", 32), MUTED),
    ]
    for text, font, fill in items:
        bb = d.textbbox((0, 0), text, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x = (W - tw) // 2
        d.text((x + 2, y + 2), text, font=font, fill=(0, 0, 0, 180))
        d.text((x, y), text, font=font, fill=fill)
        y += th + 18
    y += 28
    cta = "DM · Teklif Alın"
    font = fnt("sans", 34)
    bb = d.textbbox((0, 0), cta, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, pad_y = 36, 16
    cx = W // 2
    top, bot = y - pad_y, y + th + pad_y
    if bot > 1580:
        shift = bot - 1580
        top -= shift
        y -= shift
        bot -= shift
    d.rounded_rectangle(
        [cx - tw // 2 - pad_x, top, cx + tw // 2 + pad_x, bot],
        radius=10,
        outline=RED,
        width=3,
    )
    d.text((cx - tw // 2, y), cta, font=font, fill=WHITE)
    return base


SCENES = [
    # Real product photos first — authenticity
    {
        "file": SRC / "01a26cc4-907d-7831-885a-60f369fb6e13.jpg",
        "title": "Bu kamera",
        "sub": "Sizin gönderdiğiniz ürün",
        "layout": "top",
        "bright": 0.82,
        "motion": "in",
        "zend": 1.1,
        "dur": 4.2,
    },
    {
        "file": SRC / "01a26cc4-8ebf-77c1-9c86-12ea747f42a3.jpg",
        "title": "Kurulum paketi",
        "sub": "Bullet kamera · hazır montaj",
        "layout": "bottom",
        "bright": 0.8,
        "motion": "right",
        "zend": 1.12,
        "dur": 4.4,
    },
    {
        "file": ORIG / "orig-mount-close.jpg",  # may be .jpg from generator
        "title": "Eve montaj",
        "sub": "Saçak altına profesyonel vida",
        "layout": "bottom",
        "bright": 0.72,
        "motion": "up",
        "zend": 1.14,
        "dur": 5.0,
        "fallback": ORIG / "scene_house_installed.jpg",
    },
    {
        "file": SRC / "01a26cc4-9241-76ed-8327-b47a1ba2f6e5.jpg",
        "title": "Kayıt cihazı",
        "sub": "Dahua NVR — sizin ürününüz",
        "layout": "top",
        "bright": 0.78,
        "motion": "left",
        "zend": 1.1,
        "dur": 4.6,
    },
    {
        "file": ORIG / "scene_nvr_4u.jpg",
        "title": "4U kabinet",
        "sub": "NVR kabinet içinde montajlı",
        "layout": "bottom",
        "bright": 0.92,
        "motion": "in",
        "zend": 1.06,
        "dur": 5.2,
    },
    {
        "file": ORIG / "scene_house_installed.jpg",
        "title": "ŞAHİN BİLİŞİM",
        "sub": "Güvenli Hayat Teknolojileri",
        "layout": "end",
        "bright": 0.7,
        "motion": "in",
        "zend": 1.08,
        "dur": 6.6,
    },
]


def resolve_file(scene) -> Path:
    p = scene["file"]
    if p.exists():
        return p
    # try jpg/png swap
    for alt in [p.with_suffix(".jpg"), p.with_suffix(".png")]:
        if alt.exists():
            return alt
    fb = scene.get("fallback")
    if fb and fb.exists():
        return fb
    raise FileNotFoundError(p)


def compose(scene, emblem) -> Image.Image:
    path = resolve_file(scene)
    bg = grade(load(path), bright=scene.get("bright", 0.78))
    base = watermark(bg, emblem)
    layout = scene["layout"]
    if layout == "top":
        base = block_top(base, scene["title"], scene["sub"])
    elif layout == "bottom":
        base = block_bottom(base, scene["title"], scene["sub"])
    elif layout == "end":
        base = block_bottom(base, scene["title"], scene["sub"], end=True)
        base = draw_contact(base)
    return base.convert("RGB")


def render_clip(frame: Path, out: Path, dur: float, zend: float, motion: str):
    n = int(dur * 30)
    z = f"min(1+({zend}-1)*on/{n},{zend})"
    if motion == "right":
        x, y = f"(iw-ow/zoom)*on/{n}", "(ih-oh/zoom)/2"
    elif motion == "left":
        x, y = f"(iw-ow/zoom)*(1-on/{n})", "(ih-oh/zoom)/2"
    elif motion == "up":
        x, y = "(iw-ow/zoom)/2", f"(ih-oh/zoom)*(1-on/{n})"
    else:
        x, y = "(iw-ow/zoom)/2", "(ih-oh/zoom)/2"
    vf = f"scale=1250:2222,zoompan=z='{z}':x='{x}':y='{y}':d={n}:s=1080x1920:fps=30,format=yuv420p"
    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", str(frame),
        "-vf", vf, "-t", str(dur), "-r", "30",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "18",
        str(out),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])


def assemble(clips, durs, out_mp4, fade=0.45):
    offsets, s = [], 0.0
    for i in range(len(durs) - 1):
        s += durs[i]
        offsets.append(s - fade * (i + 1))
    inputs = []
    for c in clips:
        inputs += ["-i", str(c)]
    inputs += ["-i", str(AUDIO)]
    parts, prev = [], "[0:v]"
    for i, off in enumerate(offsets):
        out = f"[v{i}]" if i < len(offsets) - 1 else "[vout]"
        parts.append(f"{prev}[{i+1}:v]xfade=transition=fade:duration={fade}:offset={off:.3f}{out}")
        prev = f"[v{i}]"
    parts.append(
        f"[{len(clips)}:a]volume=1.05,afade=t=in:st=0:d=0.5,afade=t=out:st=28.5:d=1.4[aout]"
    )
    cmd = [
        "ffmpeg", "-y", *inputs, "-filter_complex", "; ".join(parts),
        "-map", "[vout]", "-map", "[aout]", "-t", "30",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "18", "-r", "30",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out_mp4),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:])


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    REPO_OUT.mkdir(parents=True, exist_ok=True)
    ART_OUT.mkdir(parents=True, exist_ok=True)
    emblem = Image.open(BRAND / "emblem_original_circle.png").convert("RGBA")

    clips, durs = [], []
    for i, scene in enumerate(SCENES):
        frame = WORK / f"f_{i:02d}.jpg"
        compose(scene, emblem).save(frame, quality=94)
        clip = WORK / f"c_{i:02d}.mp4"
        render_clip(frame, clip, scene["dur"], scene["zend"], scene["motion"])
        clips.append(clip)
        durs.append(scene["dur"])
        print(f"scene {i+1}/{len(SCENES)} ok — {resolve_file(scene).name}")

    name = "sahin-reels-06-eve-montaj.mp4"
    out_repo = REPO_OUT / name
    assemble(clips, durs, out_repo)
    (ART_OUT / name).write_bytes(out_repo.read_bytes())

    caption = """Bu ürünlerle kurulum böyle olur. 📹

ŞAHİN BİLİŞİM — Profesyonel Montaj
Güvenli Hayat Teknolojileri

• Dahua bullet kamera
• NVR kayıt cihazı
• 4U kabinet montajı
• Eve / işyerine uygulamalı kurulum

Keşif ve teklif için DM 📩

📍 Darıca / Kocaeli
📞 0542 400 95 25
🌐 sahinbilisim.net

#ŞahinBilişim #KameraSistemleri #CCTV #NVR #4UKabinet #Darıca #Kocaeli #Gebze #GüvenlikSistemleri #Montaj #DM #TeklifAl
"""
    (REPO_OUT / "CAPTION.txt").write_text(caption, encoding="utf-8")
    (ART_OUT / "CAPTION.txt").write_text(caption, encoding="utf-8")
    print("DONE", out_repo, out_repo.stat().st_size)


if __name__ == "__main__":
    main()
