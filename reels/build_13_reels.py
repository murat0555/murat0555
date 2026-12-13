#!/usr/bin/env python3
"""Build 13 Instagram Reels (30s, 1080x1920) for Şahin Bilişim."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path("/agent/repos/murat0555/reels")
SRC = Path("/opt/cursor/artifacts/assets")
OUT_DIR = Path("/opt/cursor/artifacts/sahin-bilisim-reels/batch-13")
REPO_OUT = ROOT / "batch-13"
WORK = ROOT / "batch_work"
EMBLEM = ROOT / "brand" / "emblem_teal.png"
AUDIO = ROOT / "audio" / "bed.m4a"

W, H = 1080, 1920
TEAL = (46, 196, 182)
GOLD = (232, 168, 56)
WHITE = (245, 247, 250)
MUTED = (190, 200, 210)

FONT_DISPLAY = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FONT_SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"

# Map short keys to image files
BG = {
    "home": "sb-scene-01-home-night.jpg",
    "lens": "sb-scene-02-camera.jpg",
    "alarm": "sb-scene-03-alarm.jpg",
    "smart": "sb-scene-04-smarthome.jpg",
    "end": "sb-scene-05-brand-end.jpg",
    "outdoor": "sb-scene-06-outdoor-cams.jpg",
    "office": "sb-bg-office-access.jpg",
    "apt": "sb-bg-apartment.jpg",
    "phone": "sb-bg-mobile-monitor.jpg",
    "shop": "sb-bg-shop.jpg",
    "ops": "sb-bg-ops-desk.jpg",
    "villa": "sb-bg-villa-morning.jpg",
    "finger": "sb-bg-fingerprint.jpg",
}

CONTACT = [
    ("Darıca / Kocaeli", "bold", TEAL),
    ("0542 400 95 25", "bold", WHITE),
    ("sahinbilisim.net", "reg", MUTED),
    ("DM · Teklif Alın", "cta", WHITE),
]

VIDEOS = [
    {
        "id": "01-guvenli-hayat",
        "title": "Güvenli Hayat Teknolojileri",
        "caption_hook": "Evin uyurken de güvende mi?",
        "scenes": [
            ("home", GOLD, [("ŞAHİN BİLİŞİM", "brand"), ("Güvenli Hayat Teknolojileri", "tag")]),
            ("lens", TEAL, [("Eviniz. İşyeriniz.", "h1"), ("Her an güvende.", "h1"), ("7/24 izleme ve koruma", "body")]),
            ("outdoor", TEAL, [("Kamera Sistemleri", "h2"), ("Net görüntü. Anlık uyarı.", "body")]),
            ("alarm", GOLD, [("Alarm & Geçiş Kontrol", "h2"), ("Yetkisiz girişe karşı koruma", "body")]),
            ("end", GOLD, [("ŞAHİN BİLİŞİM", "brand"), ("Güvenli Hayat Teknolojileri", "tag")], True),
        ],
    },
    {
        "id": "02-kamera-sistemleri",
        "title": "Kamera Sistemleri",
        "caption_hook": "Görmeden güvenlik olmaz.",
        "scenes": [
            ("outdoor", TEAL, [("Kamera Sistemleri", "h1"), ("Her açı güvende", "body")]),
            ("lens", TEAL, [("Net görüntü.", "h1"), ("Anlık uyarı.", "h1")]),
            ("phone", TEAL, [("Telefondan izleyin", "h2"), ("Nerede olursanız olun", "body")]),
            ("home", GOLD, [("Ev ve işyeri için", "h2"), ("Profesyonel kurulum", "body")]),
            ("end", TEAL, [("ŞAHİN BİLİŞİM", "brand"), ("Kamera çözümleri", "tag")], True),
        ],
    },
    {
        "id": "03-alarm-sistemleri",
        "title": "Alarm Sistemleri",
        "caption_hook": "İzinsiz girişe saniyeler içinde müdahale.",
        "scenes": [
            ("alarm", GOLD, [("Alarm Sistemleri", "h1"), ("Anında haberiniz olsun", "body")]),
            ("home", GOLD, [("Kapı. Pencere. Hareket.", "h2"), ("Tam koruma hattı", "body")]),
            ("ops", TEAL, [("Sesli ve mobil uyarı", "h2"), ("Gece gündüz aktif", "body")]),
            ("villa", GOLD, [("Huzurlu bir ev", "h2"), ("Alarm ile başlar", "body")]),
            ("end", GOLD, [("ŞAHİN BİLİŞİM", "brand"), ("Alarm çözümleri", "tag")], True),
        ],
    },
    {
        "id": "04-gecis-kontrol",
        "title": "Geçiş Kontrol",
        "caption_hook": "Kapınızı kimlerin açtığını bilmek ister misiniz?",
        "scenes": [
            ("office", TEAL, [("Geçiş Kontrol", "h1"), ("Yetki sizin elinizde", "body")]),
            ("finger", TEAL, [("Kart · Şifre · Parmak izi", "h2"), ("Modern erişim", "body")]),
            ("office", GOLD, [("Personel takibi", "h2"), ("Güvenli giriş-çıkış", "body")]),
            ("ops", TEAL, [("Kayıt altında", "h2"), ("Şeffaf ve kontrollü", "body")]),
            ("end", TEAL, [("ŞAHİN BİLİŞİM", "brand"), ("Geçiş kontrol sistemleri", "tag")], True),
        ],
    },
    {
        "id": "05-ev-guvenligi",
        "title": "Ev Güvenliği",
        "caption_hook": "Aileniz evdeyken de, dışarıdayken de güvende olsun.",
        "scenes": [
            ("villa", GOLD, [("Ev Güvenliği", "h1"), ("Aileniz için huzur", "body")]),
            ("home", TEAL, [("Kamera + Alarm", "h2"), ("Birlikte daha güçlü", "body")]),
            ("phone", TEAL, [("Mobil bildirim", "h2"), ("Anında bilgilendirme", "body")]),
            ("smart", GOLD, [("Akıllı ev güvenliği", "h2"), ("Teknolojiyle koruma", "body")]),
            ("end", GOLD, [("ŞAHİN BİLİŞİM", "brand"), ("Ev güvenlik paketleri", "tag")], True),
        ],
    },
    {
        "id": "06-isyeri-guvenligi",
        "title": "İşyeri Güvenliği",
        "caption_hook": "İşletmeniz kapalıyken kim bekçilik yapıyor?",
        "scenes": [
            ("shop", TEAL, [("İşyeri Güvenliği", "h1"), ("Dükkanınız korumada", "body")]),
            ("outdoor", TEAL, [("İç ve dış kamera", "h2"), ("360° farkındalık", "body")]),
            ("office", GOLD, [("Personel & ziyaretçi", "h2"), ("Kontrollü erişim", "body")]),
            ("ops", TEAL, [("Kayıt ve izleme", "h2"), ("Kanıt elinizde", "body")]),
            ("end", TEAL, [("ŞAHİN BİLİŞİM", "brand"), ("İşyeri güvenlik çözümleri", "tag")], True),
        ],
    },
    {
        "id": "07-akilli-guvenlik",
        "title": "Akıllı Güvenlik",
        "caption_hook": "Güvenlik artık daha akıllı.",
        "scenes": [
            ("smart", TEAL, [("Akıllı Güvenlik", "h1"), ("Teknolojiyle huzur", "body")]),
            ("phone", TEAL, [("Uzak erişim", "h2"), ("Tek dokunuşla kontrol", "body")]),
            ("lens", GOLD, [("Akıllı algılama", "h2"), ("Gereksiz alarm yok", "body")]),
            ("home", TEAL, [("Ev otomasyonu ile", "h2"), ("Entegre koruma", "body")]),
            ("end", TEAL, [("ŞAHİN BİLİŞİM", "brand"), ("Akıllı güvenlik sistemleri", "tag")], True),
        ],
    },
    {
        "id": "08-7-24-izleme",
        "title": "7/24 İzleme",
        "caption_hook": "Güvenlik uyumaz.",
        "scenes": [
            ("ops", TEAL, [("7/24 İzleme", "h1"), ("Kesintisiz koruma", "body")]),
            ("phone", TEAL, [("Canlı yayın", "h2"), ("Cebinizde güvenlik", "body")]),
            ("outdoor", GOLD, [("Gece görüşü", "h2"), ("Karanlıkta da net", "body")]),
            ("alarm", TEAL, [("Anlık bildirim", "h2"), ("Saniye saniye takip", "body")]),
            ("end", TEAL, [("ŞAHİN BİLİŞİM", "brand"), ("7/24 güvenlik desteği", "tag")], True),
        ],
    },
    {
        "id": "09-darica-kocaeli",
        "title": "Darıca / Kocaeli",
        "caption_hook": "Darıca’da güvenliğin lokal adresi.",
        "scenes": [
            ("home", GOLD, [("Darıca / Kocaeli", "h1"), ("Yerinde keşif & kurulum", "body")]),
            ("outdoor", TEAL, [("Hızlı servis", "h2"), ("Bölgeye özel çözüm", "body")]),
            ("villa", GOLD, [("Ev · İşyeri · Site", "h2"), ("Hepsi için yanınızdayız", "body")]),
            ("shop", TEAL, [("Yerel güven", "h2"), ("Ulaşılabilir destek", "body")]),
            ("end", GOLD, [("ŞAHİN BİLİŞİM", "brand"), ("Darıca güvenlik uzmanı", "tag")], True),
        ],
    },
    {
        "id": "10-site-apartman",
        "title": "Site & Apartman",
        "caption_hook": "Sitenizin ortak alanları gerçekten korunuyor mu?",
        "scenes": [
            ("apt", TEAL, [("Site & Apartman", "h1"), ("Ortak alan güvenliği", "body")]),
            ("outdoor", TEAL, [("Çevre kameraları", "h2"), ("Giriş-çıkış kontrolü", "body")]),
            ("finger", GOLD, [("Kapı otomasyonu", "h2"), ("Yetkili giriş", "body")]),
            ("ops", TEAL, [("Yönetim dostu", "h2"), ("Kayıt ve raporlama", "body")]),
            ("end", TEAL, [("ŞAHİN BİLİŞİM", "brand"), ("Site güvenlik sistemleri", "tag")], True),
        ],
    },
    {
        "id": "11-anlik-uyari",
        "title": "Anlık Uyarı",
        "caption_hook": "Bir hareket olduğunda ilk siz öğrenin.",
        "scenes": [
            ("phone", TEAL, [("Anlık Uyarı", "h1"), ("Cebinize düşer", "body")]),
            ("alarm", GOLD, [("Hareket algılama", "h2"), ("Gerektiğinde alarm", "body")]),
            ("lens", TEAL, [("Görüntülü bildirim", "h2"), ("Ne olduğunu görün", "body")]),
            ("ops", TEAL, [("Hızlı müdahale", "h2"), ("Zaman kaybı yok", "body")]),
            ("end", TEAL, [("ŞAHİN BİLİŞİM", "brand"), ("Anlık güvenlik uyarıları", "tag")], True),
        ],
    },
    {
        "id": "12-neden-sahin",
        "title": "Neden Şahin Bilişim",
        "caption_hook": "Güvenlikte doğru adres neden önemli?",
        "scenes": [
            ("end", GOLD, [("Neden Şahin Bilişim?", "h1"), ("Güvenilir çözüm ortağı", "body")]),
            ("home", TEAL, [("Doğru keşif", "h2"), ("İhtiyaca özel sistem", "body")]),
            ("outdoor", TEAL, [("Kaliteli ekipman", "h2"), ("Profesyonel montaj", "body")]),
            ("ops", GOLD, [("Satış sonrası destek", "h2"), ("Yanınızdayız", "body")]),
            ("end", GOLD, [("ŞAHİN BİLİŞİM", "brand"), ("Güvenli Hayat Teknolojileri", "tag")], True),
        ],
    },
    {
        "id": "13-teklif-alin",
        "title": "Teklif Alın",
        "caption_hook": "Bugün keşif, yarın güvenlik.",
        "scenes": [
            ("villa", GOLD, [("Ücretsiz keşif", "h1"), ("Doğru teklif için ilk adım", "body")]),
            ("home", TEAL, [("İhtiyacınızı dinliyoruz", "h2"), ("Size özel paket", "body")]),
            ("shop", TEAL, [("Ev veya işyeri", "h2"), ("Aynı gün dönüş", "body")]),
            ("phone", GOLD, [("DM’den yazın", "h2"), ("Teklif alın", "body")]),
            ("end", GOLD, [("ŞAHİN BİLİŞİM", "brand"), ("Hemen teklif alın", "tag")], True),
        ],
    },
]


def fonts():
    return {
        "brand": ImageFont.truetype(FONT_DISPLAY, 82),
        "tag": ImageFont.truetype(FONT_SANS, 34),
        "h1": ImageFont.truetype(FONT_DISPLAY, 76),
        "h2": ImageFont.truetype(FONT_DISPLAY, 68),
        "body": ImageFont.truetype(FONT_SANS, 36),
        "bold": ImageFont.truetype(FONT_SANS_B, 40),
        "reg": ImageFont.truetype(FONT_SANS, 34),
        "cta": ImageFont.truetype(FONT_SANS, 34),
    }


def load_bg(key: str) -> Image.Image:
    path = SRC / BG[key]
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    scale = max(W / sw, H / sh)
    nw, nh = int(sw * scale), int(sh * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left, top = (nw - W) // 2, (nh - H) // 2
    return im.crop((left, top, left + W, top + H))


def darken(im: Image.Image, amount: float = 0.42) -> Image.Image:
    base = ImageEnhance.Brightness(im).enhance(0.70)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for y in range(H):
        t = abs(y - H / 2) / (H / 2)
        a = int(amount * 255 * (0.25 + 0.75 * (t**1.1)))
        d.line([(0, y), (W, y)], fill=(8, 12, 22, a))
    return Image.alpha_composite(base.convert("RGBA"), overlay)


def watermark(base_rgba: Image.Image, emblem: Image.Image, opacity: float = 0.34) -> Image.Image:
    ew = int(W * 1.05)
    eh = int(ew * emblem.height / emblem.width)
    em = emblem.resize((ew, eh), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
    r, g, b, a = em.split()
    a = ImageEnhance.Brightness(a).enhance(opacity)
    em = Image.merge("RGBA", (r, g, b, a))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x = (W - ew) // 2
    y = int(H * 0.38 - eh / 2)
    layer.paste(em, (x, y), em)
    return Image.alpha_composite(base_rgba, layer)


def centered(d: ImageDraw.ImageDraw, text: str, y: int, font, fill) -> int:
    bb = d.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (W - tw) // 2
    d.text((x + 3, y + 4), text, font=font, fill=(0, 0, 0, 200))
    d.text((x, y), text, font=font, fill=fill)
    return y + th


def accent(d: ImageDraw.ImageDraw, y: int, color, width: int = 140):
    x0 = (W - width) // 2
    d.rounded_rectangle([x0, y, x0 + width, y + 4], radius=2, fill=color)


def make_frame(bg_key: str, color, lines, fnt, with_contact: bool, emblem: Image.Image) -> Image.Image:
    base = darken(load_bg(bg_key))
    base = watermark(base, emblem, 0.34 if not with_contact else 0.38)
    d = ImageDraw.Draw(base, "RGBA")
    y = 760 if with_contact else 860
    accent(d, y, color, 160 if with_contact else 140)
    y += 28
    for text, style in lines:
        y = centered(d, text, y, fnt[style], WHITE if style != "tag" and style != "body" else MUTED) + 14
        if style == "tag":
            y += 8
    if with_contact:
        y += 28
        for text, style, fill in CONTACT:
            if style == "cta":
                bb = d.textbbox((0, 0), text, font=fnt["cta"])
                tw, th = bb[2] - bb[0], bb[3] - bb[1]
                pad_x, pad_y = 34, 16
                cx = W // 2
                d.rounded_rectangle(
                    [cx - tw // 2 - pad_x, y - pad_y, cx + tw // 2 + pad_x, y + th + pad_y],
                    radius=8,
                    outline=TEAL,
                    width=3,
                )
                d.text((cx - tw // 2, y), text, font=fnt["cta"], fill=WHITE)
            else:
                y = centered(d, text, y, fnt[style], fill) + 16
    return base.convert("RGB")


def render_clip(frame_path: Path, out_path: Path, dur: float, zend: float, motion: str):
    n = int(dur * 30)
    z = f"min(1+({zend}-1)*on/{n},{zend})"
    if motion == "right":
        x = f"(iw-ow/zoom)*on/{n}"
        y = "(ih-oh/zoom)/2"
    elif motion == "left":
        x = f"(iw-ow/zoom)*(1-on/{n})"
        y = "(ih-oh/zoom)/2"
    else:
        x = "(iw-ow/zoom)/2"
        y = "(ih-oh/zoom)/2"
    vf = f"scale=1200:2133,zoompan=z='{z}':x='{x}':y='{y}':d={n}:s=1080x1920:fps=30,format=yuv420p"
    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", str(frame_path),
        "-vf", vf, "-t", str(dur), "-r", "30",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "20",
        str(out_path),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])


def assemble(clips: list[Path], audio: Path, out_mp4: Path, durs: list[float], fade: float = 0.5):
    # Chained xfade offsets: sum(d[0..i]) - (i+1)*fade
    offsets = []
    s = 0.0
    for i in range(len(durs) - 1):
        s += durs[i]
        offsets.append(s - fade * (i + 1))

    inputs = []
    for c in clips:
        inputs += ["-i", str(c)]
    inputs += ["-i", str(audio)]

    fc_parts = []
    prev = "[0:v]"
    for i, off in enumerate(offsets):
        nxt_in = f"[{i+1}:v]"
        out = f"[v{i}]" if i < len(offsets) - 1 else "[vout]"
        fc_parts.append(f"{prev}{nxt_in}xfade=transition=fade:duration={fade}:offset={off:.3f}{out}")
        prev = f"[v{i}]"
    a_idx = len(clips)
    fc_parts.append(
        f"[{a_idx}:a]volume=1.1,afade=t=in:st=0:d=0.5,afade=t=out:st=28.5:d=1.4[aout]"
    )
    fc = "; ".join(fc_parts)
    cmd = [
        "ffmpeg", "-y", *inputs,
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "[aout]", "-t", "30",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "20", "-r", "30",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
        str(out_mp4),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:])


def caption_for(v: dict) -> str:
    return f"""{v['caption_hook']}

