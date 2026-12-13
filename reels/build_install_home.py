#!/usr/bin/env python3
"""Şahin Bilişim Reels: real products shown as mounted on the customer's house."""

from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path("/agent/repos/murat0555/reels")
SRC_USER = ROOT / "batch-install-home" / "src"
SRC_GEN = ROOT / "batch-install-home" / "generated"
BRAND = ROOT / "brand"
AUDIO = ROOT / "audio" / "bed.m4a"
WORK = ROOT / "batch_work_install"
REPO_OUT = ROOT / "batch-install-home"
ART_OUT = Path("/opt/cursor/artifacts/sahin-bilisim-reels/batch-install-home")

W, H = 1080, 1920
WHITE = (245, 247, 250)
MUTED = (190, 200, 210)
TEAL = (46, 196, 182)

FONT_SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FONT_SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"


def fnt(kind: str, size: int):
    return ImageFont.truetype({"serif": FONT_SERIF, "sans": FONT_SANS, "sansb": FONT_SANS_B}[kind], size)


SCENES = [
    {
        "file": SRC_USER / "01a26cc4-907d-7831-885a-60f369fb6e13.jpg",
        "lines": [
            ("KAMERA MONTAJI", "serif", 58),
            ("Gerçek ürün · gerçek ev", "sans", 34),
        ],
        "layout": "top",
        "motion": "in",
        "zend": 1.12,
        "dur": 4.6,
    },
    {
        "file": SRC_GEN / "install-house-exterior-v3.jpg",
        "lines": [
            ("Eve montajlandı", "serif", 68),
            ("Köşe · saçak · giriş — tam koruma", "sans", 32),
        ],
        "layout": "bottom",
        "motion": "right",
        "zend": 1.14,
        "dur": 5.2,
    },
    {
        "file": SRC_GEN / "install-cam-closeup-mounted.jpg",
        "lines": [
            ("Bullet kamera", "serif", 72),
            ("IP67 · Smart IR · gece görüşü", "sans", 32),
        ],
        "layout": "left",
        "motion": "up",
        "zend": 1.16,
        "dur": 4.8,
    },
    {
        "file": SRC_GEN / "install-patio-cam.jpg",
        "lines": [
            ("Teras & bahçe", "serif", 70),
            ("Pergola hattında net görüş alanı", "sans", 32),
        ],
        "layout": "bottom",
        "motion": "left",
        "zend": 1.12,
        "dur": 4.8,
    },
    {
        "file": SRC_GEN / "install-nvr-interior.jpg",
        "lines": [
            ("NVR kayıt ünitesi", "serif", 64),
            ("İçeride güvenli · dışarıda tetikte", "sans", 32),
        ],
        "layout": "top",
        "motion": "in",
        "zend": 1.1,
        "dur": 4.8,
    },
    {
        "file": SRC_GEN / "install-phone-liveview.jpg",
        "lines": [
            ("ŞAHİN BİLİŞİM", "serif", 66),
            ("Canlı izleme · profesyonel montaj", "sans", 32),
        ],
        "layout": "end",
        "motion": "in",
        "zend": 1.08,
        "dur": 6.8,
    },
]


