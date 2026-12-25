#!/usr/bin/env python3
"""Şahin Bilişim — Ajax kablosuz alarm sistemleri önemi & özellikler Reels."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path("/agent/repos/murat0555/reels")
ASSETS = ROOT / "batch-site-daily" / "assets-ajax"
BRAND = ROOT / "brand"
AUDIO = ROOT / "audio" / "bed.m4a"
WORK = ROOT / "batch_work_ajax01"
REPO = ROOT / "batch-site-daily"
OUT = Path("/opt/cursor/artifacts/sahin-bilisim-reels/batch-site-daily")

W, H = 1080, 1920
WHITE = (245, 247, 250)
RED = (210, 22, 32)
RED_SOFT = (190, 55, 60)
BLACK = (6, 6, 8)
ANTHRACITE_LIGHT = (120, 120, 122)
MUTED = (180, 180, 182)

FONT_SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FONT_SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"


def fnt(kind: str, size: int):
    return ImageFont.truetype({"sans": FONT_SANS, "sansb": FONT_SANS_B}[kind], size)


# sum(durs) - 0.45*5 ≈ 30
SCENES = [
    {
        "file": "ajax-01-hub.jpg",
        "title": "AJAX HUB",
        "sub": "KABLOSUZ MERKEZ PANEL",
        "layout": "band",
        "motion": "in",
        "zend": 1.08,
        "dur": 4.2,
    },
    {
        "file": "ajax-02-dis-siren.jpg",
        "title": "STREETSIREN",
        "sub": "DIŞ SİREN · STROB",
        "layout": "band",
        "motion": "up",
        "zend": 1.08,
        "dur": 4.2,
    },
    {
        "file": "ajax-03-ic-siren.jpg",
        "title": "HOMESIREN",
        "sub": "İÇ SİREN · ANINDA UYARI",
        "layout": "band",
        "motion": "right",
        "zend": 1.08,
        "dur": 4.2,
    },
    {
        "file": "ajax-04-dedektor.jpg",
        "title": "MOTIONPROTECT",
        "sub": "HAREKET DEDEKTÖRÜ",
        "layout": "band",
        "motion": "left",
        "zend": 1.08,
        "dur": 4.2,
    },
    {
        "file": "ajax-05-manyetik.jpg",
        "title": "DOORPROTECT PLUS",
        "sub": "MANYETİK · DARBE",
        "layout": "band",
        "motion": "up",
        "zend": 1.08,
        "dur": 4.2,
    },
    {
        "file": "ajax-01-hub.jpg",
        "title": "ŞAHİN BİLİŞİM",
        "sub": "GÜVENLİ HAYAT TEKNOLOJİLERİ",
        "layout": "end",
        "motion": "in",
        "zend": 1.04,
        "dur": 11.25,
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


def soft_corner_mark(base: Image.Image, emblem: Image.Image) -> Image.Image:
    em = emblem.convert("RGB")
    arr = np.array(em).astype(np.float32)
    lum = arr.mean(axis=2)
    mask = (lum > 20).astype(np.float32)
    mask_im = Image.fromarray((mask * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(1.0))
    alpha = (np.array(mask_im).astype(np.float32) / 255.0 * 255 * 0.3).astype(np.uint8)
    rgba = np.dstack([arr, alpha]).astype(np.uint8)
    em2 = Image.fromarray(rgba, "RGBA")
    ew = 140
    eh = int(ew * em2.height / em2.width)
    em2 = em2.resize((ew, eh), Image.Resampling.LANCZOS)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(em2, (W - ew - 36, 170), em2)
    return Image.alpha_composite(base, layer)


def end_logo_full(base: Image.Image) -> Image.Image:
    lockup_path = BRAND / "ORIGINAL_lockup_exact.png"
    logo = Image.open(lockup_path if lockup_path.exists() else BRAND / "emblem_original_circle.png").convert("RGBA")
    arr = np.array(logo).astype(np.float32)
    rgb = arr[:, :, :3]
    lum = rgb.mean(axis=2)
    alpha = np.clip((lum - 18) / 28.0, 0, 1) * 255
    alpha = np.where(lum > 40, np.maximum(alpha, 245), alpha)
    alpha = np.where(lum < 18, 0, alpha)
    logo = Image.fromarray(np.dstack([rgb, alpha]).astype(np.uint8), "RGBA")
    bbox = logo.getbbox()
    if bbox:
        logo = logo.crop(bbox)
    lw = int(W * 0.56)
    lh = int(lw * logo.height / logo.width)
    logo = logo.resize((lw, lh), Image.Resampling.LANCZOS)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(logo, ((W - lw) // 2, 300), logo)
    return Image.alpha_composite(base, layer)


def brand_grade(im: Image.Image) -> Image.Image:
    """Anthracite grade for lifestyle install scenes; preserve Ajax product look."""
    arr = np.array(im.convert("RGB")).astype(np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    cool = np.clip((b - r) / 90.0, 0, 1)
    r = r + cool * 18
    g = g - cool * 6
    b = b - cool * 28
    arr = np.stack([r, g, b], axis=2)
    lum = arr.mean(axis=2, keepdims=True)
    arr = lum * 0.18 + arr * 0.82
    arr = np.clip(arr * 0.93, 0, 255).astype(np.uint8)
    out = Image.fromarray(arr, "RGB")
    veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(veil)
    for y in range(H):
        edge = min(y, H - 1 - y) / (H / 2)
        a = int(26 * (1 - edge) ** 1.4)
        vd.line([(0, y), (W, y)], fill=(0, 0, 0, a))
    return Image.alpha_composite(out.convert("RGBA"), veil)


def draw_lower_band(base: Image.Image, title: str, sub: str) -> Image.Image:
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    band_top, band_bot = 1380, 1680
    for y in range(band_top, band_bot):
        t = (y - band_top) / (band_bot - band_top)
        a = int(190 + 35 * t)
        d.line([(0, y), (W, y)], fill=(18 + int(8 * (1 - t)), 18, 18, a))
    d.rectangle([80, band_top - 4, W - 80, band_top], fill=(*RED, 235))
    base = Image.alpha_composite(base, overlay)
    d = ImageDraw.Draw(base, "RGBA")
    title_font = fnt("sansb", 46)
    sub_font = fnt("sansb", 26)
    bb = d.textbbox((0, 0), title, font=title_font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (W - tw) // 2
    y = band_top + 55
    d.text((x + 2, y + 2), title, font=title_font, fill=(0, 0, 0, 200))
    d.text((x, y), title, font=title_font, fill=WHITE)
    bb2 = d.textbbox((0, 0), sub, font=sub_font)
    tw2 = bb2[2] - bb2[0]
    d.text(((W - tw2) // 2, y + th + 22), sub, font=sub_font, fill=RED_SOFT)
    return base


def draw_contact(base: Image.Image) -> Image.Image:
    d = ImageDraw.Draw(base, "RGBA")
    y = 1080
    aw = 140
    d.rounded_rectangle([(W - aw) // 2, y, (W + aw) // 2, y + 5], radius=2, fill=RED)
    y += 28
    for text, font, fill in [
        ("Darıca · Gebze · Kocaeli", fnt("sans", 30), ANTHRACITE_LIGHT),
        ("Ücretsiz keşif · 2 yıl garanti", fnt("sansb", 28), RED_SOFT),
        ("0542 400 95 25", fnt("sansb", 36), WHITE),
        ("sahinbilisim.net", fnt("sans", 28), MUTED),
    ]:
        bb = d.textbbox((0, 0), text, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x = (W - tw) // 2
        d.text((x + 2, y + 2), text, font=font, fill=(0, 0, 0, 170))
        d.text((x, y), text, font=font, fill=fill)
        y += th + 14
    y += 22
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


def compose(scene, emblem) -> Image.Image:
    bg = brand_grade(load_bg(scene["file"]))
    if scene["layout"] == "end":
        veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        vd = ImageDraw.Draw(veil)
        for y in range(H):
            a = int(175 + 50 * (y / H))
            vd.line([(0, y), (W, y)], fill=(*BLACK, min(230, a)))
        base = Image.alpha_composite(bg, veil)
        base = end_logo_full(base)
        return draw_contact(base).convert("RGB")
    base = soft_corner_mark(bg, emblem)
    base = draw_lower_band(base, scene["title"], scene["sub"])
    return base.convert("RGB")


def render_clip(frame: Path, out: Path, dur: float, zend: float, motion: str):
    n = max(1, int(dur * 30))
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
        f"[{len(clips)}:a]volume=1.12,afade=t=in:st=0:d=0.35,afade=t=out:st=28.5:d=1.4[aout]"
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


CAPTION = """Ajax kablosuz alarm neden önemli? 🚨

