#!/usr/bin/env python3
"""Build README demo GIF + 1280x640 social preview cover.

Usage:
    pip install pillow        # only extra dependency for this script
    python tests/make_growth_assets.py

Outputs:
    assets/demo.gif
    assets/og-cover.png  (falls back to og-cover.jpg if PNG exceeds 1 MB)
"""
from __future__ import annotations

import base64
import os
import shutil
import tempfile
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)
BUNDLED = os.environ.get("PLAYWRIGHT_USE_BUNDLED") == "1"
FONT = '-apple-system, "Segoe UI", "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif'
MONO = '"Cascadia Mono", "SFMono-Regular", Consolas, "Liberation Mono", monospace'


def launch(p):
    if BUNDLED:
        return p.chromium.launch(headless=True)
    for exe in ("/usr/local/bin/chromium", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
        if Path(exe).exists():
            return p.chromium.launch(headless=True, executable_path=exe, args=["--no-sandbox", "--disable-dev-shm-usage"])
    return p.chromium.launch(headless=True)


def make_gif(browser, tmp: Path):
    ctx = browser.new_context(viewport={"width": 1440, "height": 1060}, device_scale_factor=1, bypass_csp=True)
    page = ctx.new_page()
    page.goto(URL)
    page.wait_for_selector("#sampleBtn")
    page.wait_for_timeout(500)

    frames: list[tuple[Path, int]] = []
    idx = 0

    def snap(ms: int):
        nonlocal idx
        idx += 1
        p = tmp / f"onepage-{idx:02d}.png"
        page.screenshot(path=str(p), full_page=False)
        frames.append((p, ms))

    snap(620)
    for tpl, hold in (("classic", 760), ("grid", 760), ("modern", 520)):
        page.click(f'[data-template="{tpl}"]')
        page.wait_for_timeout(280)
        snap(hold)

    page.click('[data-accent="vermilion"]')
    page.wait_for_timeout(320)
    snap(760)

    page.click('[data-accent="pine"]')
    page.click('[data-density="compact"]')
    page.wait_for_timeout(320)
    snap(760)

    page.click('[data-density="normal"]')
    page.click('[data-accent="cobalt"]')
    page.wait_for_timeout(220)
    for tpl, hold in (("classic", 700), ("grid", 820), ("modern", 900)):
        page.click(f'[data-template="{tpl}"]')
        page.wait_for_timeout(280)
        snap(hold)
    ctx.close()

    imgs = [Image.open(p).convert("RGB").resize((960, 707), Image.Resampling.LANCZOS) for p, _ in frames]
    sheet = Image.new("RGB", (960 * 3, 707))
    for i, pos in enumerate((0, len(imgs) // 2, len(imgs) - 1)):
        sheet.paste(imgs[pos], (960 * i, 0))
    palette = sheet.quantize(colors=200, method=Image.Quantize.MEDIANCUT)
    qframes = [im.quantize(palette=palette, dither=Image.Dither.FLOYDSTEINBERG) for im in imgs]
    durations = [ms for _, ms in frames]
    out = OUT / "demo.gif"
    qframes[0].save(
        out,
        save_all=True,
        append_images=qframes[1:],
        duration=durations,
        loop=0,
        optimize=True,
        disposal=2,
    )
    print(f"wrote {out} ({out.stat().st_size} bytes, {len(qframes)} frames)")


def make_cover(browser, tmp: Path, out_png: Path):
    # Fresh full-page A4 screenshots for the three templates.
    paper_uris = {}
    pctx = browser.new_context(viewport={"width": 1440, "height": 1620}, device_scale_factor=2, bypass_csp=True)
    pp = pctx.new_page()
    pp.goto(URL)
    pp.wait_for_selector("#sampleBtn")
    pp.wait_for_timeout(320)
    for tpl in ("classic", "grid", "modern"):
        pp.click(f'[data-template="{tpl}"]')
        pp.wait_for_timeout(200)
        shot = tmp / f"paper-{tpl}.png"
        pp.locator(".paper-page").first.screenshot(path=str(shot))
        paper_uris[tpl] = "data:image/png;base64," + base64.b64encode(shot.read_bytes()).decode("ascii")
    pctx.close()

    ctx = browser.new_context(viewport={"width": 1280, "height": 640}, device_scale_factor=1, bypass_csp=True)
    page = ctx.new_page()
    page.set_content(
        f"""<!doctype html><html><head><meta charset="utf-8"><style>
        *{{box-sizing:border-box}} html,body{{margin:0;width:1280px;height:640px;overflow:hidden}}
        body{{font-family:{FONT};color:#eef2f8;background:
          radial-gradient(760px 460px at 88% 8%, rgba(76,112,255,.22), transparent 64%),
          radial-gradient(520px 460px at 4% 100%, rgba(255,122,69,.10), transparent 62%),
          linear-gradient(rgba(173,196,255,.04) 1px, transparent 1px) 0 0/32px 32px,
          linear-gradient(90deg, rgba(173,196,255,.04) 1px, transparent 1px) 0 0/32px 32px,
          #0a0d12;position:relative}}
        body::before{{content:"";position:absolute;inset:0 0 auto 0;height:6px;background:linear-gradient(90deg,#2f62e8 0 68%, #ff6a34 68% 100%)}}
        .left{{position:absolute;left:56px;top:50px;width:530px}}
        .brand{{display:flex;align-items:center;gap:12px;margin-bottom:34px}}
        .mark{{width:38px;height:38px;background:#fffdf7;position:relative;border-radius:2px;box-shadow:0 0 0 1px rgba(255,255,255,.25)}}
        .mark i{{position:absolute;left:8px;right:8px;height:3px;background:#1e49c8;top:11px;box-shadow:0 7px 0 #1e49c8, 0 14px 0 #1e49c8}}
        .mark b{{position:absolute;right:0;top:0;width:13px;height:13px;background:#ff7a45}}
        .brand b{{display:block;font-size:24px;letter-spacing:.05em;line-height:1.05}}
        .brand span{{display:block;font:11px/1.3 {MONO};color:#8090a8;letter-spacing:.2em;margin-top:4px}}
        .kicker{{font:600 11.5px/1 {MONO};letter-spacing:.18em;color:#86a0ff;margin-bottom:14px}}
        h1{{margin:0;font-family:"Arial Black","Segoe UI Black","Microsoft YaHei",sans-serif;font-size:62px;line-height:1.08;letter-spacing:-.02em;font-weight:900}}
        h1 .hot{{color:#ff7a45}} h1 .blue{{color:#7d9aff}}
        p.sub{{margin:20px 0 0;font-size:19px;line-height:1.65;color:#b9c5d8;letter-spacing:.02em}}
        p.sub b{{color:#eef2f8}}
        .chips{{display:flex;gap:9px;margin-top:22px;flex-wrap:wrap}}
        .chip{{font:600 12px/1 {MONO};border:1px solid rgba(111,143,255,.45);background:rgba(111,143,255,.10);color:#d6e0ff;padding:8px 11px;letter-spacing:.04em}}
        .url{{display:flex;align-items:center;gap:12px;margin-top:30px}}
        .url .btn{{background:#ff7a45;color:#1c0c04;font:800 15px/1 {FONT};padding:11px 15px;letter-spacing:.01em}}
        .url span.small{{font:12px/1.5 {MONO};color:#8090a8}}
        .stage{{position:absolute;right:26px;top:38px;width:670px;height:575px}}
        .sheet{{position:absolute;overflow:hidden;background:#fffdf7;box-shadow:0 26px 60px rgba(0,0,0,.62), 0 0 0 1px rgba(255,255,255,.2)}}
        .sheet img{{display:block;width:100%;height:auto}}
        .s1{{left:0;top:112px;width:288px;transform:rotate(-6deg);opacity:.92}}
        .s2{{left:158px;top:72px;width:298px;transform:rotate(-1.4deg);opacity:.97}}
        .s3{{left:326px;top:34px;width:328px;transform:rotate(3.6deg);box-shadow:18px 26px 0 rgba(255,122,69,.22), 0 28px 64px rgba(0,0,0,.66), 0 0 0 1px rgba(255,255,255,.3)}}
        .tag{{position:absolute;right:38px;top:22px;background:#0a0d12;border:1px solid #ff7a45;color:#ffb08f;font:700 11px/1 {MONO};letter-spacing:.12em;padding:7px 10px;transform:rotate(2deg);z-index:4}}
        .badge{{position:absolute;left:8px;top:64px;z-index:4;background:#0f1724;border:1px solid rgba(115,223,169,.55);color:#73dfa9;font:700 13px/1 {MONO};letter-spacing:.04em;padding:10px 13px;transform:rotate(-2deg);box-shadow:0 10px 24px rgba(0,0,0,.45)}}
        </style></head><body>
        <div class="left">
          <div class="brand"><div class="mark"><i></i><b></b></div><div><b>一页简历 ONEPAGE</b><span>LOCAL TYPESETTING DESK / 本地简历排版台</span></div></div>
          <div class="kicker">SINGLE-FILE · 100% OFFLINE · NO WATERMARK</div>
          <h1>把简历<span class="blue">写清楚</span>，<br><span class="hot">一页</span>就够了。</h1>
          <p class="sub"><b>A4 实时排版 · 自动分页 · 3 套 ATS 友好模板</b><br>不登录、不付费、不上传，打印即无水印 PDF。</p>
          <div class="chips"><span class="chip">3 套模板</span><span class="chip">4 强调色</span><span class="chip">JSON 备份</span><span class="chip">MIT 开源</span></div>
          <div class="url"><span class="btn">crx1314.github.io/onepage-resume</span><span class="small">github.com/crx1314/onepage-resume</span></div>
        </div>
        <div class="stage">
          <div class="tag">★ MIT · FREE FOREVER</div>
          <div class="badge">A4 · 刚好一页</div>
          <div class="sheet s1"><img src="{paper_uris['classic']}" alt=""></div>
          <div class="sheet s2"><img src="{paper_uris['grid']}" alt=""></div>
          <div class="sheet s3"><img src="{paper_uris['modern']}" alt=""></div>
        </div>
        </body></html>""",
        wait_until="load",
    )
    page.wait_for_function("() => Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)")
    page.wait_for_timeout(180)
    page.screenshot(path=str(out_png))
    ctx.close()
    size = out_png.stat().st_size
    if size > 1_000_000:
        jpg = out_png.with_suffix(".jpg")
        Image.open(out_png).convert("RGB").save(jpg, quality=88, optimize=True, progressive=True)
        out_png.unlink(missing_ok=True)
        print(f"wrote {jpg} ({jpg.stat().st_size} bytes; PNG was {size} bytes)")
        return jpg
    print(f"wrote {out_png} ({size} bytes)")
    return out_png


def main():
    tmp = Path(tempfile.mkdtemp(prefix="onepage-assets-"))
    try:
        with sync_playwright() as p:
            browser = launch(p)
            make_gif(browser, tmp)
            make_cover(browser, tmp, OUT / "og-cover.png")
            browser.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()