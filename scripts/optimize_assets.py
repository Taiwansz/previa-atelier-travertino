#!/usr/bin/env python3
"""
Conversor deterministico para substituir os 11 placeholders pelos assets 9:16
entregues pelo Muse (Google Flow) via Add Context.

Uso:
  python3 scripts/optimize_assets.py /home/antigravity/upload

Aceita tanto nomes com o slug (hero-retrato.png, proc-laser.jpg...) quanto
arquivos numerados em ordem de geracao (01..11) caso venham com nomes padrao do Flow.
"""

from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "assets" / "images"

ORDERED_SLUGS = [
    "hero-retrato",
    "textura-travertino",
    "clinica-ambiente",
    "metodo-detalhe",
    "proc-gerenciamento",
    "proc-laser",
    "proc-peelings",
    "proc-bioestimuladores",
    "proc-toxina",
    "proc-skinbooster",
    "proc-depilacao",
]

SIZE_LG = (900, 1600)
SIZE_SM = (540, 960)
EXTS = (".png", ".webp", ".jpg", ".jpeg")


def find_by_slug(files: list[Path], slug: str) -> Path | None:
    for f in files:
        if f.stem.lower() == slug:
            return f
    for f in files:
        if slug in f.stem.lower():
            return f
    return None


def main() -> int:
    if len(sys.argv) < 2:
        print("Uso: python3 scripts/optimize_assets.py <pasta_originais>")
        return 2

    src_dir = Path(sys.argv[1]).resolve()
    if not src_dir.is_dir():
        print(f"Pasta nao encontrada: {src_dir}")
        return 2

    candidates = sorted(
        [p for p in src_dir.iterdir() if p.is_file() and p.suffix.lower() in EXTS]
    )
    if not candidates:
        print(f"Nenhuma imagem encontrada em {src_dir}")
        return 2

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    matched: dict[str, Path] = {}
    for slug in ORDERED_SLUGS:
        hit = find_by_slug(candidates, slug)
        if hit:
            matched[slug] = hit

    # Se vierem exatamente 11 imagens sem slug no nome (ordem 1..11 do Flow), mapeia por ordem
    if len(matched) == 0 and len(candidates) == len(ORDERED_SLUGS):
        for slug, path in zip(ORDERED_SLUGS, candidates):
            matched[slug] = path

    updated = 0
    missing: list[str] = []
    for slug in ORDERED_SLUGS:
        src = matched.get(slug)
        if not src:
            missing.append(slug)
            continue

        with Image.open(src) as raw:
            raw.load()
            img = ImageOps.exif_transpose(raw).convert("RGB")
            lg = ImageOps.fit(img, SIZE_LG, method=Image.Resampling.LANCZOS, centering=(0.5, 0.35 if slug == "hero-retrato" else 0.5))
            sm = lg.resize(SIZE_SM, Image.Resampling.LANCZOS)
            lg.save(OUT_DIR / f"{slug}.webp", "WEBP", quality=86, method=6)
            sm.save(OUT_DIR / f"{slug}-sm.webp", "WEBP", quality=84, method=6)
            updated += 1
            print(f"[OK] {slug}: {src.name} ({raw.size[0]}x{raw.size[1]}) -> {SIZE_LG[0]}x{SIZE_LG[1]} + {SIZE_SM[0]}x{SIZE_SM[1]}")

    print(f"Total convertido: {updated}/11")
    if missing:
        print("Faltando:", ", ".join(missing))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
