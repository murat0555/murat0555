#!/usr/bin/env python3
"""2 Şahin Bilişim Reels: Bilgisayar + Yazıcı/Tarayıcı/Fotokopi."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path("/agent/repos/murat0555/reels")
ASSETS = ROOT / "batch-2-it" / "assets"
BRAND = ROOT / "brand"
AUDIO = ROOT / "audio" / "bed.m4a"
WORK = ROOT / "batch_work_2it"
REPO = ROOT / "batch-2-it"
OUT = Path("/opt/cursor/artifacts/sahin-bilisim-reels/batch-2-it")

W, H = 1080, 1920
WHITE = (245, 247, 250)
MUTED = (190, 200, 210)
BLUE = (70, 140, 220)
ORANGE = (230, 140, 60)

FONT_SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FONT_SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"


def fnt(kind: str, size: int):
    return ImageFont.truetype({"serif": FONT_SERIF, "sans": FONT_SANS, "sansb": FONT_SANS_B}[kind], size)


VIDEOS = [
    {
        "id": "06-bilgisayar",
        "title": "Bilgisayar",
        "hook": "Ofis ve ev için doğru bilgisayar. 💻",
        "accent": BLUE,
        "layout": "bottom_stack",
        "bgs": [
            "p01-desktop-tower.jpg",
            "p02-laptop-open.jpg",
            "p03-pc-repair.jpg",
            "p04-pc-setup.jpg",
            "p05-office-pcs.jpg",
        ],
        "copy": [
            [("BİLGİSAYAR", "serif", 72), ("Masaüstü · laptop · ofis", "sans", 34)],
            [("Laptop çözümleri", "serif", 64), ("Taşınabilir · hızlı · hazır", "sans", 32)],
            [("Teknik servis", "serif", 70), ("Tamir · SSD · RAM yükseltme", "sans", 30)],
            [("Kurulum dahil", "serif", 68), ("Kutu açılışından çalışır hale", "sans", 30)],
            [("ŞAHİN BİLİŞİM", "serif", 66), ("Bilgisayar teklifi için DM", "sans", 32)],
        ],
    },
    {
        "id": "07-yazici-tarayici-fotokopi",
        "title": "Yazıcı · Tarayıcı · Fotokopi",
        "hook": "Yazdır · tara · kopyala — hepsi bir arada. 🖨️",
        "accent": ORANGE,
        "layout": "top_banner",
        "bgs": [
            "p06-printer.jpg",
            "p07-scanner.jpg",
            "p08-copier.jpg",
            "p09-toner.jpg",
            "p10-mfp-service.jpg",
        ],
        "copy": [
            [("YAZICI", "serif", 78), ("Lazer · inkjet · network", "sans", 34)],
            [("TARAYICI", "serif", 74), ("Belgeyi dijitale çevirin", "sans", 32)],
            [("FOTOKOPİ", "serif", 74), ("A4 / A3 · hızlı kopya", "sans", 32)],
            [("Toner & sarf", "serif", 68), ("Kesintisiz baskı için stok", "sans", 30)],
            [("ŞAHİN BİLİŞİM", "serif", 66), ("Yazıcı / fotokopi teklifi için DM", "sans", 28)],
        ],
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


def darken(im: Image.Image, amount: float = 0.42) -> Image.Image:
    base = ImageEnhance.Brightness(im).enhance(0.66)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for y in range(H):
        t = abs(y - H / 2) / (H / 2)
        a = int(amount * 255 * (0.25 + 0.75 * (t**1.05)))
        d.line([(0, y), (W, y)], fill=(8, 12, 22, a))
    return Image.alpha_composite(base.convert("RGBA"), overlay)


def watermark(base: Image.Image, emblem: Image.Image, opacity: float = 0.45) -> Image.Image:
    ew = int(W * 1.12)
    eh = int(ew * emblem.height / emblem.width)
    em = emblem.resize((ew, eh), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
    if em.mode != "RGBA":
        em = em.convert("RGBA")
    arr = np.array(em).astype(np.float32)
    lum = arr[:, :, :3].mean(axis=2)
    arr[:, :, 3] = np.clip((lum - 12) / 180.0, 0, 1) * 255 * opacity
    em = Image.fromarray(arr.astype(np.uint8), "RGBA")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(em, ((W - ew) // 2, int(H * 0.34 - eh / 2)), em)
    return Image.alpha_composite(base, layer)


def draw_text_lines(d, lines, y, align="center", left=90):
    for i, (text, kind, size) in enumerate(lines):
        font = fnt(kind, size)
        bb = d.textbbox((0, 0), text, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x = left if align == "left" else (W - tw) // 2
        d.text((x + 3, y + 4), text, font=font, fill=(0, 0, 0, 210))
        d.text((x, y), text, font=font, fill=WHITE if i == 0 else MUTED)
        y += th + (16 if i == 0 else 12)
    return y


def accent(d, y, color, width=140):
    x0 = (W - width) // 2
    d.rounded_rectangle([x0, y, x0 + width, y + 5], radius=2, fill=color)


def draw_contact_fixed(base: Image.Image, accent_color) -> Image.Image:
    d = ImageDraw.Draw(base, "RGBA")
    y = 1180
    items = [
        ("Darıca / Kocaeli", fnt("sansb", 36), accent_color),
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
        outline=accent_color,
        width=3,
    )
    d.text((cx - tw // 2, y), cta, font=font, fill=WHITE)
    return base


def compose(v, si, emblem) -> Image.Image:
    bg = darken(load_bg(v["bgs"][si]))
    base = watermark(bg, emblem)
    d = ImageDraw.Draw(base, "RGBA")
    lines = v["copy"][si]
    layout = v["layout"]
    accent_c = v["accent"]

    if si == 4:
        veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        vd = ImageDraw.Draw(veil)
        for y in range(700, H):
            a = int(200 * ((y - 700) / (H - 700)) ** 0.7)
            vd.line([(0, y), (W, y)], fill=(6, 10, 18, a))
        base = Image.alpha_composite(base, veil)
        d = ImageDraw.Draw(base, "RGBA")
        accent(d, 820, accent_c, 150)
        draw_text_lines(d, lines, 860, "center")
        return draw_contact_fixed(base, accent_c).convert("RGB")

    if layout == "bottom_stack":
        plate = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pd = ImageDraw.Draw(plate)
        for y in range(1050, H):
            a = int(210 * ((y - 1050) / (H - 1050)) ** 0.65)
            pd.line([(0, y), (W, y)], fill=(5, 10, 18, a))
        base = Image.alpha_composite(base, plate)
        d = ImageDraw.Draw(base, "RGBA")
        accent(d, 1220, accent_c, 160)
        draw_text_lines(d, lines, 1260, "center")
    else:
        banner = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(banner)
        for y in range(0, 560):
            a = int(175 * (1 - y / 560))
            bd.line([(0, y), (W, y)], fill=(6, 12, 20, a))
        base = Image.alpha_composite(base, banner)
        d = ImageDraw.Draw(base, "RGBA")
        accent(d, 150, accent_c, 130)
        draw_text_lines(d, lines, 190, "center")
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


def caption(v):
    tags = (
        "#ŞahinBilişim #GüvenliHayatTeknolojileri #Darıca #Kocaeli #Gebze "
        "#Bilgisayar #Laptop #Yazıcı #Tarayıcı #Fotokopi #Toner #TeknikServis #DM #TeklifAl"
    )
    return f"""{v['hook']}

