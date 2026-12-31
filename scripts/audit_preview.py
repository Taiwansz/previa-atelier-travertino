#!/usr/bin/env python3
"""
Auditoria completa da previa Gih Alves Estetica:
1. Validacao estatica (node --check, ThSyr VisualCraftValidator, zero emojis, copy/fatos, 11 slots)
2. Servidor HTTP efemero local + Playwright Chrome headless:
   - Desktop 1440x900 (Hero, Metodo, Procedimentos, Avaliacao/Clinica, Full, ?revisao)
   - Mobile 390x844 com touch/coarse pointer (Hero CTA acima da dobra, sticky oculto no Hero, acordeao)
   - Reduced-motion check
3. Validacao de integridade das screenshots (audit_media_integrity.py) + 0% pixels roxos (HSV 250-330)
"""

from __future__ import annotations

import colorsys
import functools
import http.server
import json
import re
import socketserver
import subprocess
import sys
import threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "docs" / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)
THSYR_ROOT = Path("/home/antigravity/Taiwansz/ThSyr")

sys.path.insert(0, str(THSYR_ROOT))
from engine.visual.validator import VisualCraftValidator


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        pass


def start_server() -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def run_static_checks() -> dict[str, object]:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "css" / "styles.css").read_text(encoding="utf-8")
    js = (ROOT / "js" / "main.js").read_text(encoding="utf-8")
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")

    # 1. JS syntax check
    proc = subprocess.run(["node", "--check", str(ROOT / "js" / "main.js")], capture_output=True, text=True)
    assert proc.returncode == 0, f"node --check falhou: {proc.stderr}"

    # 2. ThSyr VisualCraftValidator
    v = VisualCraftValidator()
    r_html = v.audit_file(ROOT / "index.html")
    r_all = v.audit_content(html + "\n" + css + "\n" + js, source_name="bundle")
    assert r_html["passed"], f"VisualCraftValidator HTML falhou: {r_html}"
    assert r_all["passed"], f"VisualCraftValidator bundle falhou: {r_all}"

    # 3. Zero emojis em todos os artefatos de texto
    emoji_re = v.emoji_pattern
    for rel in ("index.html", "css/styles.css", "js/main.js", "README.md", "assets/icons/logo-gih-gold.svg", "assets/icons/logo-gih-espresso.svg"):
        txt = (ROOT / rel).read_text(encoding="utf-8")
        found = emoji_re.findall(txt)
        assert not found, f"Emoji encontrado em {rel}: {found}"

    # 4. Restricoes factuais e salvaguardas
    lower_html = html.lower()
    assert 'content="noindex, nofollow' in lower_html, "Falta meta robots noindex, nofollow"
    assert "disallow: /" in robots.lower(), "robots.txt precisa Disallow: /"
    assert "https://wa.me/5519989130930" in html, "Falta link WhatsApp obrigatorio"
    assert "google, dez/2026" in lower_html, "Falta fonte/data (Google, dez/2026) na nota 5,0/867"
    assert "protocolo gen" not in lower_html, "Frase cortada pelo Muse ainda presente"
    assert "antes e depois" not in lower_html, "Proibido antes e depois"
    assert "r$" not in lower_html, "Proibido preco na pagina"

    # 5. Todos os 11 slugs unicos presentes
    required_slugs = [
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
    for slug in required_slugs:
        assert f"{slug}.webp" in html, f"Slug ausente em index.html: {slug}"
        assert (ROOT / "assets" / "images" / f"{slug}.webp").exists(), f"Asset ausente: {slug}.webp"
        assert (ROOT / "assets" / "images" / f"{slug}-sm.webp").exists(), f"Asset mobile ausente: {slug}-sm.webp"

    return {
        "node_check": "OK",
        "validator_html_score": r_html["score"],
        "validator_bundle_score": r_all["score"],
        "validator_warnings": r_all["warnings"],
        "all_11_slots": "OK",
    }


def purple_pixel_ratio(img_path: Path) -> float:
    with Image.open(img_path) as im:
        rgb = im.convert("RGB")
        # downsample longo para velocidade mantendo alta sensibilidade
        w, h = rgb.size
        scale = max(1, max(w, h) // 720)
        small = rgb.resize((max(1, w // scale), max(1, h // scale)), Image.Resampling.BILINEAR)
        pixels = list(small.get_flattened_data()) if hasattr(small, "get_flattened_data") else list(small.getdata())
        purple = 0
        for r, g, b in pixels:
            hv, s, vv = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            deg = hv * 360.0
            if 250.0 <= deg <= 330.0 and s > 0.16 and vv > 0.16:
                purple += 1
        return (purple / max(1, len(pixels))) * 100.0


def run_playwright_audit(port: int) -> dict[str, object]:
    base_url = f"http://127.0.0.1:{port}/index.html"
    report: dict[str, object] = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)

        # ---- DESKTOP 1440x900 ----
        d_ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page = d_ctx.new_page()
        page_errors: list[str] = []
        local_http_errors: list[str] = []
        page.on("pageerror", lambda err: page_errors.append(str(err)))
        page.on(
            "response",
            lambda res: local_http_errors.append(f"{res.status} {res.url}")
            if res.url.startswith(f"http://127.0.0.1:{port}") and res.status >= 400
            else None,
        )

        # Bloquear CDNs externas no sandbox caso demorem timeout? Nao — abort rapido se offline evita travar wait
        page.goto(base_url, wait_until="domcontentloaded", timeout=15000)
        page.wait_for_timeout(1200)

        page.screenshot(path=str(SHOTS / "01_desktop_hero.png"))

        desktop_metrics = page.evaluate(
            """() => {
              const bw = document.querySelector('.hero__brand-word');
              const iw = document.querySelector('.hero__italic-word');
              const cta = document.getElementById('hero-whatsapp-cta');
              const hdr = document.querySelector('[data-hdr]');
              const portrait = document.querySelector('.hero__portrait');
              const bwRect = bw.getBoundingClientRect();
              const bwStyle = getComputedStyle(bw);
              const ctaRect = cta.getBoundingClientRect();
              const pRect = portrait.getBoundingClientRect();
              return {
                overflowX: document.documentElement.scrollWidth - window.innerWidth,
                brandLines: bw.getClientRects().length,
                brandHeight: Math.round(bwRect.height),
                brandFontSize: Math.round(parseFloat(bwStyle.fontSize)),
                brandRight: Math.round(bwRect.right),
                portraitLeft: Math.round(pRect.left),
                ctaTop: Math.round(ctaRect.top),
                ctaBottom: Math.round(ctaRect.bottom),
                headerPolarityTop: hdr.getAttribute('data-polarity'),
                loadedFonts: Array.from(document.fonts).filter(f => f.status === 'loaded').map(f => f.family)
              };
            }"""
        )

        # Scroll para Ato 02 — Metodo Renove-se via scrollIntoView real (respeita scroll-margin-top)
        page.evaluate("document.getElementById('metodo').scrollIntoView({behavior: 'instant', block: 'start'})")
        page.wait_for_timeout(650)
        polarity_dark = page.locator("[data-hdr]").get_attribute("data-polarity")
        metodo_clearance = page.evaluate(
            """() => {
              const pill = document.querySelector('.site-header__pill').getBoundingClientRect();
              const h2 = document.querySelector('#metodo h2').getBoundingClientRect();
              return Math.round(h2.top - pill.bottom);
            }"""
        )
        desktop_metrics["metodoHeaderClearancePx"] = metodo_clearance
        page.locator('[data-method-step="1"]').click()
        page.wait_for_timeout(300)
        method_label = page.locator("#method-stage-label").text_content()
        page.screenshot(path=str(SHOTS / "02_desktop_metodo.png"))

        # Scroll para Ato 03 — Procedimentos e testar troca para 04 Peelings
        page.evaluate("document.getElementById('procedimentos').scrollIntoView({behavior: 'instant', block: 'start'})")
        page.wait_for_timeout(650)
        polarity_proc = page.locator("[data-hdr]").get_attribute("data-polarity")
        page.locator('.proc-item[data-proc-index="3"] .proc-trigger').click()
        page.wait_for_timeout(450)
        proc_label = page.locator("#proc-stage-label").text_content()
        proc_active_layer = page.locator('.proc-stage__layer.is-active').get_attribute("data-slot-name")
        page.screenshot(path=str(SHOTS / "03_desktop_procedimentos.png"))

        # Scroll para Ato 04/05 — Avaliacao e Clinica
        page.evaluate("document.getElementById('avaliacao').scrollIntoView({behavior: 'instant', block: 'start'})")
        page.wait_for_timeout(650)
        page.screenshot(path=str(SHOTS / "04_desktop_avaliacao_clinica.png"))

        # Scroll em #clinica e #encerramento para carregar e decodificar todas as imagens lazy
        page.evaluate("document.getElementById('clinica').scrollIntoView({behavior: 'instant', block: 'start'})")
        page.wait_for_timeout(600)
        page.evaluate("document.getElementById('encerramento').scrollIntoView({behavior: 'instant', block: 'start'})")
        page.wait_for_timeout(650)
        polarity_footer = page.locator("[data-hdr]").get_attribute("data-polarity")

        broken_imgs = page.evaluate(
            """() => Array.from(document.querySelectorAll('img')).filter(img => {
              const style = getComputedStyle(img);
              const visible = style.display !== 'none' && img.offsetParent !== null;
              return visible && (!img.complete || img.naturalWidth === 0);
            }).map(img => img.src)"""
        )
        desktop_metrics["brokenImgs"] = broken_imgs

        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(450)
        page.screenshot(path=str(SHOTS / "05_desktop_full.png"), full_page=True)

        # Modo ?revisao + regressao de estabilidade do Hero
        page.goto(base_url + "?revisao", wait_until="domcontentloaded", timeout=15000)
        page.wait_for_timeout(700)
        revisao_check = page.evaluate(
            """() => {
              const portrait = document.querySelector('.hero__portrait');
              const rect = portrait.getBoundingClientRect();
              return {
                active: document.documentElement.classList.contains('is-revisao'),
                portraitPosition: getComputedStyle(portrait).position,
                portraitRight: Math.round(rect.right)
              };
            }"""
        )
        revisao_active = revisao_check["active"]
        desktop_metrics["revisaoPortraitPosition"] = revisao_check["portraitPosition"]
        desktop_metrics["revisaoPortraitRight"] = revisao_check["portraitRight"]
        page.screenshot(path=str(SHOTS / "10_desktop_revisao.png"))

        d_ctx.close()

        # ---- MOBILE 390x844 (Touch / Instagram Bio) ----
        m_ctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=2,
            has_touch=True,
            is_mobile=True,
        )
        mpage = m_ctx.new_page()
        m_page_errors: list[str] = []
        m_local_http_errors: list[str] = []
        mpage.on("pageerror", lambda err: m_page_errors.append(str(err)))
        mpage.on(
            "response",
            lambda res: m_local_http_errors.append(f"{res.status} {res.url}")
            if res.url.startswith(f"http://127.0.0.1:{port}") and res.status >= 400
            else None,
        )

        mpage.goto(base_url, wait_until="domcontentloaded", timeout=15000)
        mpage.wait_for_timeout(1100)
        mpage.screenshot(path=str(SHOTS / "06_mobile_hero.png"))

        mobile_top = mpage.evaluate(
            """() => {
              const bw = document.querySelector('.hero__brand-word');
              const cta = document.getElementById('hero-whatsapp-cta');
              const sticky = document.getElementById('mobile-sticky-cta');
              const bwRect = bw.getBoundingClientRect();
              const ctaRect = cta.getBoundingClientRect();
              return {
                overflowX: document.documentElement.scrollWidth - window.innerWidth,
                brandLines: bw.getClientRects().length,
                brandRight: Math.round(bwRect.right),
                brandWidth: Math.round(bwRect.width),
                brandTop: Math.round(bwRect.top),
                ctaTop: Math.round(ctaRect.top),
                ctaBottom: Math.round(ctaRect.bottom),
                stickyVisibleAtTop: sticky.classList.contains('is-visible'),
                stickyAriaHiddenAtTop: sticky.getAttribute('aria-hidden')
              };
            }"""
        )

        # Scroll para Metodo no mobile
        mpage.locator("#metodo").scroll_into_view_if_needed()
        mpage.wait_for_timeout(650)
        mpage.screenshot(path=str(SHOTS / "07_mobile_metodo.png"))

        # Scroll para Procedimentos no mobile + testar sticky visivel + acordeao
        mpage.locator("#procedimentos").scroll_into_view_if_needed()
        mpage.wait_for_timeout(650)
        mpage.locator('.proc-item[data-proc-index="1"] .proc-trigger').click()
        mpage.wait_for_timeout(500)
        mobile_after_hero = mpage.evaluate(
            """() => {
              const sticky = document.getElementById('mobile-sticky-cta');
              const p0Hidden = document.getElementById('proc-panel-0').hidden;
              const p1Hidden = document.getElementById('proc-panel-1').hidden;
              const p1Img = document.querySelector('#proc-panel-1 img');
              return {
                contactAfterHero: Array.from(document.querySelectorAll('a[href^="https://wa.me/"]')).some(a => {
                  const r = a.getBoundingClientRect();
                  return /WhatsApp/i.test(a.textContent) && r.width > 0 && r.top >= 0 && r.bottom <= innerHeight &&
                    a.contains(document.elementFromPoint(r.left + r.width/2, r.top + r.height/2));
                }),
                stickyVisibleAfterHero: sticky.classList.contains('is-visible'),
                stickyAriaHiddenAfterHero: sticky.getAttribute('aria-hidden'),
                accordionClosedFirst: p0Hidden,
                accordionOpenedSecond: !p1Hidden,
                secondImgLoaded: p1Img ? (p1Img.complete && p1Img.naturalWidth > 0) : false
              };
            }"""
        )
        mpage.screenshot(path=str(SHOTS / "08_mobile_procedimentos_sticky.png"))

        # Full mobile page
        mpage.locator("#encerramento").scroll_into_view_if_needed()
        mpage.wait_for_timeout(650)
        mpage.evaluate("window.scrollTo(0, 0)")
        mpage.wait_for_timeout(450)
        mpage.screenshot(path=str(SHOTS / "09_mobile_full.png"), full_page=True)
        m_ctx.close()

        # ---- REDUCED MOTION CHECK ----
        r_ctx = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        rpage = r_ctx.new_page()
        rpage.goto(base_url, wait_until="domcontentloaded", timeout=15000)
        rpage.wait_for_timeout(500)
        reduced_check = rpage.evaluate(
            """() => {
              const reveals = Array.from(document.querySelectorAll('[data-reveal]'));
              return {
                motionReadyClass: document.documentElement.classList.contains('motion-ready'),
                allRevealsOpaque: reveals.every(el => parseFloat(getComputedStyle(el).opacity) >= 0.99)
              };
            }"""
        )
        r_ctx.close()
        browser.close()

    # Media integrity + 0% purple pixel check em todas as screenshots
    media_audit = subprocess.run(
        ["python3", str(THSYR_ROOT / "scripts" / "audit_media_integrity.py"), str(SHOTS)],
        capture_output=True,
        text=True,
    )
    assert media_audit.returncode == 0, f"audit_media_integrity falhou: {media_audit.stdout} {media_audit.stderr}"

    purple_stats: dict[str, float] = {}
    for shot in sorted(SHOTS.glob("*.png")):
        purple_stats[shot.name] = round(purple_pixel_ratio(shot), 4)

    report = {
        "desktop": {
            **desktop_metrics,
            "polarityAtMetodo": polarity_dark,
            "polarityAtProcedimentos": polarity_proc,
            "polarityAtFooter": polarity_footer,
            "methodLabelAfterClick": method_label,
            "procLabelAfterClick": proc_label,
            "procActiveSlotAfterClick": proc_active_layer,
            "revisaoModeActive": revisao_active,
            "pageErrors": page_errors,
            "localHttpErrors": local_http_errors,
        },
        "mobile": {
            **mobile_top,
            **mobile_after_hero,
            "pageErrors": m_page_errors,
            "localHttpErrors": m_local_http_errors,
        },
        "reducedMotion": reduced_check,
        "purplePixelPct": purple_stats,
        "mediaIntegrity": media_audit.stdout.strip(),
    }
    return report


def main() -> int:
    static = run_static_checks()
    httpd, port = start_server()
    try:
        pw = run_playwright_audit(port)
    finally:
        httpd.shutdown()
        httpd.server_close()

    summary = {"static": static, "playwright": pw}
    print(json.dumps(summary, indent=2, ensure_ascii=False))

    # Hard assertions — nunca afrouxar
    d = pw["desktop"]
    m = pw["mobile"]
    r = pw["reducedMotion"]
    assert d["overflowX"] == 0, f"Desktop overflowX={d['overflowX']}"
    assert m["overflowX"] == 0, f"Mobile overflowX={m['overflowX']}"
    assert d["pageErrors"] == [] and m["pageErrors"] == [], "JS page errors detectados"
    assert d["localHttpErrors"] == [] and m["localHttpErrors"] == [], "Erros HTTP locais detectados"
    assert d["brokenImgs"] == [], f"Imagens quebradas no desktop: {d['brokenImgs']}"
    assert d["ctaBottom"] <= 900, f"CTA desktop fora da dobra: {d['ctaBottom']}"
    assert m["ctaTop"] >= 0 and m["ctaBottom"] <= 844, f"CTA mobile fora da dobra 844px: top={m['ctaTop']} bottom={m['ctaBottom']}"
    assert m["stickyVisibleAtTop"] is False, "Sticky mobile NAO pode aparecer no Hero!"
    assert m["contactAfterHero"] is True, "WhatsApp precisa estar visível e acessível após o Hero!"
    assert d["headerPolarityTop"] == "light" and d["polarityAtMetodo"] == "dark" and d["polarityAtProcedimentos"] == "light", (
        f"Polaridade dinamica do header falhou: top={d['headerPolarityTop']} metodo={d['polarityAtMetodo']} proc={d['polarityAtProcedimentos']}"
    )
    assert d["metodoHeaderClearancePx"] >= 8, f"Titulo de #metodo colidiu com header: {d['metodoHeaderClearancePx']}px"
    assert d["methodLabelAfterClick"] == "Etapa 02 / 03 — Tratar", f"Clique na etapa 02 falhou: {d['methodLabelAfterClick']}"
    assert d["procActiveSlotAfterClick"] == "07 · proc-peelings.webp", f"Troca de procedimento falhou: {d['procActiveSlotAfterClick']}"
    assert d["brandLines"] == 1 and m["brandLines"] == 1, f"GIH ALVES quebrou linha: d={d['brandLines']} m={m['brandLines']}"
    assert d["revisaoPortraitPosition"] == "absolute" and d["revisaoPortraitRight"] >= 1400, (
        f"Modo ?revisao deslocou hero__portrait: pos={d['revisaoPortraitPosition']} right={d['revisaoPortraitRight']}"
    )
    assert m["accordionClosedFirst"] and m["accordionOpenedSecond"] and m["secondImgLoaded"], "Acordeao mobile falhou"
    assert r["motionReadyClass"] is False and r["allRevealsOpaque"] is True, "Reduced motion falhou"
    for name, pct in pw["purplePixelPct"].items():
        assert pct == 0.0, f"Pixels roxos detectados em {name}: {pct}%"

    print("ALL GATES PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
