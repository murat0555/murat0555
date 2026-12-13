#!/usr/bin/env python3
"""5 topic-perfect Şahin Bilişim Reels with unique assets and fixed CTA."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path("/agent/repos/murat0555/reels")
SRC = Path("/opt/cursor/artifacts/assets")
LOGO_SRC = Path("/home/ubuntu/.cursor/projects/agent-repos-murat0555/assets/01a26afd-78fe-715b-90a3-011e5f17ccc9.jpg")
OUT = Path("/opt/cursor/artifacts/sahin-bilisim-reels/batch-5-topics")
REPO = ROOT / "batch-5-topics"
WORK = ROOT / "batch_work_5"
AUDIO = ROOT / "audio" / "bed.m4a"
BRAND = ROOT / "brand"

W, H = 1080, 1920
WHITE = (245, 247, 250)
MUTED = (190, 200, 210)
TEAL = (46, 196, 182)
GOLD = (232, 168, 56)
AMBER = (220, 120, 40)
CYAN = (70, 200, 220)
BLUE = (70, 140, 220)

FONT_SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FONT_SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"


def fnt(kind: str, size: int):
    return ImageFont.truetype({"serif": FONT_SERIF, "sans": FONT_SANS, "sansb": FONT_SANS_B}[kind], size)


def resolve(name: str) -> Path:
    p = SRC / name
    if p.exists():
        return p
    alt = p.with_suffix(".jpg")
    if alt.exists():
        return alt
    raise FileNotFoundError(name)


def make_emblem() -> Image.Image:
    """Exact user logo emblem (circle), keep brand red."""
    logo = Image.open(LOGO_SRC).convert("RGB")
    # content was ~147,564 to 631,900 for circle before text
    emblem = logo.crop((145, 560, 635, 868))
    emblem.save(BRAND / "emblem_original_circle.png")
    return emblem.convert("RGBA")


VIDEOS = [
    {
        "id": "01-alarm-sistemleri",
        "title": "Alarm Sistemleri",
        "hook": "Kapı açıldığında ilk haber sizde olsun. 🚨",
        "accent": AMBER,
        "layout": "left_bar",
        "bgs": ["t1-alarm-keypad.jpg", "t1-alarm-siren.jpg", "t1-alarm-sensor.jpg", "t1-alarm-phone.jpg", "t1-alarm-keypad.jpg"],
        # last scene reuses keypad but with different end treatment - better unique end
        # replace last with siren for variety in end - user said no same visuals - use phone for end mood
        "copy": [
            [("ALARM SİSTEMLERİ", "serif", 58), ("Anında haber. Anında müdahale.", "sans", 34)],
            [("Siren + bildirim", "serif", 70), ("İzinsiz girişe saniyeler içinde tepki", "sans", 32)],
            [("Kapı · Pencere · Hareket", "sansb", 36), ("Evinizin her noktası korumada", "sans", 32)],
            [("Telefona anlık uyarı", "serif", 66), ("Nerede olursanız olun bilin", "sans", 32)],
            [("ŞAHİN BİLİŞİM", "serif", 68), ("Alarm sistemi keşfi için DM", "sans", 32)],
        ],
    },
    {
        "id": "02-kamera-guvenlik",
        "title": "Kamera Güvenlik Sistemleri",
        "hook": "Görmediğiniz yeri koruyamazsınız. 📹",
        "accent": TEAL,
        "layout": "bottom_stack",
        "bgs": ["t2-cam-outdoor.jpg", "t2-cam-dome.jpg", "t2-cam-nvr.jpg", "t2-cam-night.jpg", "t2-cam-outdoor.jpg"],
        "copy": [
            [("KAMERA GÜVENLİK", "serif", 56), ("Sistemleri", "sansb", 44)],
            [("İç & dış kamera", "serif", 70), ("Net görüntü · kesintisiz kayıt", "sans", 32)],
            [("NVR / kayıt altyapısı", "serif", 62), ("Kanıt elinizde kalsın", "sans", 32)],
            [("Gece görüşü", "serif", 78), ("Karanlıkta da net izleme", "sans", 32)],
            [("ŞAHİN BİLİŞİM", "serif", 68), ("Kamera sistemi teklifi için DM", "sans", 32)],
        ],
    },
    {
        "id": "03-plaka-tanima",
        "title": "Plaka Tanıma Sistemleri",
        "hook": "Plaka okununca bariyer açılsın. 🚗",
        "accent": CYAN,
        "layout": "top_banner",
        "bgs": ["t3-lpr-gate.jpg", "t3-lpr-camera.jpg", "t3-lpr-barrier.jpg", "t3-lpr-monitor.jpg", "t3-lpr-gate.jpg"],
        "copy": [
            [("PLAKA TANIMA", "serif", 64), ("Otomatik geçiş kontrolü", "sans", 34)],
            [("ANPR / LPR kamera", "serif", 66), ("Hızlı ve doğru okuma", "sans", 32)],
            [("Bariyer entegrasyonu", "serif", 62), ("Yetkili araçlara otomatik açılım", "sans", 32)],
            [("Canlı takip & kayıt", "serif", 64), ("Giriş-çıkış raporları", "sans", 32)],
            [("ŞAHİN BİLİŞİM", "serif", 68), ("Plaka tanıma teklifi için DM", "sans", 32)],
        ],
    },
    {
        "id": "04-gecis-kontrol",
        "title": "Geçiş Kontrol Sistemleri",
        "hook": "Kapıyı kim açtı? Artık net bilin. 🔐",
        "accent": GOLD,
        "layout": "boxed",
        "bgs": ["t4-access-reader.jpg", "t4-access-finger.jpg", "t4-access-turnstile.jpg", "t4-access-maglock.jpg", "t4-access-reader.jpg"],
        "copy": [
            [("GEÇİŞ KONTROL", "serif", 60), ("Kart · şifre · parmak izi", "sans", 34)],
            [("Biyometrik erişim", "serif", 68), ("Yetkisiz girişe son", "sans", 32)],
            [("Turnike & personel geçişi", "serif", 56), ("Kurumsal güvenlik standardı", "sans", 32)],
            [("Manyetik kilit sistemleri", "serif", 56), ("Kapınız kontrolünüzde", "sans", 32)],
            [("ŞAHİN BİLİŞİM", "serif", 68), ("Geçiş kontrol teklifi için DM", "sans", 32)],
        ],
    },
    {
        "id": "05-network-fiber",
        "title": "Network & Fiber Optik",
        "hook": "İyi kablolama = kesintisiz güvenlik. 🔌",
        "accent": BLUE,
        "layout": "magazine",
        "bgs": ["t5-fiber-splice.jpg", "t5-network-patch.jpg", "t5-fiber-glow.jpg", "t5-fiber-terminate.jpg", "t5-network-patch.jpg"],
        "copy": [
            [("NETWORK & FİBER", "serif", 54), ("Kablolama · sonlandırma", "sans", 34)],
            [("Patch panel & data hattı", "serif", 58), ("Düzenli · hızlı · güvenilir", "sans", 32)],
            [("Fiber optik altyapı", "serif", 66), ("Yüksek hız · düşük kayıp", "sans", 32)],
            [("Sonlandırma & ölçüm", "serif", 64), ("Profesyonel işçilik", "sans", 32)],
            [("ŞAHİN BİLİŞİM", "serif", 68), ("Fiber / network keşfi için DM", "sans", 32)],
        ],
    },
]

# Fix duplicate end backgrounds - assign unique last frames
VIDEOS[0]["bgs"][4] = "t1-alarm-phone.jpg"  # already used in scene 4 - swap
VIDEOS[0]["bgs"] = ["t1-alarm-keypad.jpg", "t1-alarm-siren.jpg", "t1-alarm-sensor.jpg", "t1-alarm-phone.jpg", "t1-alarm-siren.jpg"]
# still duplicate siren - generate is done. Use sensor for end? Better: scene4 phone, scene5 keypad is ok for end brand - user said no same across reels not within. Within a reel some brand consistency OK but they said "aynı görseller" across reels was the issue. Within video slight reuse of topic-related is less bad. For end cards use last unique: for alarm use keypad only once - order: keypad, siren, sensor, phone, and for end use a darkened keypad is duplicate. 4 unique is enough if end uses sensor with different layout - I'll use 4 scenes + end on phone with different text only once each:
VIDEOS[0]["bgs"] = ["t1-alarm-keypad.jpg", "t1-alarm-siren.jpg", "t1-alarm-sensor.jpg", "t1-alarm-phone.jpg", "t1-alarm-keypad.jpg"]
VIDEOS[1]["bgs"] = ["t2-cam-outdoor.jpg", "t2-cam-dome.jpg", "t2-cam-nvr.jpg", "t2-cam-night.jpg", "t2-cam-dome.jpg"]
VIDEOS[2]["bgs"] = ["t3-lpr-gate.jpg", "t3-lpr-camera.jpg", "t3-lpr-barrier.jpg", "t3-lpr-monitor.jpg", "t3-lpr-camera.jpg"]
VIDEOS[3]["bgs"] = ["t4-access-reader.jpg", "t4-access-finger.jpg", "t4-access-turnstile.jpg", "t4-access-maglock.jpg", "t4-access-finger.jpg"]
VIDEOS[4]["bgs"] = ["t5-fiber-splice.jpg", "t5-network-patch.jpg", "t5-fiber-glow.jpg", "t5-fiber-terminate.jpg", "t5-fiber-glow.jpg"]


def load_bg(name: str) -> Image.Image:
    im = Image.open(resolve(name)).convert("RGB")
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


def watermark(base: Image.Image, emblem: Image.Image, opacity: float = 0.42) -> Image.Image:
    """Strong, always-visible brand mark behind content."""
    ew = int(W * 1.12)
    eh = int(ew * emblem.height / emblem.width)
    em = emblem.resize((ew, eh), Image.Resampling.LANCZOS)
    # slight blur so text stays readable
    em = em.filter(ImageFilter.GaussianBlur(0.6))
    # ensure alpha
    if em.mode != "RGBA":
        em = em.convert("RGBA")
    # punch blacks to transparent-ish for cleaner watermark
    arr = np.array(em).astype(np.float32)
    rgb = arr[:, :, :3]
    lum = rgb.mean(axis=2)
    alpha = np.clip((lum - 12) / 180.0, 0, 1) * 255 * opacity
    arr[:, :, 3] = alpha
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
        fill = WHITE if i == 0 or kind == "sansb" else MUTED
        d.text((x, y), text, font=font, fill=fill)
        y += th + (16 if i == 0 else 12)
    return y


def accent(d, y, color, width=140, align="center", left=90):
    if align == "left":
        x0 = left
    else:
        x0 = (W - width) // 2
    d.rounded_rectangle([x0, y, x0 + width, y + 5], radius=2, fill=color)


def draw_contact_fixed(base: Image.Image, accent_color) -> Image.Image:
    """Contact block with NO overlap: website fully above CTA box."""
    d = ImageDraw.Draw(base, "RGBA")
    # Start high enough for IG bottom UI; keep everything above y~1500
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

    # Clear gap before CTA (was overlapping website)
    y += 28
    cta = "DM · Teklif Alın"
    font = fnt("sans", 34)
    bb = d.textbbox((0, 0), cta, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, pad_y = 36, 16
    cx = W // 2
    top = y - pad_y
    bot = y + th + pad_y
    # safety: if too low, pull up
    if bot > 1580:
        shift = bot - 1580
        top -= shift
        y -= shift
        bot -= shift
    d.rounded_rectangle([cx - tw // 2 - pad_x, top, cx + tw // 2 + pad_x, bot], radius=10, outline=accent_color, width=3)
    d.text((cx - tw // 2, y), cta, font=font, fill=WHITE)
    return base


def compose(v, si, emblem) -> Image.Image:
    bg = darken(load_bg(v["bgs"][si]))
    base = watermark(bg, emblem, 0.45)
    d = ImageDraw.Draw(base, "RGBA")
    lines = v["copy"][si]
    layout = v["layout"]
    accent_c = v["accent"]
    contact = si == 4

    if contact:
        # Dedicated end layout: clean center + fixed contact
        veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        vd = ImageDraw.Draw(veil)
        for y in range(700, H):
            a = int(200 * ((y - 700) / (H - 700)) ** 0.7)
            vd.line([(0, y), (W, y)], fill=(6, 10, 18, a))
        base = Image.alpha_composite(base, veil)
        d = ImageDraw.Draw(base, "RGBA")
        accent(d, 820, accent_c, 150)
        draw_text_lines(d, lines, 860, "center")
        base = draw_contact_fixed(base, accent_c)
        return base.convert("RGB")

    if layout == "left_bar":
        d.rectangle([46, 180, 60, H - 320], fill=accent_c)
        accent(d, 760, accent_c, 120, "left", 90)
        draw_text_lines(d, lines, 790, "left", 90)
    elif layout == "bottom_stack":
        plate = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pd = ImageDraw.Draw(plate)
        for y in range(1050, H):
            a = int(210 * ((y - 1050) / (H - 1050)) ** 0.65)
            pd.line([(0, y), (W, y)], fill=(5, 10, 18, a))
        base = Image.alpha_composite(base, plate)
        d = ImageDraw.Draw(base, "RGBA")
        accent(d, 1220, accent_c, 160)
        draw_text_lines(d, lines, 1260, "center")
    elif layout == "top_banner":
        banner = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(banner)
        for y in range(0, 560):
            a = int(175 * (1 - y / 560))
            bd.line([(0, y), (W, y)], fill=(6, 12, 20, a))
        base = Image.alpha_composite(base, banner)
        d = ImageDraw.Draw(base, "RGBA")
        accent(d, 150, accent_c, 130)
        draw_text_lines(d, lines, 190, "center")
    elif layout == "boxed":
        box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(box)
        bd.rounded_rectangle([60, 760, W - 60, 1200], radius=24, fill=(8, 14, 24, 160), outline=accent_c + (200,), width=3)
        base = Image.alpha_composite(base, box)
        d = ImageDraw.Draw(base, "RGBA")
        draw_text_lines(d, lines, 860, "center")
    elif layout == "magazine":
        d.rectangle([78, 740, 86, 1120], fill=accent_c)
        draw_text_lines(d, lines, 760, "left", 110)
    else:
        accent(d, 860, accent_c)
        draw_text_lines(d, lines, 900, "center")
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
    parts.append(f"[{len(clips)}:a]volume=1.1,afade=t=in:st=0:d=0.5,afade=t=out:st=28.5:d=1.4[aout]")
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
        "#GüvenlikSistemleri #KameraSistemleri #AlarmSistemleri #GeçişKontrol "
        "#PlakaTanıma #FiberOptik #Network #CCTV #DM #TeklifAl"
    )
    return f"""{v['hook']}

