#!/usr/bin/env python3
"""Bugünkü deneme Reels — site mesajı: Her köşe görüş alanında."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path("/agent/repos/murat0555/reels")
ASSETS = ROOT / "batch-site-daily" / "assets"
BRAND = ROOT / "brand"
AUDIO = ROOT / "audio" / "bed.m4a"
WORK = ROOT / "batch_work_daily01"
REPO = ROOT / "batch-site-daily"
OUT = Path("/opt/cursor/artifacts/sahin-bilisim-reels/batch-site-daily")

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
        "file": "daily-cam-outdoor.jpg",
        "lines": [("HER KÖŞE", "serif", 72), ("görüş alanında.", "sans", 40)],
        "layout": "bottom",
        "motion": "in",
        "zend": 1.12,
        "dur": 5.2,
    },
    {
        "file": "daily-phone-live.jpg",
        "lines": [("Telefondan 7/24 izle", "serif", 56), ("Canlı görüntü · kayıt elinizde", "sans", 30)],
        "layout": "top",
        "motion": "up",
        "zend": 1.1,
        "dur": 5.2,
    },
    {
        "file": "daily-install.jpg",
        "lines": [("Ücretsiz keşif", "serif", 68), ("Yazılı teklif · sürpriz yok", "sans", 32)],
        "layout": "bottom",
        "motion": "right",
        "zend": 1.12,
        "dur": 5.0,
    },
    {
        "file": "daily-nvr-room.jpg",
        "lines": [("2 yıl garanti", "serif", 70), ("Temiz kablolama · tek muhatap", "sans", 30)],
        "layout": "top",
        "motion": "left",
        "zend": 1.08,
        "dur": 5.0,
    },
    {
        "file": "daily-region.jpg",
        "lines": [("ŞAHİN BİLİŞİM", "serif", 64), ("Darıca · Gebze · Kocaeli", "sans", 32)],
        "layout": "end",
        "motion": "in",
        "zend": 1.07,
        # Keep assembled video ~30s after xfade: sum(durs)-0.5*4 ≈ 30
        "dur": 11.6,
    },
]


def load_bg(name: str) -> Image.Image:
    im = Image.open(ASSETS / name).convert("RGB")
    sw, sh = im.size
    scale = max(W / sw, H / sh)
    nw, nh = int(sw * scale), int(sh * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left, top = (nw - W) // 2, (nh - H) // 2
    return im.crop((left, top, left + W, top + H))


def darken(im: Image.Image, amount: float = 0.4) -> Image.Image:
    base = ImageEnhance.Brightness(im).enhance(0.68)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for y in range(H):
        t = abs(y - H / 2) / (H / 2)
        a = int(amount * 255 * (0.25 + 0.75 * (t**1.05)))
        d.line([(0, y), (W, y)], fill=(8, 12, 22, a))
    return Image.alpha_composite(base.convert("RGBA"), overlay)


def soft_corner_mark(base: Image.Image, emblem: Image.Image) -> Image.Image:
    """Tiny faint corner mark — does NOT cover scene visuals."""
    em = emblem.convert("RGB")
    arr = np.array(em).astype(np.float32)
    lum = arr.mean(axis=2)
    mask = (lum > 20).astype(np.float32)
    mask_im = Image.fromarray((mask * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(1.0))
    alpha = (np.array(mask_im).astype(np.float32) / 255.0 * 255 * 0.28).astype(np.uint8)
    rgba = np.dstack([arr, alpha]).astype(np.uint8)
    em2 = Image.fromarray(rgba, "RGBA")
    ew = 160
    eh = int(ew * em2.height / em2.width)
    em2 = em2.resize((ew, eh), Image.Resampling.LANCZOS)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # top-right safe zone (below IG UI)
    layer.paste(em2, (W - ew - 36, 170), em2)
    return Image.alpha_composite(base, layer)


def end_logo_full(base: Image.Image) -> Image.Image:
    """Final frame only: full lockup (completed right aperture), fully opaque and clear."""
    # Prefer aperture-complete lockup (right-side gray blades filled)
    complete = BRAND / "lockup_aperture_complete.png"
    lockup_path = complete if complete.exists() else BRAND / "ORIGINAL_lockup_exact.png"
    if lockup_path.exists():
        logo = Image.open(lockup_path).convert("RGBA")
    else:
        logo = Image.open(BRAND / "emblem_original_circle.png").convert("RGBA")

    arr = np.array(logo.convert("RGBA")).astype(np.float32)
    rgb = arr[:, :, :3]
    src_a = arr[:, :, 3]
    lum = rgb.mean(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    r_ch, g_ch, b_ch = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    # Preserve charcoal aperture blades — old soft-key ate dark gray on the right
    is_gray = (lum > 22) & (lum < 160) & (sat < 48)
    is_red = (r_ch > 100) & (r_ch > g_ch * 1.3) & (r_ch > b_ch * 1.3)
    is_white = (lum > 175) & (sat < 55)
    if float(src_a.mean()) > 5:
        # Already keyed (complete PNG): keep alpha, force logo content opaque
        alpha = src_a.copy()
        alpha = np.where(is_gray | is_red | is_white, 255, alpha)
        alpha = np.where((lum < 10) & ~(is_gray | is_red | is_white), 0, alpha)
    else:
        alpha = np.clip((lum - 10) / 18.0, 0, 1) * 255
        alpha = np.where(is_gray | is_red | is_white, 255, alpha)
        alpha = np.where(lum < 10, 0, alpha)
    # Lift gray slightly so blades read on dark end-card
    rgb = rgb.copy()
    rgb[is_gray] = np.clip(rgb[is_gray] * 1.12 + 6, 0, 255)
    logo = Image.fromarray(np.dstack([rgb, alpha]).astype(np.uint8), "RGBA")
    bbox = logo.getbbox()
    if bbox:
        logo = logo.crop(bbox)

    lw = int(W * 0.58)
    lh = int(lw * logo.height / logo.width)
    logo = logo.resize((lw, lh), Image.Resampling.LANCZOS)

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lx = (W - lw) // 2
    ly = 320
    layer.paste(logo, (lx, ly), logo)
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


def accent(d, y, width=150):
    x0 = (W - width) // 2
    d.rounded_rectangle([x0, y, x0 + width, y + 5], radius=2, fill=TEAL)


def draw_contact(base: Image.Image) -> Image.Image:
    d = ImageDraw.Draw(base, "RGBA")
    y = 1100
    items = [
        ("Ücretsiz keşif · 2 yıl garanti", fnt("sansb", 28), TEAL),
        ("0542 400 95 25", fnt("sansb", 36), WHITE),
        ("sahinbilisim.net", fnt("sans", 28), MUTED),
    ]
    for text, font, fill in items:
        bb = d.textbbox((0, 0), text, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x = (W - tw) // 2
        d.text((x + 2, y + 2), text, font=font, fill=(0, 0, 0, 180))
        d.text((x, y), text, font=font, fill=fill)
        y += th + 16
    y += 26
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
    bg = darken(load_bg(scene["file"]))
    layout = scene["layout"]
    lines = scene["lines"]

    if layout == "end":
        # Full dark plate for clean end card — logo fully clear
        veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        vd = ImageDraw.Draw(veil)
        for y in range(0, H):
            a = int(165 + 55 * (y / H))
            vd.line([(0, y), (W, y)], fill=(6, 10, 18, min(220, a)))
        base = Image.alpha_composite(bg, veil)
        base = end_logo_full(base)
        d = ImageDraw.Draw(base, "RGBA")
        # Region line just under lockup (~380 + ~0.62*485/485*1080 wait ~530 height -> ~910)
        accent(d, 1000, 140)
        draw_lines(d, [("Darıca · Gebze · Kocaeli", "sans", 32)], 1020, "center")
        return draw_contact(base).convert("RGB")

    # Mid scenes: visuals first, only tiny corner mark
    base = soft_corner_mark(bg, emblem)
    d = ImageDraw.Draw(base, "RGBA")

    if layout == "top":
        banner = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(banner)
        for y in range(0, 540):
            a = int(180 * (1 - y / 540))
            bd.line([(0, y), (W, y)], fill=(6, 12, 20, a))
        base = Image.alpha_composite(base, banner)
        d = ImageDraw.Draw(base, "RGBA")
        accent(d, 150, 140)
        draw_lines(d, lines, 190, "center")
    else:
        plate = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pd = ImageDraw.Draw(plate)
        for y in range(1080, H):
            a = int(215 * ((y - 1080) / (H - 1080)) ** 0.65)
            pd.line([(0, y), (W, y)], fill=(5, 10, 18, a))
        base = Image.alpha_composite(base, plate)
        d = ImageDraw.Draw(base, "RGBA")
        accent(d, 1240, 160)
        draw_lines(d, lines, 1280, "center")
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
        f"[{len(clips)}:a]volume=1.15,afade=t=in:st=0:d=0.4,afade=t=out:st=28.5:d=1.4[aout]"
    )
    cmd = [
        "ffmpeg", "-y", *inputs, "-filter_complex", "; ".join(parts),
        "-map", "[vout]", "-map", "[aout]", "-t", "30",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "18", "-r", "30",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out_mp4),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:])


CAPTION = """Her köşe görüş alanında. 👁️

