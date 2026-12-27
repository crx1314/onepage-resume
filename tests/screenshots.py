#!/usr/bin/env python3
"""Regenerate README screenshots. Usage: python tests/screenshots.py"""
from __future__ import annotations

import base64
import copy
import json
import os
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)
BUNDLED = os.environ.get("PLAYWRIGHT_USE_BUNDLED") == "1"

BOARD_FONT = '-apple-system, "Segoe UI", "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif'
MONO_FONT = '"Cascadia Mono", "SFMono-Regular", Consolas, "Liberation Mono", monospace'


def launch(p):
    if BUNDLED:
        return p.chromium.launch(headless=True)
    for exe in ("/usr/local/bin/chromium", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
        if Path(exe).exists():
            return p.chromium.launch(headless=True, executable_path=exe, args=["--no-sandbox", "--disable-dev-shm-usage"])
    return p.chromium.launch(headless=True)


def png_data_url(raw: bytes) -> str:
    return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")


def make_long_doc(sample_data):
    d = copy.deepcopy(sample_data)
    d["basics"]["name"] = "长卷测试"
    d["projects"] = []
    d["education"] = []
    d["skills"] = []
    d["extras"] = []
    d["experience"] = [
        {
            "company": f"长卷公司 {i + 1:02d}",
            "role": "高级产品工程师",
            "period": f"20{15 + i}.03 — 20{16 + i}.02",
            "location": "上海",
            "bullets": (
                f"负责第 {i + 1} 条业务线的端到端交付，把需求拆成可验证的里程碑并按时上线。\n"
                "重做核心流程的交互与数据链路，关键任务完成时间缩短 35%，客服咨询量下降 20%。\n"
                "沉淀可复用的组件与检查清单，新同学上手时间从两周缩短到三天。"
            ),
        }
        for i in range(10)
    ]
    d["summary"] = "这是一份用来演示自动分页的长简历：内容超过一页，自动拆成多张 A4 校样，分页处不会留下孤立的章节标题。"
    return {
        "app": "onepage-resume",
        "version": 1,
        "exportedAt": "2026-12-26T00:00:00.000Z",
        "data": d,
        "settings": {"template": "modern", "accent": "cobalt", "density": "normal"},
    }


def main():
    tmp = Path(tempfile.mkdtemp(prefix="onepage-shots-"))
    try:
        with sync_playwright() as p:
            browser = launch(p)

            # 1) Desktop hero — tall enough that the whole A4 sheet is visible in the sticky preview.
            ctx = browser.new_context(viewport={"width": 1440, "height": 1440}, device_scale_factor=1, bypass_csp=True)
            page = ctx.new_page()
            page.goto(URL)
            page.wait_for_selector("#sampleBtn")
            page.wait_for_timeout(350)
            page.screenshot(path=str(OUT / "screenshot-desktop.png"), full_page=True)

            # 2) Template triptych: same sample data in classic / modern / grid.
            tctx = browser.new_context(viewport={"width": 1440, "height": 1620}, device_scale_factor=2, bypass_csp=True)
            tp = tctx.new_page()
            tp.goto(URL)
            tp.wait_for_selector("#sampleBtn")
            tp.wait_for_timeout(300)
            shots = {}
            for tpl in ("classic", "modern", "grid"):
                tp.click(f'[data-template="{tpl}"]')
                tp.evaluate("() => window.scrollTo(0, 0)")
                tp.wait_for_timeout(180)
                shots[tpl] = png_data_url(tp.locator(".paper-page").first.screenshot())
            tctx.close()

            board = browser.new_context(viewport={"width": 2400, "height": 1200}, device_scale_factor=1, bypass_csp=True).new_page()
            cards = [
                ("classic", "01", "经典", "CLASSIC", "居中衬线 · 学术/体制内/传统行业"),
                ("modern", "02", "现代", "MODERN", "左对齐无衬线 · 互联网/通用职场"),
                ("grid", "03", "工程", "GRID", "左时间栏网格 · 技术/项目型简历"),
            ]
            cells = "".join(
                f'''<div style="min-width:0">
                  <div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:11px">
                    <div style="display:flex;align-items:baseline;gap:10px">
                      <span style="font-family:{MONO_FONT};font-size:12px;color:#ff6a34;letter-spacing:.06em">{num}</span>
                      <span style="font-size:19px;font-weight:700;color:#eef3fb;letter-spacing:.03em">{zh}</span>
                      <span style="font-family:{MONO_FONT};font-size:10.5px;color:#74839b;letter-spacing:.14em">{en}</span>
                    </div>
                  </div>
                  <img src="{shots[key]}" alt="{zh}" style="display:block;width:100%;height:auto;box-shadow:0 18px 44px rgba(0,0,0,.55), 0 0 0 1px rgba(255,255,255,.08)"/>
                  <div style="margin-top:12px;font-size:12.5px;color:#8a98ad;line-height:1.6">{desc}</div>
                </div>'''
                for key, num, zh, en, desc in cards
            )
            board.set_content(f'''<!doctype html><html><head><meta charset="utf-8"><style>
              html,body{{margin:0;background:#090d14}}
              #board{{width:2300px;box-sizing:border-box;padding:38px 42px 36px;background:
                radial-gradient(1100px 520px at 82% -10%, rgba(46,92,224,.18), transparent 62%),
                linear-gradient(180deg,#0b111b,#080c12);font-family:{BOARD_FONT};color:#e8eef8;position:relative}}
              #board::before{{content:"";position:absolute;left:0;top:0;right:0;height:4px;background:linear-gradient(90deg,#2f62e8 0 68%, #ff6a34 68% 100%)}}
              .grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:30px}}
            </style></head><body><div id="board">
              <div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:24px">
                <div style="display:flex;align-items:baseline;gap:14px">
                  <span style="font-size:25px;font-weight:800;letter-spacing:.02em;color:#f3f6fb">同一份经历，三种版式</span>
                  <span style="font-size:13px;color:#7e8da4">切换模板不会改一个字，也不会漏掉任何一段</span>
                </div>
                <div style="font-family:{MONO_FONT};font-size:11px;letter-spacing:.16em;color:#6f7f98">ONEPAGE RESUME / 3 ATS TEMPLATES / A4 210 × 297 MM</div>
              </div>
              <div class="grid">{cells}</div>
            </div></body></html>''', wait_until="load")
            board.wait_for_function("() => Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)")
            board.wait_for_timeout(150)
            board.locator("#board").screenshot(path=str(OUT / "screenshot-templates.png"))
            board.context.close()

            # 3) Multi-page proof: long document -> 2 A4 sheets, sticky toolbar badge + page break visible.
            mctx = browser.new_context(viewport={"width": 1440, "height": 1120}, device_scale_factor=1, bypass_csp=True)
            mp = mctx.new_page()
            mp.goto(URL)
            mp.wait_for_selector("#sampleBtn")
            mp.wait_for_timeout(250)
            sample = mp.evaluate("() => JSON.parse(JSON.stringify(window.__onepage.getState().data))")
            long_path = tmp / "long.json"
            long_path.write_text(json.dumps(make_long_doc(sample), ensure_ascii=False), encoding="utf-8")
            mp.set_input_files("#jsonInput", str(long_path))
            mp.wait_for_function("window.__onepage.getState().pageCount >= 2", timeout=10000)
            mp.wait_for_timeout(3200)  # let the import toast fade before capturing
            mp.evaluate("() => window.scrollTo(0, 430)")
            mp.wait_for_timeout(220)
            mp.evaluate("""() => {
                const stage = document.querySelector('.preview-stage');
                const second = document.querySelectorAll('.sheet-wrap')[1];
                const top = second.getBoundingClientRect().top - stage.getBoundingClientRect().top + stage.scrollTop;
                stage.scrollTop = top - stage.clientHeight * 0.44;
            }""")
            mp.wait_for_timeout(260)
            mp.screenshot(path=str(OUT / "screenshot-multipage.png"), full_page=False)
            mctx.close()

            # 4) Mobile: editor tab + proof tab side by side.
            phctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, bypass_csp=True)
            phone = phctx.new_page()
            phone.goto(URL)
            phone.wait_for_selector("#sampleBtn")
            phone.wait_for_timeout(350)
            editor_png = png_data_url(phone.screenshot())
            phone.locator("#tabPreview").tap()
            phone.wait_for_timeout(300)
            preview_png = png_data_url(phone.screenshot())
            phctx.close()

            mboard = browser.new_context(viewport={"width": 960, "height": 1000}, device_scale_factor=1.5, bypass_csp=True).new_page()
            mboard.set_content(f'''<!doctype html><html><head><meta charset="utf-8"><style>
              html,body{{margin:0;background:#090d14}}
              #mboard{{width:920px;box-sizing:border-box;padding:34px 32px 30px;background:
                radial-gradient(560px 360px at 88% -12%, rgba(46,92,224,.20), transparent 64%),
                linear-gradient(180deg,#0b111b,#080c12);font-family:{BOARD_FONT};color:#e8eef8;position:relative}}
              #mboard::before{{content:"";position:absolute;left:0;top:0;right:0;height:4px;background:linear-gradient(90deg,#2f62e8 0 68%, #ff6a34 68% 100%)}}
              .cols{{display:grid;grid-template-columns:390px 390px;gap:44px;justify-content:center}}
              .cap{{display:flex;align-items:baseline;justify-content:space-between;margin-bottom:10px}}
              img{{display:block;width:390px;height:844px;border:1px solid rgba(255,255,255,.1);box-shadow:0 20px 46px rgba(0,0,0,.55)}}
            </style></head><body><div id="mboard">
              <div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:16px">
                <span style="font-size:21px;font-weight:800;color:#f3f6fb">手机上也能改，改完直接预览</span>
                <span style="font-family:{MONO_FONT};font-size:10.5px;letter-spacing:.16em;color:#6f7f98">ONEPAGE RESUME / MOBILE 390 PX</span>
              </div>
              <div class="cols">
                <div>
                  <div class="cap"><span style="font-size:14px;font-weight:700;color:#e8eef8">01 编辑内容</span><span style="font-family:{MONO_FONT};font-size:10px;letter-spacing:.12em;color:#7e8da4">EDIT</span></div>
                  <img src="{editor_png}" alt="手机编辑"/>
                </div>
                <div>
                  <div class="cap"><span style="font-size:14px;font-weight:700;color:#e8eef8">02 预览校样</span><span style="font-family:{MONO_FONT};font-size:10px;letter-spacing:.12em;color:#7e8da4">PROOF</span></div>
                  <img src="{preview_png}" alt="手机预览"/>
                </div>
              </div>
            </div></body></html>''', wait_until="load")
            mboard.wait_for_function("() => Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)")
            mboard.wait_for_timeout(150)
            mboard.locator("#mboard").screenshot(path=str(OUT / "screenshot-mobile.png"))
            mboard.context.close()

            browser.close()
        print("Screenshots written to", OUT)
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()