def load_cover(path: Path) -> Image.Image:
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    scale = max(W / sw, H / sh)
    nw, nh = int(sw * scale), int(sh * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left, top = (nw - W) // 2, (nh - H) // 2
    return im.crop((left, top, left + W, top + H))


def darken(im: Image.Image, amount: float = 0.38) -> Image.Image:
    base = ImageEnhance.Brightness(im).enhance(0.72)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for y in range(H):
        t = abs(y - H / 2) / (H / 2)
        a = int(amount * 255 * (0.22 + 0.78 * (t**1.05)))
        d.line([(0, y), (W, y)], fill=(8, 12, 22, a))
    return Image.alpha_composite(base.convert("RGBA"), overlay)


def watermark(base: Image.Image, emblem: Image.Image, opacity: float = 0.42) -> Image.Image:
    ew = int(W * 1.08)
    eh = int(ew * emblem.height / emblem.width)
    em = emblem.resize((ew, eh), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(0.5))
    if em.mode != "RGBA":
        em = em.convert("RGBA")
    arr = np.array(em).astype(np.float32)
    lum = arr[:, :, :3].mean(axis=2)
    arr[:, :, 3] = np.clip((lum - 12) / 180.0, 0, 1) * 255 * opacity
    em = Image.fromarray(arr.astype(np.uint8), "RGBA")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(em, ((W - ew) // 2, int(H * 0.36 - eh / 2)), em)
    return Image.alpha_composite(base, layer)


def draw_lines(d, lines, y, align="center", left=90):
    for i, (text, kind, size) in enumerate(lines):
        font = fnt(kind, size)
        bb = d.textbbox((0, 0), text, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x = left if align == "left" else (W - tw) // 2
        d.text((x + 3, y + 4), text, font=font, fill=(0, 0, 0, 210))
        d.text((x, y), text, font=font, fill=WHITE if i == 0 else MUTED)
        y += th + (16 if i == 0 else 12)
    return y


def accent_bar(d, y, width=150, align="center", left=90):
    x0 = left if align == "left" else (W - width) // 2
    d.rounded_rectangle([x0, y, x0 + width, y + 5], radius=2, fill=TEAL)


def draw_contact(base: Image.Image) -> Image.Image:
    d = ImageDraw.Draw(base, "RGBA")
    y = 1180
    items = [
        ("Darıca / Kocaeli", fnt("sansb", 36), TEAL),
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
        outline=TEAL,
        width=3,
    )
    d.text((cx - tw // 2, y), cta, font=font, fill=WHITE)
    return base


def compose(scene, emblem) -> Image.Image:
    bg = darken(load_cover(scene["file"]))
    base = watermark(bg, emblem, 0.44)
    d = ImageDraw.Draw(base, "RGBA")
    layout = scene["layout"]
    lines = scene["lines"]

    if layout == "end":
        veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        vd = ImageDraw.Draw(veil)
        for y in range(650, H):
            a = int(210 * ((y - 650) / (H - 650)) ** 0.7)
            vd.line([(0, y), (W, y)], fill=(6, 10, 18, a))
        base = Image.alpha_composite(base, veil)
        d = ImageDraw.Draw(base, "RGBA")
        accent_bar(d, 820, 150)
        draw_lines(d, lines, 860, "center")
        return draw_contact(base).convert("RGB")

    if layout == "top":
        banner = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(banner)
        for y in range(0, 540):
            a = int(180 * (1 - y / 540))
            bd.line([(0, y), (W, y)], fill=(6, 12, 20, a))
        base = Image.alpha_composite(base, banner)
        d = ImageDraw.Draw(base, "RGBA")
        accent_bar(d, 160, 140)
        draw_lines(d, lines, 200, "center")
    elif layout == "bottom":
        plate = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pd = ImageDraw.Draw(plate)
        for y in range(1080, H):
            a = int(215 * ((y - 1080) / (H - 1080)) ** 0.65)
            pd.line([(0, y), (W, y)], fill=(5, 10, 18, a))
        base = Image.alpha_composite(base, plate)
        d = ImageDraw.Draw(base, "RGBA")
        accent_bar(d, 1240, 160)
        draw_lines(d, lines, 1280, "center")
    elif layout == "left":
        d.rectangle([46, 180, 60, H - 320], fill=TEAL)
        accent_bar(d, 760, 120, "left", 90)
        draw_lines(d, lines, 790, "left", 90)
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


def assemble(clips, durs, out_mp4, fade=0.5):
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
        f"[{len(clips)}:a]volume=1.1,afade=t=in:st=0:d=0.5,afade=t=out:st=28.5:d=1.4[aout]"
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
    frames, clips, durs = [], [], []

    for i, scene in enumerate(SCENES):
        if not scene["file"].exists():
            raise FileNotFoundError(scene["file"])
        frame = WORK / f"frame_{i:02d}.jpg"
        compose(scene, emblem).save(frame, quality=94)
        frames.append(frame)
        clip = WORK / f"clip_{i:02d}.mp4"
        render_clip(frame, clip, scene["dur"], scene["zend"], scene["motion"])
        clips.append(clip)
        durs.append(scene["dur"])
        print(f"scene {i+1}/{len(SCENES)} ok")

    name = "sahin-reels-06-eve-montaj.mp4"
    out_repo = REPO_OUT / name
    out_art = ART_OUT / name
    assemble(clips, durs, out_repo)
    out_art.write_bytes(out_repo.read_bytes())

    caption = """Bu eve kamera sistemi kuruldu. 🏠📹

ŞAHİN BİLİŞİM — Profesyonel Montaj
Güvenli Hayat Teknolojileri

Bullet kamera + NVR kayıt
Köşe, teras, giriş — tam koruma
Telefondan canlı izleme

Sizin eviniz / işyeriniz için keşif ister misiniz?
Yorumlara yazın 👇

📍 Darıca / Kocaeli
📞 0542 400 95 25
🌐 sahinbilisim.net

Teklif için DM 📩

#ŞahinBilişim #KameraSistemleri #CCTV #EvGüvenliği #Darıca #Kocaeli #Gebze #GüvenlikSistemleri #NVR #Montaj #DM #TeklifAl
"""
    (REPO_OUT / "CAPTION.txt").write_text(caption, encoding="utf-8")
    (ART_OUT / "CAPTION.txt").write_text(caption, encoding="utf-8")

    cdn = (
        "https://cdn.jsdelivr.net/gh/murat0555/murat0555@cursor/sahin-bilisim-reels-8f59/"
        f"reels/batch-install-home/{name}"
    )
    links = f"""ŞAHİN BİLİŞİM — Eve Montaj Reels
Tek tıkla telefonuna indir:

{cdn}

Dosya: {name}
"""
    (REPO_OUT / "TELEFON_INDIR.txt").write_text(links, encoding="utf-8")
    (ART_OUT / "TELEFON_INDIR.txt").write_text(links, encoding="utf-8")
    print("DONE", out_repo, out_repo.stat().st_size)


if __name__ == "__main__":
    main()