ŞAHİN BİLİŞİM — {v['title']}
Güvenli Hayat Teknolojileri

Sizin için en doğru çözüm hangisi?
Yorumlara yazın 👇

📍 Darıca / Kocaeli
📞 0542 400 95 25
🌐 sahinbilisim.net

Teklif için DM atın — aynı gün dönüş 📩

{tags}
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    REPO.mkdir(parents=True, exist_ok=True)
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir()

    emblem = Image.open(BRAND / "emblem_original_circle.png").convert("RGBA")
    durs = [6.4] * 5
    motions = ["in", "right", "up", "left", "in"]
    zooms = [1.12, 1.10, 1.13, 1.09, 1.07]
    index, all_caps = [], []

    for i, v in enumerate(VIDEOS, 1):
        for bg in v["bgs"]:
            if not (ASSETS / bg).exists():
                raise FileNotFoundError(ASSETS / bg)
        print(f"=== [{i}/2] {v['id']} ===", flush=True)
        vdir = WORK / v["id"]
        vdir.mkdir()
        clips = []
        for si in range(5):
            frame = compose(v, si, emblem)
            fp = vdir / f"f{si+1}.png"
            frame.save(fp)
            cp = vdir / f"c{si+1}.mp4"
            render_clip(fp, cp, durs[si], zooms[si], motions[si])
            clips.append(cp)
            print(f"  scene {si+1}/5", flush=True)
        name = f"sahin-reels-{v['id']}.mp4"
        out = OUT / name
        assemble(clips, durs, out)
        shutil.copy(out, REPO / name)
        cap = caption(v)
        (OUT / name.replace(".mp4", ".txt")).write_text(cap, encoding="utf-8")
        (REPO / name.replace(".mp4", ".txt")).write_text(cap, encoding="utf-8")
        all_caps.append(f"===== {i}. {v['title']} | {name} =====\n{cap}")
        index.append({"n": i, "id": v["id"], "title": v["title"], "file": name})
        print(f"  -> {out}", flush=True)

    (REPO / "INDEX.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "INDEX.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    base = "https://cdn.jsdelivr.net/gh/murat0555/murat0555@cursor/sahin-bilisim-reels-8f59/reels/batch-2-it"
    links = ["Şahin Bilişim — 2 IT Reels Telefona İndirme\n"]
    for item in index:
        links.append(f"{item['n']}. {item['title']}\n{base}/{item['file']}\n")
    link_txt = "\n".join(links)
    (REPO / "TELEFON_INDIR_LINKLERI.txt").write_text(link_txt, encoding="utf-8")
    (OUT / "TELEFON_INDIR_LINKLERI.txt").write_text(link_txt, encoding="utf-8")
    (REPO / "HAZIR_CAPTIONLAR.txt").write_text("\n".join(all_caps), encoding="utf-8")
    (OUT / "HAZIR_CAPTIONLAR.txt").write_text("\n".join(all_caps), encoding="utf-8")
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
