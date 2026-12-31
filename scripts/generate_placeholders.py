#!/usr/bin/env python3
"""
Gera os 11 placeholders arquitetonicos em WebP 9:16 (desktop + variante -sm.webp)
calibrados para a geometria real dos 11 renders do Google Flow entregues pelo Muse
(todas 9:16; hero-retrato com modelo a direita e espaco negativo travertino a esquerda).
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "assets" / "images"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SIZE_LG = (900, 1600)   # 9:16 high-res
SIZE_SM = (540, 960)    # 9:16 mobile


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def add_warm_grain(img: Image.Image, amount: float = 5.0, seed: int = 7) -> Image.Image:
    rng = random.Random(seed)
    w, h = img.size
    noise = Image.new("L", (w // 2, h // 2))
    px = noise.load()
    for y in range(h // 2):
        for x in range(w // 2):
            px[x, y] = int(128 + rng.uniform(-amount, amount))
    noise = noise.resize((w, h), Image.Resampling.BILINEAR)
    return Image.blend(img.convert("RGB"), Image.merge("RGB", (noise, noise, noise)), 0.045)


def vertical_gradient(
    size: tuple[int, int],
    top: tuple[int, int, int],
    bottom: tuple[int, int, int],
) -> Image.Image:
    w, h = size
    img = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        draw.line([(0, y), (w, y)], fill=c)
    return img


def radial_glow(
    size: tuple[int, int],
    center: tuple[float, float],
    radius: float,
    color: tuple[int, int, int],
    max_alpha: int,
) -> Image.Image:
    w, h = size
    sw, sh = max(1, w // 4), max(1, h // 4)
    layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    px = layer.load()
    cx, cy = center[0] * sw, center[1] * sh
    rad = radius * max(sw, sh)
    for y in range(sh):
        dy = y - cy
        for x in range(sw):
            dx = x - cx
            dist = math.hypot(dx, dy)
            if dist < rad:
                k = 1.0 - (dist / rad)
                a = int(max_alpha * (k ** 2.1))
                px[x, y] = (color[0], color[1], color[2], a)
    return layer.resize((w, h), Image.Resampling.BICUBIC)


def save_responsive(img: Image.Image, slug: str) -> None:
    img.save(OUT_DIR / f"{slug}.webp", "WEBP", quality=88, method=6)
    img.resize(SIZE_SM, Image.Resampling.LANCZOS).save(OUT_DIR / f"{slug}-sm.webp", "WEBP", quality=85, method=6)


def build_travertino_base(size: tuple[int, int], seed: int = 21) -> Image.Image:
    w, h = size
    img = vertical_gradient((w, h), (247, 242, 232), (235, 224, 208)).convert("RGBA")
    veins = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    vd = ImageDraw.Draw(veins)
    rng = random.Random(seed)
    for i in range(48):
        y0 = int(rng.uniform(0, h))
        amp = rng.uniform(5, 18)
        freq = rng.uniform(0.003, 0.008)
        phase = rng.uniform(0, 6.28)
        pts = [(x, y0 + int(math.sin(x * freq + phase) * amp)) for x in range(0, w + 30, 30)]
        alpha = rng.randint(10, 26)
        color = (182, 162, 136, alpha) if i % 2 == 0 else (255, 252, 246, alpha + 8)
        vd.line(pts, fill=color, width=rng.randint(2, 8))
    veins = veins.filter(ImageFilter.GaussianBlur(radius=4))
    img = Image.alpha_composite(img, veins)

    sun = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sun)
    sd.polygon([(int(w * 0.50), 0), (w, 0), (int(w * 0.68), h), (int(w * 0.14), h)], fill=(255, 250, 241, 68))
    sun = sun.filter(ImageFilter.GaussianBlur(radius=44))
    img = Image.alpha_composite(img, sun)
    return img


def build_hero_retrato() -> Image.Image:
    """
    9:16 editorial sobre travertino com espaco negativo limpo a esquerda e
    silhueta escultorica editorial deslocada a direita (cx ~ 0.63).
    Calibrado exatamente para a composicao do render #1 do Flow.
    """
    w, h = SIZE_LG
    base = build_travertino_base((w, h), seed=13)
    base = Image.alpha_composite(base, radial_glow((w, h), (0.78, 0.22), 0.52, (255, 248, 232), 110))

    scale = 2
    mw, mh = w * scale, h * scale
    mask = Image.new("L", (mw, mh), 0)
    md = ImageDraw.Draw(mask)

    cx = 0.62  # modelo deslocada para a direita, espaco negativo a esquerda
    # Ombros/drapeado editorial
    md.ellipse([int(mw * (cx - 0.44)), int(mh * 0.47), int(mw * (cx + 0.46)), int(mh * 1.12)], fill=255)
    # Pescoco
    md.polygon(
        [
            (int(mw * (cx - 0.09)), int(mh * 0.34)),
            (int(mw * (cx + 0.09)), int(mh * 0.34)),
            (int(mw * (cx + 0.13)), int(mh * 0.52)),
            (int(mw * (cx - 0.12)), int(mh * 0.52)),
        ],
        fill=255,
    )
    # Coque editorial atras da cabeca
    md.ellipse([int(mw * (cx + 0.05)), int(mh * 0.16), int(mw * (cx + 0.27)), int(mh * 0.30)], fill=255)
    # Cabeca (oval editorial voltada levemente a esquerda)
    md.ellipse([int(mw * (cx - 0.19)), int(mh * 0.13), int(mw * (cx + 0.19)), int(mh * 0.40)], fill=255)

    mask = mask.filter(ImageFilter.GaussianBlur(radius=4)).resize((w, h), Image.Resampling.LANCZOS)

    figure = vertical_gradient((w, h), (222, 196, 170), (164, 130, 102)).convert("RGBA")
    figure = Image.alpha_composite(figure, radial_glow((w, h), (0.48, 0.26), 0.32, (253, 243, 226), 195))
    figure = Image.alpha_composite(figure, radial_glow((w, h), (0.78, 0.34), 0.36, (72, 50, 36), 150))
    figure = Image.alpha_composite(figure, radial_glow((w, h), (0.58, 0.72), 0.40, (242, 234, 220), 210))

    drape = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(drape)
    dd.polygon(
        [
            (int(w * 0.20), h),
            (int(w * 0.38), int(h * 0.58)),
            (int(w * 0.62), int(h * 0.66)),
            (int(w * 0.88), int(h * 0.55)),
            (w, h),
        ],
        fill=(244, 236, 224, 220),
    )
    dd.arc([int(w * 0.43), int(h * 0.13), int(w * 0.81), int(h * 0.40)], start=115, end=255, fill=(255, 247, 232, 165), width=5)
    drape = drape.filter(ImageFilter.GaussianBlur(radius=3))
    figure = Image.alpha_composite(figure, drape)

    out = base.copy()
    out.paste(figure, (0, 0), mask)
    return add_warm_grain(out.convert("RGB"), amount=4.5, seed=17)


def build_textura_travertino() -> Image.Image:
    base = build_travertino_base(SIZE_LG, seed=29)
    base = Image.alpha_composite(base, radial_glow(SIZE_LG, (0.76, 0.22), 0.52, (218, 186, 126), 52))
    return add_warm_grain(base.convert("RGB"), amount=5.5, seed=31)


def build_plate(
    slug: str,
    palette: tuple[tuple[int, int, int], tuple[int, int, int]],
    motif: str,
    code: str,
    dark: bool = False,
    seed: int = 1,
) -> Image.Image:
    w, h = SIZE_LG
    img = vertical_gradient((w, h), palette[0], palette[1]).convert("RGBA")
    glow_c = (218, 180, 108) if dark else (255, 250, 241)
    img = Image.alpha_composite(img, radial_glow((w, h), (0.76, 0.22), 0.58, glow_c, 84 if dark else 128))
    img = Image.alpha_composite(img, radial_glow((w, h), (0.18, 0.84), 0.50, (34, 22, 16) if dark else (196, 174, 146), 76))

    art = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(art)
    gold = (213, 177, 99, 175) if dark else (154, 116, 43, 155)
    soft_gold = (213, 177, 99, 78) if dark else (154, 116, 43, 66)
    stone_l = (247, 242, 232, 36) if dark else (253, 251, 247, 175)
    stone_m = (84, 62, 48, 120) if dark else (218, 203, 183, 150)

    if motif == "clinica":
        # Arco arquitetonico vertical de marmore branco e filetes dourados
        d.rounded_rectangle([96, 140, w - 96, h - 180], radius=320, fill=stone_l, outline=gold, width=3)
        d.rounded_rectangle([168, 260, w - 168, h - 180], radius=240, fill=stone_m, outline=soft_gold, width=2)
        d.line([(w // 2 - 12, 260), (w // 2 - 12, h - 220)], fill=gold, width=3)
        d.line([(w // 2 + 12, 260), (w // 2 + 12, h - 220)], fill=soft_gold, width=2)
        d.rounded_rectangle([130, int(h * 0.72), w - 130, int(h * 0.87)], radius=24, fill=(247, 242, 232, 225), outline=gold, width=2)
    elif motif == "metodo":
        # Pote dourado escultorico + 3 aneis concentricos (Prevenir / Tratar / Rejuvenescer)
        cx, cy = w // 2, int(h * 0.48)
        for idx, r in enumerate((330, 245, 160)):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=gold if idx == 1 else soft_gold, width=3 if idx == 1 else 2)
        d.rounded_rectangle([cx - 120, cy + 50, cx + 120, cy + 230], radius=38, fill=(200, 162, 82, 210), outline=(247, 242, 232, 160), width=2)
        d.rounded_rectangle([cx - 126, cy + 12, cx + 126, cy + 72], radius=20, fill=(224, 192, 120, 230))
    elif motif == "gerenciamento":
        # Pincel / brush facial minimalista sobre travertino
        d.ellipse([140, 240, w - 140, 960], fill=stone_l, outline=soft_gold, width=2)
        d.rounded_rectangle([w // 2 - 22, 620, w // 2 + 22, 1320], radius=22, fill=(196, 158, 84, 210), outline=gold, width=2)
        d.pieslice([w // 2 - 140, 320, w // 2 + 140, 680], 180, 360, fill=(244, 235, 222, 235), outline=gold, width=2)
        d.rectangle([w // 2 - 42, 500, w // 2 + 42, 640], fill=(208, 174, 102, 220))
    elif motif == "laser":
        # Handpiece diagonal + feixe de luz dourada controlada
        d.line([(120, 420), (w - 120, 1180)], fill=gold, width=6)
        d.line([(120, 450), (w - 120, 1210)], fill=soft_gold, width=2)
        d.polygon([(w // 2 - 120, 240), (w // 2 + 160, 240), (w // 2 + 60, 740), (w // 2 - 60, 740)], fill=stone_l, outline=gold, width=3)
        d.ellipse([w // 2 - 74, 710, w // 2 + 74, 858], fill=(213, 177, 99, 145), outline=gold, width=2)
    elif motif == "peelings":
        # Frasco + conta-gotas dourado com gota luminosa
        cx = w // 2
        d.rounded_rectangle([cx - 30, 220, cx + 30, 440], radius=26, fill=(200, 162, 82, 220))
        d.rectangle([cx - 12, 440, cx + 12, 690], fill=(253, 251, 247, 215), outline=gold, width=2)
        d.ellipse([cx - 28, 760, cx + 28, 845], fill=(224, 188, 112, 210), outline=gold, width=2)
        d.rounded_rectangle([cx - 135, 920, cx + 135, 1340], radius=48, fill=stone_l, outline=gold, width=3)
    elif motif == "bioestimuladores":
        # Frasco cilindrico tampa dourada + malha estrutural de colageno
        for i in range(5):
            y = 260 + i * 220
            d.arc([90, y, w - 90, y + 260], 10, 170, fill=soft_gold, width=2)
        cx = w // 2
        d.rounded_rectangle([cx - 115, 540, cx + 115, 1240], radius=42, fill=stone_l, outline=gold, width=3)
        d.rounded_rectangle([cx - 88, 420, cx + 88, 560], radius=20, fill=(200, 162, 82, 225))
    elif motif == "toxina":
        # Bandeja de marmore com frasco + seringa tampada minimalista (zero invasao)
        d.rounded_rectangle([110, 980, w - 110, 1220], radius=56, fill=stone_l, outline=gold, width=3)
        d.rounded_rectangle([240, 580, 440, 1020], radius=34, fill=(253, 251, 247, 225), outline=gold, width=3)
        d.rounded_rectangle([274, 490, 406, 595], radius=16, fill=(200, 162, 82, 230))
        d.rounded_rectangle([540, 440, 620, 1020], radius=28, fill=(253, 251, 247, 210), outline=gold, width=2)
        d.rounded_rectangle([552, 340, 608, 455], radius=14, fill=(200, 162, 82, 215))
    elif motif == "skinbooster":
        # Macro luminoso de hidratacao (aneis de luz suave e goticulas)
        cx, cy = w // 2, int(h * 0.50)
        for r in (340, 250, 165, 92):
            d.ellipse([cx - r, cy - int(r * 1.15), cx + r, cy + int(r * 1.15)], outline=gold if r == 165 else soft_gold, width=3 if r == 165 else 2)
        for gx, gy, gr in ((330, 540, 26), (560, 720, 34), (410, 920, 22), (520, 460, 18)):
            d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(255, 252, 246, 200), outline=gold, width=2)
    elif motif == "depilacao":
        # Curva acetinada diagonal com feixe continuo dourado
        d.pieslice([-220, 340, w + 180, h + 160], 210, 355, fill=stone_m, outline=soft_gold, width=2)
        d.line([(100, 1140), (w - 100, 440)], fill=gold, width=6)
        d.line([(100, 1168), (w - 100, 468)], fill=stone_l, width=2)
        d.ellipse([w - 310, 240, w - 120, 430], fill=stone_l, outline=gold, width=2)

    img = Image.alpha_composite(img, art.filter(ImageFilter.GaussianBlur(radius=12)))
    img = Image.alpha_composite(img, art)

    cap = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cap)
    font = load_font(17)
    color = (228, 216, 200, 140) if dark else (106, 86, 74, 140)
    label = f"SLOT {code} // {slug.upper()}"
    bbox = cd.textbbox((0, 0), label, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    cd.text((w - tw - 28, h - th - 26), label, font=font, fill=color)
    img = Image.alpha_composite(img, cap)
    return add_warm_grain(img.convert("RGB"), amount=5.0, seed=seed)


def main() -> None:
    save_responsive(build_hero_retrato(), "hero-retrato")
    save_responsive(build_textura_travertino(), "textura-travertino")
    plates = [
        ("clinica-ambiente", ((246, 240, 230), (225, 211, 192)), "clinica", "03", False, 33),
        ("metodo-detalhe", ((51, 36, 28), (30, 20, 15)), "metodo", "04", True, 43),
        ("proc-gerenciamento", ((247, 242, 232), (227, 212, 191)), "gerenciamento", "05", False, 53),
        ("proc-laser", ((244, 237, 225), (217, 198, 174)), "laser", "06", False, 63),
        ("proc-peelings", ((249, 244, 236), (230, 216, 198)), "peelings", "07", False, 73),
        ("proc-bioestimuladores", ((243, 234, 220), (214, 195, 171)), "bioestimuladores", "08", False, 83),
        ("proc-toxina", ((248, 243, 235), (225, 212, 196)), "toxina", "09", False, 93),
        ("proc-skinbooster", ((246, 241, 233), (222, 208, 189)), "skinbooster", "10", False, 103),
        ("proc-depilacao", ((245, 238, 227), (217, 201, 180)), "depilacao", "11", False, 113),
    ]
    for slug, pal, motif, code, dark, seed in plates:
        save_responsive(build_plate(slug, pal, motif, code, dark=dark, seed=seed), slug)
    files = sorted(OUT_DIR.glob("*.webp"))
    print(f"Gerados {len(files)} arquivos WebP 9:16 em {OUT_DIR}")


if __name__ == "__main__":
    main()
