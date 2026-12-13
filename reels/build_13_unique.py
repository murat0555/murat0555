#!/usr/bin/env python3
"""13 uniquely designed Instagram Reels for Şahin Bilişim."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path("/agent/repos/murat0555/reels")
SRC = Path("/opt/cursor/artifacts/assets")
OUT_DIR = Path("/opt/cursor/artifacts/sahin-bilisim-reels/batch-13")
REPO_OUT = ROOT / "batch-13"
WORK = ROOT / "batch_work_unique"
EMBLEM = ROOT / "brand" / "emblem_teal.png"
AUDIO = ROOT / "audio" / "bed.m4a"

W, H = 1080, 1920
WHITE = (245, 247, 250)
MUTED = (190, 200, 210)

FONT_SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FONT_SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"

TEAL = (46, 196, 182)
GOLD = (232, 168, 56)
AMBER = (220, 120, 40)
CYAN = (80, 210, 230)
STEEL = (140, 170, 190)
SAGE = (120, 180, 140)
CORAL = (230, 100, 90)


def img(name: str) -> Path:
    p = SRC / name
    if not p.exists():
        # try jpg if png requested or vice versa
        alt = p.with_suffix(".jpg") if p.suffix == ".png" else p.with_suffix(".png")
        if alt.exists():
            return alt
        raise FileNotFoundError(name)
    return p


VIDEOS = [
    {
        "id": "01-guvenli-hayat",
        "title": "Güvenli Hayat Teknolojileri",
        "hook": "Evin uyurken de güvende mi? 🏠🔒",
        "accent": GOLD,
        "layout": "center",
        "wm": 0.28,
        "bgs": ["v01-pool-villa.jpg", "sb-scene-01-home-night.jpg", "sb-scene-02-camera.jpg", "sb-scene-04-smarthome.jpg", "sb-scene-05-brand-end.jpg"],
        "copy": [
            [("ŞAHİN BİLİŞİM", "serif", 86), ("Güvenli Hayat Teknolojileri", "sans", 34)],
            [("Eviniz. İşyeriniz.", "serif", 74), ("Her an güvende.", "serif", 74)],
            [("Kamera · Alarm · Kontrol", "sansb", 40), ("Teknolojiyle koruma", "sans", 34)],
            [("7/24 huzur", "serif", 80), ("Güvenli hayat burada başlar", "sans", 34)],
            [("ŞAHİN BİLİŞİM", "serif", 78), ("Güvenli Hayat Teknolojileri", "sans", 34)],
        ],
    },
    {
        "id": "02-kamera-sistemleri",
        "title": "Kamera Sistemleri",
        "hook": "Görmeden güvenlik olmaz. 📹",
        "accent": TEAL,
        "layout": "bottom_stack",
        "wm": 0.22,
        "bgs": ["v02-rain-cam.jpg", "sb-scene-06-outdoor-cams.jpg", "sb-scene-02-camera.jpg", "sb-bg-mobile-monitor.jpg", "sb-scene-01-home-night.jpg"],
        "copy": [
            [("KAMERA", "serif", 96), ("Sistemleri", "sansb", 48)],
            [("Net görüntü", "serif", 78), ("Anlık uyarı", "serif", 78)],
            [("İç · Dış · Gece görüş", "sansb", 40), ("Her açı güvende", "sans", 34)],
            [("Telefondan izle", "serif", 72), ("Nerede olursan ol", "sans", 34)],
            [("ŞAHİN BİLİŞİM", "serif", 70), ("Kamera çözümleri", "sans", 34)],
        ],
    },
    {
        "id": "03-alarm-sistemleri",
        "title": "Alarm Sistemleri",
        "hook": "İzinsiz girişe saniyeler içinde haberiniz olsun. 🚨",
        "accent": AMBER,
        "layout": "left_bar",
        "wm": 0.18,
        "bgs": ["v03-alarm-glow.jpg", "sb-scene-03-alarm.jpg", "sb-scene-01-home-night.jpg", "sb-bg-ops-desk.jpg", "sb-bg-villa-morning.jpg"],
        "copy": [
            [("ALARM", "serif", 92), ("Sistemleri", "sansb", 44)],
            [("Kapı · Pencere · Hareket", "sansb", 38), ("Tam koruma hattı", "sans", 34)],
            [("Anında bildirim", "serif", 72), ("Sesli + mobil uyarı", "sans", 34)],
            [("Gece de aktif", "serif", 76), ("Huzur kesintisiz", "sans", 34)],
            [("ŞAHİN BİLİŞİM", "serif", 70), ("Alarm çözümleri", "sans", 34)],
        ],
    },
    {
        "id": "04-gecis-kontrol",
        "title": "Geçiş Kontrol",
        "hook": "Kapınızı kimlerin açtığını bilmek ister misiniz? 🔐",
        "accent": CYAN,
        "layout": "top_banner",
        "wm": 0.20,
        "bgs": ["v04-turnstile.jpg", "sb-bg-office-access.jpg", "sb-bg-fingerprint.jpg", "sb-bg-ops-desk.jpg", "sb-scene-05-brand-end.jpg"],
        "copy": [
            [("GEÇİŞ KONTROL", "serif", 64), ("Yetki sizin elinizde", "sans", 34)],
            [("Kart · Şifre · Parmak izi", "sansb", 38), ("Modern erişim", "sans", 34)],
            [("Personel takibi", "serif", 70), ("Kayıt altında giriş", "sans", 34)],
            [("Güvenli koridor", "serif", 72), ("Şeffaf kontrol", "sans", 34)],
            [("ŞAHİN BİLİŞİM", "serif", 70), ("Geçiş kontrol sistemleri", "sans", 34)],
        ],
    },
    {
        "id": "05-ev-guvenligi",
        "title": "Ev Güvenliği",
        "hook": "Aileniz evdeyken de, dışarıdayken de güvende olsun. 🏡",
        "accent": GOLD,
        "layout": "soft_center",
        "wm": 0.24,
        "bgs": ["v05-living-room.jpg", "sb-bg-villa-morning.jpg", "sb-scene-04-smarthome.jpg", "sb-bg-mobile-monitor.jpg", "sb-scene-01-home-night.jpg"],
        "copy": [
            [("Ev Güvenliği", "serif", 78), ("Aileniz için huzur", "sans", 34)],
            [("Kamera + Alarm", "serif", 70), ("Birlikte daha güçlü", "sans", 34)],
            [("Mobil bildirim", "serif", 74), ("Anında bilgilendirme", "sans", 34)],
            [("Akıllı ev koruması", "serif", 68), ("Teknolojiyle güven", "sans", 34)],
            [("ŞAHİN BİLİŞİM", "serif", 70), ("Ev güvenlik paketleri", "sans", 34)],
        ],
    },
    {
        "id": "06-isyeri-guvenligi",
        "title": "İşyeri Güvenliği",
        "hook": "İşletmeniz kapalıyken kim bekçilik yapıyor? 🏪",
        "accent": STEEL,
        "layout": "corner",
        "wm": 0.20,
        "bgs": ["v06-warehouse.jpg", "sb-bg-shop.jpg", "sb-scene-06-outdoor-cams.jpg", "sb-bg-office-access.jpg", "sb-bg-ops-desk.jpg"],
        "copy": [
            [("İşyeri Güvenliği", "serif", 70), ("Dükkanınız korumada", "sans", 34)],
            [("İç ve dış kamera", "serif", 68), ("360° farkındalık", "sans", 34)],
            [("Personel & ziyaretçi", "sansb", 38), ("Kontrollü erişim", "sans", 34)],
            [("Kayıt ve izleme", "serif", 72), ("Kanıt elinizde", "sans", 34)],
            [("ŞAHİN BİLİŞİM", "serif", 70), ("İşyeri güvenlik çözümleri", "sans", 34)],
        ],
    },
    {
        "id": "07-akilli-guvenlik",
        "title": "Akıllı Güvenlik",
        "hook": "Güvenlik artık daha akıllı. 📱",
        "accent": TEAL,
        "layout": "boxed",
        "wm": 0.26,
        "bgs": ["v07-smart-tablet.jpg", "sb-scene-04-smarthome.jpg", "sb-bg-mobile-monitor.jpg", "sb-scene-02-camera.jpg", "sb-scene-05-brand-end.jpg"],
        "copy": [
            [("Akıllı Güvenlik", "serif", 74), ("Teknolojiyle huzur", "sans", 34)],
            [("Uzak erişim", "serif", 78), ("Tek dokunuşla kontrol", "sans", 34)],
            [("Akıllı algılama", "serif", 72), ("Gereksiz alarm yok", "sans", 34)],
            [("Entegre koruma", "serif", 74), ("Ev otomasyonu ile", "sans", 34)],
            [("ŞAHİN BİLİŞİM", "serif", 70), ("Akıllı güvenlik sistemleri", "sans", 34)],
        ],
    },
    {
        "id": "08-7-24-izleme",
        "title": "7/24 İzleme",
        "hook": "Güvenlik uyumaz. 👁️",
        "accent": CYAN,
        "layout": "split",
        "wm": 0.22,
        "bgs": ["v08-monitor-wall.jpg", "sb-bg-ops-desk.jpg", "sb-bg-mobile-monitor.jpg", "sb-scene-06-outdoor-cams.jpg", "sb-scene-03-alarm.jpg"],
        "copy": [
            [("7 / 24", "serif", 110), ("İZLEME", "sansb", 56)],
            [("Canlı yayın", "serif", 76), ("Cebinizde güvenlik", "sans", 34)],
            [("Gece görüşü", "serif", 78), ("Karanlıkta da net", "sans", 34)],
            [("Anlık bildirim", "serif", 74), ("Saniye saniye takip", "sans", 34)],
            [("ŞAHİN BİLİŞİM", "serif", 70), ("7/24 güvenlik desteği", "sans", 34)],
        ],
    },
    {
        "id": "09-darica-kocaeli",
        "title": "Darıca / Kocaeli",
        "hook": "Darıca’da güvenliğin lokal adresi. 📍",
        "accent": GOLD,
        "layout": "magazine",
        "wm": 0.24,
        "bgs": ["v09-darica-street.jpg", "sb-scene-01-home-night.jpg", "sb-bg-villa-morning.jpg", "sb-bg-shop.jpg", "sb-bg-apartment.jpg"],
        "copy": [
            [("DARICA", "serif", 100), ("Kocaeli", "sansb", 48)],
            [("Yerinde keşif", "serif", 74), ("Hızlı kurulum", "sans", 34)],
            [("Ev · İşyeri · Site", "sansb", 40), ("Bölgeye özel çözüm", "sans", 34)],
            [("Yerel güven", "serif", 78), ("Ulaşılabilir destek", "sans", 34)],
            [("ŞAHİN BİLİŞİM", "serif", 70), ("Darıca güvenlik uzmanı", "sans", 34)],
        ],
    },
    {
        "id": "10-site-apartman",
        "title": "Site & Apartman",
        "hook": "Sitenizin ortak alanları gerçekten korunuyor mu? 🏢",
        "accent": SAGE,
        "layout": "panel_bottom",
        "wm": 0.20,
        "bgs": ["v10-gate-entrance.jpg", "sb-bg-apartment.jpg", "sb-scene-06-outdoor-cams.jpg", "sb-bg-fingerprint.jpg", "sb-bg-ops-desk.jpg"],
        "copy": [
            [("Site & Apartman", "serif", 68), ("Ortak alan güvenliği", "sans", 34)],
            [("Çevre kameraları", "serif", 70), ("Giriş-çıkış kontrolü", "sans", 34)],
            [("Kapı otomasyonu", "serif", 70), ("Yetkili giriş", "sans", 34)],
            [("Yönetim dostu", "serif", 74), ("Kayıt ve raporlama", "sans", 34)],
            [("ŞAHİN BİLİŞİM", "serif", 70), ("Site güvenlik sistemleri", "sans", 34)],
        ],
    },
    {
        "id": "11-anlik-uyari",
        "title": "Anlık Uyarı",
        "hook": "Bir hareket olduğunda ilk siz öğrenin. ⚡",
        "accent": CORAL,
        "layout": "pulse",
        "wm": 0.18,
        "bgs": ["v11-phone-alert.jpg", "sb-bg-mobile-monitor.jpg", "sb-scene-03-alarm.jpg", "sb-scene-02-camera.jpg", "sb-bg-ops-desk.jpg"],
        "copy": [
            [("ANLIK", "serif", 100), ("UYARI", "sansb", 64)],
            [("Cebinize düşer", "serif", 72), ("Saniyesinde haber", "sans", 34)],
            [("Hareket algılama", "serif", 68), ("Gerektiğinde alarm", "sans", 34)],
            [("Görüntülü bildirim", "serif", 66), ("Ne olduğunu görün", "sans", 34)],
            [("ŞAHİN BİLİŞİM", "serif", 70), ("Anlık güvenlik uyarıları", "sans", 34)],
        ],
    },
    {
        "id": "12-neden-sahin",
        "title": "Neden Şahin Bilişim",
        "hook": "Güvenlikte doğru adres neden önemli? ✅",
        "accent": GOLD,
        "layout": "brand_heavy",
        "wm": 0.36,
        "bgs": ["v12-installer-desk.jpg", "sb-scene-05-brand-end.jpg", "sb-scene-01-home-night.jpg", "sb-scene-06-outdoor-cams.jpg", "sb-bg-ops-desk.jpg"],
        "copy": [
            [("Neden Şahin?", "serif", 76), ("Güvenilir çözüm ortağı", "sans", 34)],
            [("Doğru keşif", "serif", 78), ("İhtiyaca özel sistem", "sans", 34)],
            [("Kaliteli ekipman", "serif", 72), ("Profesyonel montaj", "sans", 34)],
            [("Satış sonrası destek", "serif", 64), ("Yanınızdayız", "sans", 34)],
            [("ŞAHİN BİLİŞİM", "serif", 74), ("Güvenli Hayat Teknolojileri", "sans", 34)],
        ],
    },
    {
        "id": "13-teklif-alin",
        "title": "Teklif Alın",
        "hook": "Bugün keşif, yarın güvenlik. 📩",
        "accent": TEAL,
        "layout": "cta",
        "wm": 0.24,
        "bgs": ["v13-quote-desk.jpg", "sb-bg-villa-morning.jpg", "sb-scene-01-home-night.jpg", "sb-bg-shop.jpg", "sb-bg-mobile-monitor.jpg"],
        "copy": [
            [("Ücretsiz Keşif", "serif", 78), ("Doğru teklif için ilk adım", "sans", 34)],
            [("Sizi dinliyoruz", "serif", 74), ("Size özel paket", "sans", 34)],
            [("Ev veya işyeri", "serif", 74), ("Aynı gün dönüş", "sans", 34)],
            [("DM’den yazın", "serif", 78), ("Teklif alın", "sansb", 44)],
            [("ŞAHİN BİLİŞİM", "serif", 72), ("Hemen teklif alın", "sans", 34)],
        ],
    },
]


def font(kind: str, size: int):
    path = {"serif": FONT_SERIF, "sans": FONT_SANS, "sansb": FONT_SANS_B}[kind]
    return ImageFont.truetype(path, size)


def load_bg(filename: str) -> Image.Image:
    im = Image.open(img(filename)).convert("RGB")
    sw, sh = im.size
    scale = max(W / sw, H / sh)
    nw, nh = int(sw * scale), int(sh * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left, top = (nw - W) // 2, (nh - H) // 2
    return im.crop((left, top, left + W, top + H))


def darken(im: Image.Image, amount: float = 0.45) -> Image.Image:
    base = ImageEnhance.Brightness(im).enhance(0.68)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for y in range(H):
        t = abs(y - H / 2) / (H / 2)
        a = int(amount * 255 * (0.22 + 0.78 * (t**1.05)))
        d.line([(0, y), (W, y)], fill=(8, 12, 22, a))
    return Image.alpha_composite(base.convert("RGBA"), overlay)


def watermark(base: Image.Image, emblem: Image.Image, opacity: float) -> Image.Image:
    ew = int(W * 1.08)
    eh = int(ew * emblem.height / emblem.width)
    em = emblem.resize((ew, eh), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(0.9))
    r, g, b, a = em.split()
    a = ImageEnhance.Brightness(a).enhance(opacity)
    em = Image.merge("RGBA", (r, g, b, a))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(em, ((W - ew) // 2, int(H * 0.36 - eh / 2)), em)
    return Image.alpha_composite(base, layer)


def text_block(d, lines, x_mode, y0, accent, align="center"):
    y = y0
    max_w = 0
    measured = []
    for text, kind, size in lines:
        f = font(kind, size)
        bb = d.textbbox((0, 0), text, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        measured.append((text, f, tw, th))
        max_w = max(max_w, tw)
    for i, (text, f, tw, th) in enumerate(measured):
        if align == "left":
            x = 90
        elif align == "right":
            x = W - 90 - tw
        else:
            x = (W - tw) // 2
        d.text((x + 3, y + 4), text, font=f, fill=(0, 0, 0, 210))
        fill = WHITE if i == 0 or kind_is_head(lines[i][1], lines[i][2]) else MUTED
        # first line white, subsequent muted unless sansb large
        if i == 0:
            fill = WHITE
        elif lines[i][1] == "sansb":
            fill = WHITE
        else:
            fill = MUTED
        d.text((x, y), text, font=f, fill=fill)
        y += th + (18 if i == 0 else 14)
    return y, max_w


def kind_is_head(kind, size):
    return kind == "serif" or size >= 60


def draw_layout(base: Image.Image, layout: str, accent, lines, contact: bool) -> Image.Image:
    d = ImageDraw.Draw(base, "RGBA")
    if layout == "center":
        accent_line(d, 820, accent)
        text_block(d, lines, "c", 860, accent, "center")
    elif layout == "bottom_stack":
        # bottom gradient plate
        plate = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pd = ImageDraw.Draw(plate)
        for y in range(1100, H):
            a = int(200 * ((y - 1100) / (H - 1100)) ** 0.7)
            pd.line([(0, y), (W, y)], fill=(5, 10, 18, a))
        base = Image.alpha_composite(base, plate)
        d = ImageDraw.Draw(base, "RGBA")
        accent_line(d, 1280, accent, 180)
        text_block(d, lines, "c", 1320, accent, "center")
    elif layout == "left_bar":
        d.rectangle([48, 200, 62, H - 280], fill=accent)
        text_block(d, lines, "l", 780, accent, "left")
    elif layout == "top_banner":
        banner = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(banner)
        for y in range(0, 520):
            a = int(170 * (1 - y / 520))
            bd.line([(0, y), (W, y)], fill=(6, 12, 20, a))
        base = Image.alpha_composite(base, banner)
        d = ImageDraw.Draw(base, "RGBA")
        accent_line(d, 160, accent, 120)
        text_block(d, lines, "c", 200, accent, "center")
    elif layout == "soft_center":
        # soft oval vignette already; gold thin dual lines
        accent_line(d, 900, accent, 90)
        accent_line(d, 912, accent, 40)
        text_block(d, lines, "c", 940, accent, "center")
    elif layout == "corner":
        text_block(d, lines, "l", 1450, accent, "left")
        d.rectangle([70, 1420, 70 + 120, 1426], fill=accent)
    elif layout == "boxed":
        # translucent box mid
        box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(box)
        bd.rounded_rectangle([70, 780, W - 70, 1180], radius=22, fill=(8, 14, 24, 150), outline=accent + (180,), width=3)
        base = Image.alpha_composite(base, box)
        d = ImageDraw.Draw(base, "RGBA")
        text_block(d, lines, "c", 860, accent, "center")
    elif layout == "split":
        text_block(d, [lines[0]], "c", 220, accent, "center")
        if len(lines) > 1:
            accent_line(d, 1500, accent, 100)
            text_block(d, lines[1:], "c", 1540, accent, "center")
        else:
            text_block(d, lines, "c", 860, accent, "center")
    elif layout == "magazine":
        # oversized first word feel already in copy
        d.rectangle([80, 760, 80 + 8, 1100], fill=accent)
        text_block(d, lines, "l", 780, accent, "left")
    elif layout == "panel_bottom":
        panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pd = ImageDraw.Draw(panel)
        pd.rounded_rectangle([40, 1180, W - 40, 1680], radius=28, fill=(10, 16, 26, 175))
        base = Image.alpha_composite(base, panel)
        d = ImageDraw.Draw(base, "RGBA")
        accent_line(d, 1220, accent, 100)
        text_block(d, lines, "c", 1260, accent, "center")
    elif layout == "pulse":
        # accent rings suggestion via lines
        accent_line(d, 700, accent, 60)
        accent_line(d, 714, accent, 120)
        accent_line(d, 728, accent, 60)
        text_block(d, lines, "c", 780, accent, "center")
    elif layout == "brand_heavy":
        accent_line(d, 980, accent, 160)
        text_block(d, lines, "c", 1020, accent, "center")
    elif layout == "cta":
        accent_line(d, 860, accent, 140)
        y, _ = text_block(d, lines, "c", 900, accent, "center")
        # big outline button under text if last scene handled outside
    else:
        text_block(d, lines, "c", 860, accent, "center")

    if contact:
        draw_contact(d, accent)
    return base


def accent_line(d, y, color, width=140):
    x0 = (W - width) // 2
    d.rounded_rectangle([x0, y, x0 + width, y + 5], radius=2, fill=color)


def draw_contact(d, accent):
    y = 1480
    # if layout already low, nudge
    items = [
        ("Darıca / Kocaeli", FONT_SANS_B, 38, accent),
        ("0542 400 95 25", FONT_SANS_B, 38, WHITE),
        ("sahinbilisim.net", FONT_SANS, 32, MUTED),
    ]
    for text, fp, size, fill in items:
        f = ImageFont.truetype(fp, size)
        bb = d.textbbox((0, 0), text, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x = (W - tw) // 2
        d.text((x, y), text, font=f, fill=fill)
        y += th + 14
    cta = "DM · Teklif Alın"
    f = ImageFont.truetype(FONT_SANS, 34)
    bb = d.textbbox((0, 0), cta, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, pad_y = 34, 16
    cx = W // 2
    d.rounded_rectangle([cx - tw // 2 - pad_x, y - pad_y, cx + tw // 2 + pad_x, y + th + pad_y], radius=10, outline=accent, width=3)
    d.text((cx - tw // 2, y), cta, font=f, fill=WHITE)


def make_frame(v, scene_idx, emblem) -> Image.Image:
    bg = load_bg(v["bgs"][scene_idx])
    base = darken(bg, 0.40 if v["layout"] != "soft_center" else 0.32)
    base = watermark(base, emblem, v["wm"])
    contact = scene_idx == len(v["copy"]) - 1
    # For contact scenes, reduce overlapping by using safer layouts
    lines = v["copy"][scene_idx]
    if contact and v["layout"] in {"bottom_stack", "corner", "panel_bottom", "split"}:
        # force a cleaner end card arrangement
        base = draw_end_card(base, v["accent"], lines)
    else:
        base = draw_layout(base, v["layout"], v["accent"], lines, contact=contact and v["layout"] not in {"bottom_stack", "corner", "panel_bottom", "split"})
        if contact and v["layout"] not in {"bottom_stack", "corner", "panel_bottom", "split"}:
            pass  # contact already drawn inside draw_layout
    return base.convert("RGB")


def draw_end_card(base, accent, lines):
    d = ImageDraw.Draw(base, "RGBA")
    # dark lower veil
    veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(veil)
    for y in range(900, H):
        a = int(210 * ((y - 900) / (H - 900)) ** 0.65)
        vd.line([(0, y), (W, y)], fill=(6, 10, 18, a))
    base = Image.alpha_composite(base, veil)
    d = ImageDraw.Draw(base, "RGBA")
    accent_line(d, 980, accent, 150)
    text_block(d, lines, "c", 1020, accent, "center")
    draw_contact(d, accent)
    return base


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
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "19",
        str(out),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])


def assemble(clips, durs, out_mp4, fade=0.5):
    offsets = []
    s = 0.0
    for i in range(len(durs) - 1):
        s += durs[i]
        offsets.append(s - fade * (i + 1))
    inputs = []
    for c in clips:
        inputs += ["-i", str(c)]
    inputs += ["-i", str(AUDIO)]
    parts = []
    prev = "[0:v]"
    for i, off in enumerate(offsets):
        out = f"[v{i}]" if i < len(offsets) - 1 else "[vout]"
        parts.append(f"{prev}[{i+1}:v]xfade=transition=fade:duration={fade}:offset={off:.3f}{out}")
        prev = f"[v{i}]"
    parts.append(f"[{len(clips)}:a]volume=1.1,afade=t=in:st=0:d=0.5,afade=t=out:st=28.5:d=1.4[aout]")
    cmd = [
        "ffmpeg", "-y", *inputs, "-filter_complex", "; ".join(parts),
        "-map", "[vout]", "-map", "[aout]", "-t", "30",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "19", "-r", "30",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out_mp4),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:])


def caption(v):
    tags = "#ŞahinBilişim #GüvenliHayatTeknolojileri #KameraSistemleri #AlarmSistemleri #GüvenlikSistemleri #Darıca #Kocaeli #Gebze #CCTV #DM #TeklifAl"
    return f"""{v['hook']}