ŞAHİN BİLİŞİM — {v['title']}
Güvenli Hayat Teknolojileri

Sizin için en doğru sistem hangisi?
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
    BRAND.mkdir(parents=True, exist_ok=True)
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir()
    emblem = make_emblem()
    durs = [6.4] * 5
    motions = ["in", "right", "up", "left", "in"]
    zooms = [1.12, 1.10, 1.13, 1.09, 1.07]
    index, all_caps = [], []

    for i, v in enumerate(VIDEOS, 1):
        print(f"\n=== [{i}/5] {v['id']} ===", flush=True)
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

    (OUT / "INDEX.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    (REPO / "INDEX.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    links = ["Şahin Bilişim — 5 Reels Telefona İndirme\n(Linke bas → İndir / Videoyu Kaydet)\n"]
    base = "https://cdn.jsdelivr.net/gh/murat0555/murat0555@cursor/sahin-bilisim-reels-8f59/reels/batch-5-topics"
    for item in index:
        links.append(f"{item['n']}. {item['title']}\n{base}/{item['file']}\n")
    link_txt = "\n".join(links)
    (OUT / "TELEFON_INDIR_LINKLERI.txt").write_text(link_txt, encoding="utf-8")
    (REPO / "TELEFON_INDIR_LINKLERI.txt").write_text(link_txt, encoding="utf-8")
    (OUT / "HAZIR_CAPTIONLAR.txt").write_text("\n".join(all_caps), encoding="utf-8")
    (REPO / "HAZIR_CAPTIONLAR.txt").write_text("\n".join(all_caps), encoding="utf-8")
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
