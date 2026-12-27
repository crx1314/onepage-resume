#!/usr/bin/env python3
"""Browser regression tests for OnePage Resume. Run: python tests/e2e.py"""
from __future__ import annotations

import base64
import copy
import json
import os
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
BUNDLED = os.environ.get("PLAYWRIGHT_USE_BUNDLED") == "1"


def launch(p):
    if BUNDLED:
        return p.chromium.launch(headless=True)
    for exe in ("/usr/local/bin/chromium", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
        if Path(exe).exists():
            return p.chromium.launch(headless=True, executable_path=exe, args=["--no-sandbox", "--disable-dev-shm-usage"])
    return p.chromium.launch(headless=True)


def state(page):
    return page.evaluate("window.__onepage.getState()")


def csp_blocks_network(browser):
    ctx = browser.new_context()
    page = ctx.new_page()
    external = []
    page.on("request", lambda r: external.append(r.url) if r.url.startswith(("http://", "https://")) else None)
    page.goto(URL)
    page.wait_for_selector("#editorPane")
    result = page.evaluate("""async () => {
        try { await fetch('https://example.com/upload', { method: 'POST', body: 'secret resume' }); return 'sent'; }
        catch (e) { return 'blocked:' + (e && e.name); }
    }""")
    assert result.startswith("blocked:"), f"CSP failed to block fetch: {result}"
    assert external == [], f"Unexpected network requests: {external}"
    assert page.evaluate("typeof window.OnePageCore === 'object' && window.OnePageCore.version === '1.0.0'")
    assert "一页简历" in page.title()
    ctx.close()


def make_long_doc(sample_data):
    d = copy.deepcopy(sample_data)
    d["basics"]["name"] = "长卷测试"
    d["projects"] = []
    d["education"] = []
    d["skills"] = []
    d["extras"] = []
    exps = []
    for i in range(10):
        exps.append({
            "company": f"长卷公司 {i + 1:02d}",
            "role": "高级产品工程师",
            "period": f"20{15 + i}.03 — 20{16 + i}.02",
            "location": "上海",
            "bullets": (
                f"负责第 {i + 1} 条业务线的端到端交付，把需求拆成可验证的里程碑并按时上线。\n"
                "重做核心流程的交互与数据链路，关键任务完成时间缩短 35%，客服咨询量下降 20%。\n"
                "沉淀可复用的组件与检查清单，新同学上手时间从两周缩短到三天。"
            ),
        })
    d["experience"] = exps
    d["summary"] = "这是一份用来测试自动分页的长简历：内容超过一页，应当自动拆成多张 A4 校样，并且分页处不留下孤立的章节标题。"
    return {
        "app": "onepage-resume",
        "version": 1,
        "exportedAt": "2026-12-26T00:00:00.000Z",
        "data": d,
        "settings": {"template": "modern", "accent": "cobalt", "density": "normal"},
    }


def main():
    tmp = Path(tempfile.mkdtemp(prefix="onepage-e2e-"))
    try:
        with sync_playwright() as p:
            browser = launch(p)
            csp_blocks_network(browser)

            ctx = browser.new_context(viewport={"width": 1440, "height": 1100}, accept_downloads=True, bypass_csp=True)
            page = ctx.new_page()
            errors, console_errors, requests = [], [], []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("request", lambda r: requests.append(r.url))
            dialog_mode = {"action": "accept", "seen": 0}

            def on_dialog(d):
                dialog_mode["seen"] += 1
                if dialog_mode["action"] == "accept":
                    d.accept()
                else:
                    d.dismiss()

            page.on("dialog", on_dialog)
            page.goto(URL)
            page.wait_for_selector("#sampleBtn")
            page.wait_for_timeout(150)

            # 1. Default sample state & layout
            s = state(page)
            assert s["settings"] == {"template": "modern", "accent": "cobalt", "density": "normal"}, s["settings"]
            assert s["pageCount"] == 1 and s["overflow"] is False and s["isEmptyDoc"] is False, s
            assert s["data"]["basics"]["name"] == "林知远"
            assert s["openSections"] == ["basics", "experience"]
            assert page.locator(".paper-page").count() == 1
            assert "刚好一页" in page.locator("#pageBadgeText").inner_text()
            assert page.locator("#pageBadge").get_attribute("data-tone") == "good"
            assert page.locator("#previewPane").is_visible()
            assert page.locator("#editorPane").is_visible()
            assert not page.locator(".mobile-tabs").is_visible()
            assert page.locator(".sec").count() == 7
            assert page.locator(".paper-page .r-name").inner_text() == "林知远"
            assert page.locator(".paper-page .r-entry").count() >= 4
            assert page.locator(".paper-page .r-bullets li").count() >= 7
            assert page.locator(".paper-page .r-contact li").count() == 5
            assert page.locator(".r-photo").count() == 0

            # 2. Live editing updates preview immediately
            page.fill('input[data-bind="basics.name"]', "周星河")
            assert page.locator(".paper-page .r-name").inner_text() == "周星河"
            page.click('[data-toggle-sec="summary"]')
            expect(page.locator("#secBody-summary")).to_be_visible()
            page.fill('textarea[data-bind="summary"]', "改过的简介：专注把复杂问题讲清楚。")
            assert page.locator(".paper-page .r-summary").inner_text() == "改过的简介：专注把复杂问题讲清楚。"
            assert "80 字" not in page.locator('.sec[data-sec="summary"] .sec-count').inner_text()
            page.fill('input[data-arr="experience"][data-idx="0"][data-key="company"]', "新公司甲")
            assert page.locator(".paper-page .r-entry-title strong").first.inner_text() == "新公司甲"
            # Wait for the debounced localStorage write, then reload and confirm persistence.
            page.wait_for_timeout(420)
            page.reload()
            page.wait_for_selector("#sampleBtn")
            page.wait_for_timeout(120)
            s = state(page)
            assert s["data"]["basics"]["name"] == "周星河", s["data"]["basics"]["name"]
            assert s["data"]["summary"] == "改过的简介：专注把复杂问题讲清楚。"
            assert s["data"]["experience"][0]["company"] == "新公司甲"
            assert page.locator(".paper-page .r-name").inner_text() == "周星河"

            # 3. Template, accent and density switches
            page.click('[data-template="classic"]')
            assert page.locator(".paper-page").get_attribute("data-template") == "classic"
            assert state(page)["settings"]["template"] == "classic"
            page.click('[data-template="grid"]')
            assert page.locator(".paper-page").get_attribute("data-template") == "grid"
            assert page.locator(".paper-page .r-sec-idx").first.evaluate("el => getComputedStyle(el).display") != "none"
            page.click('[data-accent="vermilion"]')
            accent = page.locator(".paper-page").evaluate("el => getComputedStyle(el).getPropertyValue('--accent').trim()")
            assert accent == "#b23a2a", accent
            page.click('[data-density="compact"]')
            assert page.locator(".paper-page").get_attribute("data-density") == "compact"
            assert state(page)["settings"] == {"template": "grid", "accent": "vermilion", "density": "compact"}
            assert page.locator(".paper-page .r-sec-idx").first.inner_text() == "01"
            page.click('[data-template="modern"]')
            page.click('[data-accent="cobalt"]')
            page.click('[data-density="normal"]')
            assert state(page)["pageCount"] == 1 and state(page)["overflow"] is False

            # 4. Collapsing and expanding a section
            exp_head = page.locator('.sec-head[data-toggle-sec="experience"]')
            exp_head.click()
            expect(page.locator("#secBody-experience")).to_be_hidden()
            assert exp_head.get_attribute("aria-expanded") == "false"
            assert "experience" not in state(page)["openSections"]
            exp_head.click()
            expect(page.locator("#secBody-experience")).to_be_visible()
            assert exp_head.get_attribute("aria-expanded") == "true"

            # 5. Add / fill / reorder / remove an entry
            page.click('[data-toggle-sec="projects"]')
            expect(page.locator("#secBody-projects")).to_be_visible()
            page.locator('.sec[data-sec="projects"] [data-act="add-entry"]').click()
            s = state(page)
            assert len(s["data"]["projects"]) == 2
            assert s["data"]["projects"][1]["name"] == ""
            focused = page.evaluate("({arr: document.activeElement.dataset.arr, idx: document.activeElement.dataset.idx, key: document.activeElement.dataset.key})")
            assert focused == {"arr": "projects", "idx": "1", "key": "name"}, focused
            page.fill('input[data-arr="projects"][data-idx="1"][data-key="name"]', "新项目X")
            page.fill('textarea[data-arr="projects"][data-idx="1"][data-key="bullets"]', "做了 A 事\n做了 B 事")
            assert "新项目X" in page.locator(".paper-page").inner_text()
            page.locator('.sec[data-sec="projects"] .entry[data-entry-idx="1"] [data-act="move-entry"][data-dir="-1"]').click()
            assert state(page)["data"]["projects"][0]["name"] == "新项目X"
            page.locator('.sec[data-sec="projects"] .entry[data-entry-idx="1"] [data-act="remove-entry"]').click()
            s = state(page)
            assert len(s["data"]["projects"]) == 1 and s["data"]["projects"][0]["name"] == "新项目X"
            assert page.locator(".toast.show").inner_text().startswith("已删除一条")

            # 6. Reset to sample via confirm dialog
            page.click("#sampleBtn")
            s = state(page)
            assert s["data"]["basics"]["name"] == "林知远"
            assert s["settings"] == {"template": "modern", "accent": "cobalt", "density": "normal"}
            assert s["openSections"] == ["basics", "experience"]
            assert len(s["data"]["projects"]) == 1

            # 7. Photo upload, toggle, remove
            data_url = page.evaluate("""() => {
                const c = document.createElement('canvas'); c.width = 120; c.height = 80;
                const x = c.getContext('2d'); x.fillStyle = '#c0392b'; x.fillRect(0, 0, 120, 80);
                x.fillStyle = '#fff'; x.beginPath(); x.arc(60, 40, 24, 0, Math.PI * 2); x.fill();
                return c.toDataURL('image/png');
            }""")
            photo_bytes = base64.b64decode(data_url.split(",", 1)[1])
            photo_path = tmp / "avatar.png"
            photo_path.write_bytes(photo_bytes)
            page.set_input_files("#photoInput", str(photo_path))
            page.wait_for_function("window.__onepage.getState().data.basics.photo.startsWith('data:image/jpeg;base64,')")
            s = state(page)
            assert s["data"]["basics"]["showPhoto"] is True
            assert len(s["data"]["basics"]["photo"]) < 200000
            assert page.locator(".paper-page img.r-photo").count() == 1
            assert page.locator(".photo-thumb").is_visible()
            page.locator(".photo-row .check").click()
            assert state(page)["data"]["basics"]["showPhoto"] is False
            assert page.locator(".paper-page img.r-photo").count() == 0
            page.locator(".photo-row .check").click()
            assert page.locator(".paper-page img.r-photo").count() == 1
            page.locator('[data-act="remove-photo"]').click()
            s = state(page)
            assert s["data"]["basics"]["photo"] == "" and s["data"]["basics"]["showPhoto"] is False
            assert page.locator(".paper-page img.r-photo").count() == 0

            # 8. Export JSON
            page.fill('input[data-bind="basics.name"]', "周星河")
            page.wait_for_timeout(300)
            with page.expect_download() as dl:
                page.click("#exportBtn")
            d = dl.value
            assert d.suggested_filename == "周星河-一页简历.json", d.suggested_filename
            exported_path = tmp / "exported.json"
            d.save_as(str(exported_path))
            exported = json.loads(exported_path.read_text(encoding="utf-8"))
            assert exported["app"] == "onepage-resume" and exported["version"] == 1
            assert exported["data"]["basics"]["name"] == "周星河"
            assert exported["settings"] == state(page)["settings"]
            assert exported["exportedAt"].endswith("Z")

            # 9. Import a multi-page document -> real pagination
            sample_before = state(page)["data"]
            fixture = make_long_doc(sample_before)
            fixture_path = tmp / "long-resume.json"
            fixture_path.write_text(json.dumps(fixture, ensure_ascii=False), encoding="utf-8")
            page.set_input_files("#jsonInput", str(fixture_path))
            page.wait_for_function("window.__onepage.getState().pageCount >= 2", timeout=10000)
            page.wait_for_timeout(120)
            s = state(page)
            pages = s["pageCount"]
            assert pages >= 2, pages
            assert s["overflow"] is False, "multi-page fixture should paginate cleanly"
            assert s["data"]["basics"]["name"] == "长卷测试"
            assert page.locator(".paper-page").count() == pages
            assert page.locator("#pageBadgeText").inner_text() == f"A4 · {pages} 页 · 偏长"
            assert page.locator("#pageBadge").get_attribute("data-tone") == "warn"
            assert "更聚焦" in page.locator("#proofNote").inner_text()
            assert page.locator("#tabPages").inner_text() == f"{pages} 页"
            for i in range(pages):
                pg = page.locator(".paper-page").nth(i)
                assert pg.locator(".blk").count() > 0, f"page {i + 1} should not be empty"
                assert "第 " + str(i + 1) + " 页" in pg.locator("xpath=preceding-sibling::div[contains(@class,'sheet-cap')][1]").inner_text()
            # Headings must not be the last block on any page.
            for i in range(pages):
                last_cls = page.locator(".paper-page").nth(i).locator(":scope > .blk").last.get_attribute("class")
                assert "blk-heading" not in last_cls, f"orphan heading at bottom of page {i + 1}"
            # Whole PDF export matches the preview page count
            page.evaluate("() => { window.__printed = 0; window.print = () => { window.__printed++; }; }")
            page.click("#printBtn")
            assert page.evaluate("window.__printed") == 1
            pdf_path = tmp / "resume.pdf"
            page.pdf(path=str(pdf_path), format="A4", print_background=True, prefer_css_page_size=True)
            pdf_bytes = pdf_path.read_bytes()
            assert pdf_bytes.startswith(b"%PDF-"), "PDF export failed"
            assert len(pdf_bytes) > 15000, len(pdf_bytes)
            pdf_pages = len(re.findall(rb"/Type\s*/Page\b", pdf_bytes))
            assert pdf_pages == pages, f"PDF pages {pdf_pages} != preview pages {pages}"

            # 10. Print stylesheet and print media
            page.emulate_media(media="print")
            expect(page.locator("#editorPane")).to_be_hidden()
            expect(page.locator(".toolbar")).to_be_hidden()
            expect(page.locator(".sheet-cap").first).to_be_hidden()
            expect(page.locator(".paper-page").first).to_be_visible()
            assert page.locator(".paper-page").first.evaluate("el => getComputedStyle(el).position") == "relative"
            assert "1" == page.locator("#paperStack").evaluate("el => String(getComputedStyle(el).zoom)")
            page.emulate_media(media="screen")

            # 11. Clear -> blank proof, then import the earlier backup back
            page.click("#clearDocBtn")
            s = state(page)
            assert s["isEmptyDoc"] is True and s["pageCount"] == 1
            assert s["data"]["basics"]["name"] == ""
            expect(page.locator(".r-empty")).to_be_visible()
            assert "空白校样" in page.locator("#pageBadgeText").inner_text()
            assert page.locator("#pageBadge").get_attribute("data-tone") == "idle"
            assert page.locator(".paper-page").count() == 1
            page.set_input_files("#jsonInput", str(exported_path))
            page.wait_for_function("window.__onepage.getState().data.basics.name === '周星河'")
            s = state(page)
            assert s["isEmptyDoc"] is False and s["pageCount"] == 1
            assert page.locator(".paper-page .r-name").inner_text() == "周星河"

            # 11b. Cancelling the import confirmation keeps the current resume untouched
            page.fill('input[data-bind="basics.name"]', "未覆盖测试")
            page.wait_for_timeout(80)
            dialog_mode["action"] = "dismiss"
            before_dialogs = dialog_mode["seen"]
            page.set_input_files("#jsonInput", str(exported_path))
            page.wait_for_function("window.__onepage.getState().data.basics.name === '未覆盖测试'")
            page.wait_for_timeout(250)
            assert dialog_mode["seen"] == before_dialogs + 1, "import should ask for confirmation"
            assert state(page)["data"]["basics"]["name"] == "未覆盖测试"
            assert page.locator(".paper-page .r-name").inner_text() == "未覆盖测试"
            dialog_mode["action"] = "accept"
            page.fill('input[data-bind="basics.name"]', "周星河")
            page.wait_for_timeout(80)

            # 12. Invalid imports are rejected with clear messages and leave data untouched
            page.set_input_files("#jsonInput", files=[{"name": "broken.json", "mimeType": "application/json", "buffer": b"{not json"}])
            page.wait_for_function("document.getElementById('toast').textContent.includes('不是有效的 JSON')")
            assert "err" in (page.locator("#toast").get_attribute("class") or "")
            assert state(page)["data"]["basics"]["name"] == "周星河"
            page.set_input_files("#jsonInput", files=[{"name": "other.json", "mimeType": "application/json", "buffer": json.dumps({"app": "other-tool", "data": {"basics": {"name": "黑客"}}}).encode()}])
            page.wait_for_function("document.getElementById('toast').textContent.includes('导入失败')")
            assert state(page)["data"]["basics"]["name"] == "周星河"

            # 13. No external network requests, no page errors or console errors
            external = [r for r in requests if not (r == URL or r.startswith(("blob:", "data:")))]
            assert external == [], f"Unexpected external requests: {external}"
            assert errors == [], f"page errors: {errors}"
            assert console_errors == [], f"console errors: {console_errors}"
            ctx.close()

            # 14. Mobile: editor-first with tabs, no horizontal overflow, scaled A4 preview
            mctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, bypass_csp=True)
            mp = mctx.new_page()
            merr = []
            mp.on("pageerror", lambda e: merr.append(str(e)))
            mp.goto(URL)
            mp.wait_for_selector("#sampleBtn")
            mp.wait_for_timeout(200)
            assert mp.locator(".mobile-tabs").is_visible()
            assert mp.locator("#editorPane").is_visible()
            assert not mp.locator("#previewPane").is_visible()
            ov1 = mp.evaluate("document.documentElement.scrollWidth - window.innerWidth")
            assert ov1 <= 1, f"mobile overflow before switching: {ov1}px"
            mp.locator("#tabPreview").tap()
            mp.wait_for_timeout(160)
            expect(mp.locator("#previewPane")).to_be_visible()
            expect(mp.locator("#editorPane")).to_be_hidden()
            assert mp.locator("#workspace").get_attribute("class").find("view-preview") >= 0
            zoom = float(mp.locator("#paperStack").evaluate("el => getComputedStyle(el).zoom"))
            assert 0.2 <= zoom <= 0.72, zoom
            box = mp.locator(".paper-page").first.bounding_box()
            assert box and box["width"] <= 390, box
            ov2 = mp.evaluate("document.documentElement.scrollWidth - window.innerWidth")
            assert ov2 <= 1, f"mobile overflow in preview: {ov2}px"
            mp.locator("#tabEdit").tap()
            mp.wait_for_timeout(120)
            expect(mp.locator("#editorPane")).to_be_visible()
            expect(mp.locator("#previewPane")).to_be_hidden()
            mp.fill('input[data-bind="basics.name"]', "移动端改名")
            assert state(mp)["data"]["basics"]["name"] == "移动端改名"
            mp.locator("#tabPreview").tap()
            mp.wait_for_timeout(160)
            assert mp.locator(".paper-page .r-name").inner_text() == "移动端改名"
            assert merr == [], merr
            mctx.close()

            browser.close()
            print("OnePage e2e: all checks passed")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()