ŞAHİN BİLİŞİM — {v['title']}
Güvenli Hayat Teknolojileri

📍 Darıca / Kocaeli
📞 0542 400 95 25
🌐 sahinbilisim.net

Yorumlara düşüncenizi yazın 👇
Teklif için DM atın 📩

{tags}
"""


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPO_OUT.mkdir(parents=True, exist_ok=True)
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    emblem = Image.open(EMBLEM).convert("RGBA")
    durs = [6.4] * 5
    motions = ["in", "right", "up", "left", "in"]
    zooms = [1.12, 1.10, 1.14, 1.09, 1.07]
    index = []
    all_caps = []

    for i, v in enumerate(VIDEOS, 1):
        print(f"\n=== [{i}/13] {v['id']} layout={v['layout']} ===", flush=True)
        vdir = WORK / v["id"]
        vdir.mkdir()
        clips = []
        for si in range(5):
            frame = make_frame(v, si, emblem)
            fp = vdir / f"f{si+1}.png"
            frame.save(fp)
            cp = vdir / f"c{si+1}.mp4"
            render_clip(fp, cp, durs[si], zooms[si], motions[si])
            clips.append(cp)
            print(f"  scene {si+1}/5", flush=True)
        out_name = f"sahin-reels-{v['id']}.mp4"
        out_path = OUT_DIR / out_name
        assemble(clips, durs, out_path)
        shutil.copy(out_path, REPO_OUT / out_name)
        cap = caption(v)
        (OUT_DIR / out_name.replace(".mp4", ".txt")).write_text(cap, encoding="utf-8")
        (REPO_OUT / out_name.replace(".mp4", ".txt")).write_text(cap, encoding="utf-8")
        all_caps.append(f"===== {i:02d}. {v['title']} | {out_name} =====\n{cap}")
        index.append({"n": i, "id": v["id"], "title": v["title"], "layout": v["layout"], "file": out_name})
        print(f"  -> {out_path}", flush=True)

    (OUT_DIR / "INDEX.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    (REPO_OUT / "INDEX.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "HAZIR_CAPTIONLAR.txt").write_text("\n".join(all_caps), encoding="utf-8")
    (REPO_OUT / "HAZIR_CAPTIONLAR.txt").write_text("\n".join(all_caps), encoding="utf-8")
    print("\nALL UNIQUE DONE", flush=True)


if __name__ == "__main__":
    main()