Kablo yok, hızlı kurulum — Hub, StreetSiren, HomeSiren ve dedektörlerle 7/24 koruma.

ŞAHİN BİLİŞİM — Ajax Kablosuz Alarm Sistemleri
Darıca · Gebze · Kocaeli

✅ Ajax Hub — kablosuz merkez panel
✅ StreetSiren — dış siren · strob
✅ HomeSiren — iç siren
✅ MotionProtect — hareket dedektörü
✅ DoorProtect Plus — manyetik kontak · darbe
✅ Telefondan kur / çöz / bildirim
✅ Ücretsiz keşif · yazılı teklif · 2 yıl garanti

Villa / ofis / mağaza / depo için doğru set + doğru yerleşim.
Yorumlara “AJAX” yazın 👇

📍 Kazım Karabekir Mah. Alkın Sk. No:15/A, Darıca
📞 0542 400 95 25
🌐 sahinbilisim.net
📸 @sahinbilisim_

DM’den “KEŞİF” yazın — aynı gün dönüş 📩

#ŞahinBilişim #GüvenliHayatTeknolojileri #AjaxSystems #AjaxAlarm #KablosuzAlarm
#AjaxHub #StreetSiren #HomeSiren #MotionProtect #DoorProtectPlus
#Darıca #Gebze #Kocaeli #Çayırova #Dilovası #İzmit #Tuzla #Pendik
#EvGüvenliği #İşyeriGüvenliği #VillaGüvenliği #ÜcretsizKeşif #2YılGaranti
#Yerelİşletme #DM #TeklifAl #Keşfet #Reels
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
        print(f"scene {i+1}/{len(SCENES)} ok", flush=True)

    name = "sahin-reels-ajax-01.mp4"
    out_repo = REPO / name
    assemble(clips, durs, out_repo)
    (OUT / name).write_bytes(out_repo.read_bytes())
    short = REPO / "sahin-ajax-01.mp4"
    shutil.copy(out_repo, short)
    shutil.copy(short, OUT / "sahin-ajax-01.mp4")
    (REPO / "CAPTION_AJAX.txt").write_text(CAPTION, encoding="utf-8")
    (OUT / "CAPTION_AJAX.txt").write_text(CAPTION, encoding="utf-8")

    links = """Şahin Bilişim — Ajax Alarm Reels
Müzikli · 30 sn · özellikler & önem

https://cdn.jsdelivr.net/gh/murat0555/murat0555@cursor/sahin-bilisim-reels-8f59/reels/batch-site-daily/sahin-ajax-01.mp4

Uzun ad:
https://cdn.jsdelivr.net/gh/murat0555/murat0555@cursor/sahin-bilisim-reels-8f59/reels/batch-site-daily/sahin-reels-ajax-01.mp4
"""
    (REPO / "TELEFON_INDIR_AJAX.txt").write_text(links, encoding="utf-8")
    (OUT / "TELEFON_INDIR_AJAX.txt").write_text(links, encoding="utf-8")
    print("DONE", out_repo, out_repo.stat().st_size)


if __name__ == "__main__":
    main()