ŞAHİN BİLİŞİM — {v['title']}
Güvenli Hayat Teknolojileri

📍 Darıca / Kocaeli
📞 0542 400 95 25
🌐 sahinbilisim.net

Yorumlara düşüncenizi yazın 👇
Teklif için DM atın 📩

#ŞahinBilişim #GüvenliHayatTeknolojileri #{v['id'].split('-',1)[1].replace('-','').title().replace(' ', '')} #KameraSistemleri #AlarmSistemleri #GüvenlikSistemleri #Darıca #Kocaeli #Gebze #EvGüvenliği #İşyeriGüvenliği #CCTV #DM #TeklifAl
"""


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPO_OUT.mkdir(parents=True, exist_ok=True)
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)

    emblem = Image.open(EMBLEM).convert("RGBA")
    fnt = fonts()
    motions = ["in", "right", "in", "left", "in"]
    zooms = [1.10, 1.11, 1.12, 1.10, 1.08]
    # 5 scenes: sum d = 32 => final 30 with 4*0.5 fades
    durs = [6.4, 6.4, 6.4, 6.4, 6.4]

    index = []
    for vi, v in enumerate(VIDEOS, 1):
        print(f"\n=== [{vi}/13] {v['id']} ===", flush=True)
        vdir = WORK / v["id"]
        vdir.mkdir(parents=True, exist_ok=True)
        clips = []
        for si, scene in enumerate(v["scenes"]):
            bg, color, lines = scene[0], scene[1], scene[2]
            with_contact = len(scene) > 3 and scene[3]
            frame = make_frame(bg, color, lines, fnt, with_contact, emblem)
            fp = vdir / f"f{si+1}.png"
            frame.save(fp)
            cp = vdir / f"c{si+1}.mp4"
            render_clip(fp, cp, durs[si], zooms[si], motions[si])
            clips.append(cp)
            print(f"  scene {si+1}/5 ok", flush=True)

        out_name = f"sahin-reels-{v['id']}.mp4"
        out_path = OUT_DIR / out_name
        assemble(clips, AUDIO, out_path, durs)
        shutil.copy(out_path, REPO_OUT / out_name)
        cap = caption_for(v)
        (OUT_DIR / f"sahin-reels-{v['id']}.txt").write_text(cap, encoding="utf-8")
        (REPO_OUT / f"sahin-reels-{v['id']}.txt").write_text(cap, encoding="utf-8")
        index.append({"n": vi, "id": v["id"], "title": v["title"], "file": out_name, "caption_hook": v["caption_hook"]})
        print(f"  -> {out_path}", flush=True)

    (OUT_DIR / "INDEX.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    (REPO_OUT / "INDEX.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")

    # Combined captions markdown
    md = ["# Şahin Bilişim — 13 Instagram Reels\n"]
    for item in index:
        md.append(f"## {item['n']:02d}. {item['title']}\n")
        md.append(f"**Dosya:** `{item['file']}`\n")
        md.append("```")
        md.append((OUT_DIR / item["file"].replace(".mp4", ".txt")).read_text(encoding="utf-8").strip())
        md.append("```\n")
    (OUT_DIR / "TUM_CAPTIONLAR.md").write_text("\n".join(md), encoding="utf-8")
    (REPO_OUT / "TUM_CAPTIONLAR.md").write_text("\n".join(md), encoding="utf-8")
    print("\nALL DONE", flush=True)


if __name__ == "__main__":
    main()