ŞAHİN BİLİŞİM — Güvenlik Kamera Sistemleri
Darıca · Gebze · Kocaeli

✅ Ücretsiz keşif
✅ Yazılı teklif
✅ 2 yıl garanti
✅ Telefondan 7/24 izleme

Evinizde / işyerinizde kör nokta var mı?
Yorumlara yazın 👇

📍 Kazım Karabekir Mah. Alkın Sk. No:15/A, Darıca
📞 0542 400 95 25
🌐 sahinbilisim.net
📸 @sahinbilisim_

DM’den “KEŞİF” yazın — aynı gün dönüş 📩

#ŞahinBilişim #GüvenliHayatTeknolojileri #Darıca #Kocaeli #Gebze #Çayırova #Dilovası #İzmit #Tuzla #Pendik
#GüvenlikKamerası #KameraSistemleri #CCTV #IPKamera #NVR #Mobilİzleme #ÜcretsizKeşif #2YılGaranti
#EvGüvenliği #İşyeriGüvenliği #SiteGüvenliği #VillaGüvenliği #TeknikServis #Yerelİşletme
#Kocaeliİşletme #DarıcaEsnaf #DM #TeklifAl #Keşfet #Reels #InstagramReels
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    REPO.mkdir(parents=True, exist_ok=True)
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir()

    emblem = Image.open(BRAND / "emblem_original_circle.png").convert("RGBA")
    clips, durs = [], []
    for i, scene in enumerate(SCENES):
        if not (ASSETS / scene["file"]).exists():
            raise FileNotFoundError(scene["file"])
        frame = WORK / f"f{i}.jpg"
        compose(scene, emblem).save(frame, quality=94)
        clip = WORK / f"c{i}.mp4"
        render_clip(frame, clip, scene["dur"], scene["zend"], scene["motion"])
        clips.append(clip)
        durs.append(scene["dur"])
        print(f"scene {i+1}/5 ok", flush=True)

    name = "sahin-reels-daily-01-her-kose.mp4"
    out_repo = REPO / name
    assemble(clips, durs, out_repo)
    (OUT / name).write_bytes(out_repo.read_bytes())
    (REPO / "CAPTION_BUGUN.txt").write_text(CAPTION, encoding="utf-8")
    (OUT / "CAPTION_BUGUN.txt").write_text(CAPTION, encoding="utf-8")

    links = f"""Şahin Bilişim — Bugünkü deneme Reels
Müzikli · 30 sn

https://cdn.jsdelivr.net/gh/murat0555/murat0555@cursor/sahin-bilisim-reels-8f59/reels/batch-site-daily/{name}

Kısa ad (mobil):
https://cdn.jsdelivr.net/gh/murat0555/murat0555@cursor/sahin-bilisim-reels-8f59/reels/batch-site-daily/sahin-daily-01.mp4
"""
    # also short name copy
    short = REPO / "sahin-daily-01.mp4"
    shutil.copy(out_repo, short)
    shutil.copy(short, OUT / "sahin-daily-01.mp4")
    (REPO / "TELEFON_INDIR.txt").write_text(links, encoding="utf-8")
    (OUT / "TELEFON_INDIR.txt").write_text(links, encoding="utf-8")
    print("DONE", out_repo, out_repo.stat().st_size)


if __name__ == "__main__":
    main()
