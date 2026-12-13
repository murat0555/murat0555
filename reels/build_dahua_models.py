#!/usr/bin/env python3
"""Şahin Bilişim Reels — Dahua güncel modeller (WizSense / WizColor / WizMind)."""

from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path("/agent/repos/murat0555/reels")
GEN = ROOT / "batch-dahua-models" / "generated"
ASSETS = ROOT / "batch-dahua-models" / "assets"
BRAND = ROOT / "brand"
AUDIO = ROOT / "audio" / "bed.m4a"
WORK = ROOT / "batch_work_dahua"
REPO_OUT = ROOT / "batch-dahua-models"
ART_OUT = Path("/opt/cursor/artifacts/sahin-bilisim-reels/batch-dahua-models")

W, H = 1080, 1920
WHITE = (242, 244, 246)
MUTED = (168, 174, 182)
RED = (196, 28, 34)
ANTHRACITE = (18, 20, 24)

FONT_SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FONT_SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"


def fnt(kind: str, size: int):
    return ImageFont.truetype(
        {"serif": FONT_SERIF, "sans": FONT_SANS, "sansb": FONT_SANS_B}[kind], size
    )


def load(path: Path) -> Image.Image:
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    scale = max(W / sw, H / sh)
    nw, nh = int(sw * scale), int(sh * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left, top = (nw - W) // 2, (nh - H) // 2
    return im.crop((left, top, left + W, top + H))


def grade(im: Image.Image, bright=0.74, contrast=1.18) -> Image.Image:
    im = ImageEnhance.Brightness(im).enhance(bright)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    # cool anthracite vignette
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for y in range(H):
        t = abs(y - H / 2) / (H / 2)
        a = int(130 * (0.12 + 0.88 * t**1.15))
        d.line([(0, y), (W, y)], fill=(10, 12, 16, a))
    return Image.alpha_composite(im.convert("RGBA"), overlay)


def watermark(base: Image.Image, emblem: Image.Image, opacity=0.40) -> Image.Image:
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
    d.text((x + 2, y + 3), text, font=font, fill=(0, 0, 0, 210))
    d.text((x, y), text, font=font, fill=fill)


def block_bottom(base, title, sub, end=False):
    plate = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plate)
    start = 980 if not end else 700
    for y in range(start, H):
        a = int(235 * ((y - start) / (H - start)) ** 0.55)
        pd.line([(0, y), (W, y)], fill=(*ANTHRACITE, a))
    base = Image.alpha_composite(base, plate)
    d = ImageDraw.Draw(base, "RGBA")
    y = 1180 if not end else 860
    d.rectangle([W // 2 - 70, y - 28, W // 2 + 70, y - 22], fill=RED)
    font_t = fnt("serif", 54 if not end else 60)
    bb = d.textbbox((0, 0), title, font=font_t)
    tw = bb[2] - bb[0]
    shadow_text(d, title, font_t, ((W - tw) // 2, y))
    y += (bb[3] - bb[1]) + 18
    font_s = fnt("sans", 30)
    bb = d.textbbox((0, 0), sub, font=font_s)
    tw = bb[2] - bb[0]
    shadow_text(d, sub, font_s, ((W - tw) // 2, y), MUTED)
    return base


def block_top(base, title, sub, badge=None):
    plate = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plate)
    for y in range(0, 560):
        a = int(200 * (1 - y / 560))
        pd.line([(0, y), (W, y)], fill=(*ANTHRACITE, a))
    base = Image.alpha_composite(base, plate)
    d = ImageDraw.Draw(base, "RGBA")
    d.rectangle([W // 2 - 70, 140, W // 2 + 70, 146], fill=RED)
    y = 170
    if badge:
        font_b = fnt("sansb", 26)
        bb = d.textbbox((0, 0), badge, font=font_b)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        pad_x, pad_y = 18, 8
        bx = (W - tw) // 2
        d.rounded_rectangle(
            [bx - pad_x, y - pad_y, bx + tw + pad_x, y + th + pad_y],
            radius=8,
            outline=RED,
            width=2,
        )
        d.text((bx, y), badge, font=font_b, fill=RED)
        y += th + pad_y + 22
    font_t = fnt("serif", 52)
    bb = d.textbbox((0, 0), title, font=font_t)
    tw = bb[2] - bb[0]
    shadow_text(d, title, font_t, ((W - tw) // 2, y))
    font_s = fnt("sans", 30)
    bb = d.textbbox((0, 0), sub, font=font_s)
    tw = bb[2] - bb[0]
    shadow_text(d, sub, font_s, ((W - tw) // 2, y + 78), MUTED)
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
    {
        "file": GEN / "dahua-lineup-hero.jpg",
        "title": "Dahua güncel modeller",
        "sub": "WizSense · WizColor · WizMind",
        "layout": "top",
        "badge": "2026 SERİSİ",
        "bright": 0.78,
        "motion": "in",
        "zend": 1.10,
        "dur": 4.4,
    },
    {
        "file": GEN / "dahua-wizsense-dome.jpg",
        "title": "WizSense",
        "sub": "İnsan / araç ayrımı · SMD+",
        "layout": "bottom",
        "bright": 0.76,
        "motion": "right",
        "zend": 1.12,
        "dur": 4.6,
    },
    {
        "file": GEN / "dahua-wizcolor-night.jpg",
        "title": "WizColor",
        "sub": "Gece de renkli görüntü",
        "layout": "top",
        "badge": "FULL-COLOR",
        "bright": 0.72,
        "motion": "up",
        "zend": 1.14,
        "dur": 4.8,
    },
    {
        "file": GEN / "dahua-wizmind-perimeter.jpg",
        "title": "WizMind 5",
        "sub": "AcuPick · çevre koruma AI",
        "layout": "bottom",
        "bright": 0.70,
        "motion": "left",
        "zend": 1.12,
        "dur": 4.8,
    },
    {
        "file": GEN / "dahua-nvr-cabinet.jpg",
        "title": "NVR kayıt",
        "sub": "H.265+ · PoE · mobil izleme",
        "layout": "top",
        "bright": 0.74,
        "motion": "in",
        "zend": 1.08,
        "dur": 4.4,
    },
    {
        "file": GEN / "dahua-mobile-liveview.jpg",
        "title": "ŞAHİN BİLİŞİM",
        "sub": "Güvenli Hayat Teknolojileri",
        "layout": "end",
        "bright": 0.68,
        "motion": "in",
        "zend": 1.08,
        "dur": 7.0,
    },
]


def compose(scene, emblem) -> Image.Image:
    bg = grade(load(scene["file"]), bright=scene.get("bright", 0.74))
    base = watermark(bg, emblem)
    layout = scene["layout"]
    if layout == "top":
        base = block_top(base, scene["title"], scene["sub"], badge=scene.get("badge"))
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
        parts.append(
            f"{prev}[{i+1}:v]xfade=transition=fade:duration={fade}:offset={off:.3f}{out}"
        )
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


CAPTION = """Dahua’nın güncel modelleriyle kuruyoruz. 📹

ŞAHİN BİLİŞİM — Dahua Kamera Sistemleri
Güvenli Hayat Teknolojileri

• WizSense — insan / araç ayrımı (SMD+)
• WizColor — gece de renkli görüntü
• WizMind 5 — AcuPick & çevre koruma AI
• NVR + telefondan 7/24 canlı izleme

Hangisini merak ediyorsunuz? Yorumlara yazın 👇

📍 Darıca / Kocaeli
📞 0542 400 95 25
🌐 sahinbilisim.net

Teklif için DM 📩

#ŞahinBilişim #Dahua #WizSense #WizColor #WizMind #KameraSistemleri #CCTV #NVR #Darıca #Kocaeli #Gebze #Çayırova #GüvenlikKamerası #GüvenlikSistemleri #IPKamera #DM #TeklifAl #GüvenliHayatTeknolojileri
"""


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    REPO_OUT.mkdir(parents=True, exist_ok=True)
    ART_OUT.mkdir(parents=True, exist_ok=True)
    emblem = Image.open(BRAND / "emblem_original_circle.png").convert("RGBA")

    clips, durs = [], []
    for i, scene in enumerate(SCENES):
        if not scene["file"].exists():
            raise FileNotFoundError(scene["file"])
        frame = WORK / f"f_{i:02d}.jpg"
        compose(scene, emblem).save(frame, quality=94)
        clip = WORK / f"c_{i:02d}.mp4"
        render_clip(frame, clip, scene["dur"], scene["zend"], scene["motion"])
        clips.append(clip)
        durs.append(scene["dur"])
        print(f"scene {i + 1}/{len(SCENES)} ok — {scene['file'].name}")

    name = "sahin-reels-dahua-guncel-modeller.mp4"
    out_repo = REPO_OUT / name
    assemble(clips, durs, out_repo)
    (ART_OUT / name).write_bytes(out_repo.read_bytes())

    (REPO_OUT / "CAPTION.txt").write_text(CAPTION, encoding="utf-8")
    (ART_OUT / "CAPTION.txt").write_text(CAPTION, encoding="utf-8")
    print("DONE", out_repo, out_repo.stat().st_size)


if __name__ == "__main__":
    main()
