# OnePage Resume · 一页简历

[![Tests](https://github.com/crx1314/onepage-resume/actions/workflows/test.yml/badge.svg)](https://github.com/crx1314/onepage-resume/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-6f8fff.svg)](LICENSE)
[![Live demo](https://img.shields.io/badge/%E2%96%B6_Live_Demo-Try_in_Browser-ff7a45)](https://crx1314.github.io/onepage-resume/)
[![Single file](https://img.shields.io/badge/single--file-HTML-131c2b)]()
[![No watermark](https://img.shields.io/badge/export-PDF_no_watermark-131c2b)]()

**Write it clearly. Fit it on one page.**

[**▶ Try OnePage Resume online →**](https://crx1314.github.io/onepage-resume/) · [Download the standalone HTML](https://github.com/crx1314/onepage-resume/releases/latest) · [中文说明](README.zh-CN.md)

<img src="assets/demo.gif" width="880" alt="OnePage Resume demo: switch between Classic, Grid and Modern templates and change accent colors on the same content">

> **中文简介**：一页简历 OnePage Resume 是一个单文件、零依赖、100% 离线的 A4 简历排版与分页工具。左边填结构化内容，右边实时排出真实 A4 校样：自动分页、3 套 ATS 友好单栏模板、4 种强调色、3 档疏密、可选照片、JSON 备份；点「打印 / 存为 PDF」走浏览器原生打印，无水印、无页脚广告、不上传、不开会员。完整中文说明见 [README.zh-CN.md](README.zh-CN.md)。

OnePage Resume is a **single-file, zero-dependency, 100% offline** A4 resume typesetter. Fill in structured content on the left; on the right a real A4 proof updates on every keystroke. Content flows onto extra pages automatically, switching templates never drops a word, and “Print / Save as PDF” uses your browser's native print pipeline — no watermark, no footer ads, no sign-up, and no paywall.

## Why not use a paid resume template site?

| | OnePage Resume | Typical online resume template site |
| --- | --- | --- |
| Price | Free and MIT-licensed, no VIP tier | Free to browse; often paywalled at PDF export |
| Watermark / footer ads | None — clean A4 output | Some free exports add a watermark or footer |
| Your personal data | Stays in your browser; no upload, no account | Uploaded to the site / tied to an account |
| One-page fit | Real A4 measurement, live page badge, auto pagination | Manual nudging in Word or an editor |
| Templates | 3 restrained, ATS-friendly single-column designs | Often two-column “designer” layouts that ATS reads poorly |
| Offline | Works offline as one HTML file | Needs a network connection |

*Third-party names are trademarks of their owners; competitor features and pricing can change. If you need `.docx` output, a creative two-column portfolio layout, or LaTeX-level control, use a dedicated tool — OnePage Resume deliberately stays small and local.*

## Who is it for

**It is for you if:**

- You're writing a campus, experienced-hire, internship, or career-change resume and want a clean, focused, ATS-friendly one-pager;
- You're tired of resume builder sites that lock templates behind VIP plans, charge for PDF export, stamp watermarks, or force a login;
- Your resume contains your real name, phone number, email, and photo, and you'd rather not upload it to a random online editor;
- You work offline or on an intranet, or want to hand one HTML file to a friend and have it just work;
- You want to compare a few restrained templates, accent colors, and density levels on the same content in seconds;
- You're a career coach, counselor, or volunteer helping others polish resumes without installing software.

**It is not for you if:**

- You need a two-column poster-style, portfolio-style, or visual-designer resume — there are only three restrained, ATS-friendly single-column templates;
- You need a deeply typeset multi-page academic CV (publication lists, teaching history, etc.) — automatic pagination exists, but the product's whole point is telling your story on one page;
- You need cloud sync, real-time collaboration, version history, auto-apply, or hosted forms;
- You want AI to write, rewrite, or translate your experience for you — this is a typesetter and proofing tool, not a ghostwriter;
- You must submit a `.docx` and keep editing it in Word, or need LaTeX / InDesign-level layout control;
- You need a template marketplace, custom CSS, or custom font uploads.

## What it solves

- **Paid-template traps:** previews are free, PDF export costs a subscription, and some outputs carry watermarks or footer ads. OnePage Resume is free end to end and prints a clean A4.
- **Page-fit anxiety:** no more nudging line spacing in Word and deleting blank lines by feel. Every block is measured and paginated automatically, and a badge tells you “just one page” or “N pages · too long”.
- **Fake previews:** the proof uses real 210×297 mm A4 geometry. The hidden measurer and the print stylesheet share the exact same resume CSS; printing emits only the proof pages, with no toolbar or browser headers.
- **Privacy doubts:** a resume is packed with personal data. The app never touches the network, stores everything in your browser, and exports a JSON backup you can carry to another device.
- **Redesigning from scratch:** switch templates, accent colors, or density without touching a single word. Each entry moves as one whole block, and section headings never sit alone at the bottom of a page.

## Features

| Area | What it does |
| --- | --- |
| Editing | Seven collapsible sections: Basics, Summary, Experience, Projects, Education, Skills, and Certificates & Extras. Add, remove, move entries up/down; newly added entries focus the first field automatically |
| Layout | Three single-column ATS-friendly templates: **Classic** (centered serif), **Modern** (left-aligned sans), **Grid** (left time-column grid); four accent colors (Cobalt / Ink / Vermilion / Pine); three density levels (Relaxed / Normal / Compact) |
| Live proof | Real A4 (210×297 mm, 14×15 mm margins, 180×269 mm content box). Every edit re-typesets immediately; the desktop preview pane sticks while you edit |
| Auto pagination | Blocks are measured and packed greedily; each entry stays whole on one page; when the next block won't fit, trailing section headings are carried forward so no heading is orphaned at a page bottom |
| Page badge | Shows `A4 · 空白校样` (blank proof) / `A4 · 刚好一页` (fits one page) / `A4 · N 页 · 偏长` (N pages · long) / `A4 · N 页 · 有内容超页` (N pages · one block exceeds a page) |
| Photo (optional) | Upload a photo, it is center-cropped to a 240×240 JPEG and embedded as Base64; toggle visibility or remove it anytime. Recommended off for ATS and overseas applications |
| Print / PDF | “Print / Save as PDF” opens native print with `@page` A4 and 14×15 mm margins; print media hides the toolbar, editor, header/footer and emits only proof pages; light canvas is forced so PDF margins never turn dark |
| Backup & migration | Export JSON (`Name-一页简历.json`); import validates and sanitizes fields, caps array and text lengths, and blocks unsafe link schemes. Files over 5 MB or from other apps are rejected without touching your data; a confirmation dialog guards replacement |
| Autosave | Debounced 240 ms write to the current browser's `localStorage` (key `onepage-resume:v1`); survives refresh. Sample / clear / import all ask for confirmation first |
| Mobile | At 390 px wide, switch between “编辑内容” (Edit) and “预览校样” (Preview) tabs; the proof scales to the screen; no horizontal scrolling |
| Privacy | Strict CSP blocks all network access: no backend, analytics, remote fonts, or CDN; works offline |

## Screenshots

The same sample content in all three templates (Classic / Modern / Grid) — not a single word changes.

![Three resume templates compared](assets/screenshot-templates.png)

When content exceeds one page it splits into multiple A4 proofs, while the badge reports the page count and length warning; headings are never orphaned between pages.

![Multi-page auto pagination](assets/screenshot-multipage.png)

On mobile: edit on one tab, preview on the other, scaled to fit the screen.

![Mobile editor and proof](assets/screenshot-mobile.png)

## Quick start

### Use it directly

1. Get this repository (download the ZIP or `git clone`).
2. Double-click `index.html`. No install, build step, network connection, or server required.
3. A complete sample resume is already loaded so you can start editing right away, or click “清空重写” to start from a blank page.

Any static server works too:

```bash
python3 -m http.server 8080
# open http://localhost:8080
```

`index.html` is completely self-contained: you can send that single file to someone else and it still works.

### Use it online

Open <https://crx1314.github.io/onepage-resume/> — nothing to install, and nothing is uploaded. After loading it keeps working offline.

### Download the standalone HTML

Grab `OnePage-Resume-v1.0.0.html` from [Releases](https://github.com/crx1314/onepage-resume/releases/latest), double-click it, and start editing. One file, no install.

### Clone locally

```bash
git clone https://github.com/crx1314/onepage-resume.git
cd onepage-resume
# double-click index.html
```

## How to use it

### 1. Fill in the content

- Click a section header to expand or collapse it. Use “+” to add an entry; move entries up/down or delete them from each entry's toolbar.
- For “what you did” in Experience / Projects, **write one bullet per line**, start with an action verb, and include numbers where possible. Blank lines are ignored, and empty entries never show up in the proof.
- Every keystroke updates the proof immediately; there is no Save button. Content is autosaved to this browser (debounced ~0.24 s).

### 2. Switch the layout

- **Template:** Classic (serif, centered — academia, public sector, traditional industries), Modern (sans, accent colors — internet and general roles), Grid (left time-column grid — engineering and project-heavy resumes).
- **Accent:** Cobalt / Ink / Vermilion / Pine, affecting heading markers, rules, and dates.
- **Density:** Relaxed / Normal / Compact. If you're just a few lines over one page, Compact usually pulls it back; don't shrink text into illegibility just to cram more in — **a one-page resume is better when you cut weaker points.**

### 3. Read the page badge

| Badge | Meaning | What to do |
| --- | --- | --- |
| `A4 · 空白校样` | Nothing meaningful has been filled in yet | Type on the left; the proof grows as an A4 sheet |
| `A4 · 刚好一页` | Everything fits on one A4 page | Ready to print / save as PDF |
| `A4 · N 页 · 偏长` | Content exceeds one page and has been split into N A4 sheets | Try Compact, tighten bullets, or cut weaker items; if a multi-page resume is intentional, it prints fine as is |
| `A4 · N 页 · 有内容超页` | A single entry is taller than a full page and would be clipped at the bottom | Shorten that entry or split it into two |

Pagination rules:

- Each entry (a job, a project, an education item, etc.) moves to the next page as a whole block — it is never cut in half;
- If a section heading sits at the bottom with no room for its first block, the heading travels to the next page with it;
- Switching template, accent, or density can change the page count; the badge updates instantly.

### 4. Photo (optional)

- Under Basics, click “选择照片（可选）”; the photo is center-cropped to 240×240 JPEG and stored locally. Check “在校样里显示照片” to show it on the proof.
- **Advice:** leave the photo off for overseas roles, multinational companies, and ATS screening. Turn it on only when a domestic application asks for one.
- “移除” deletes the stored photo data.

### 5. Print / Save as PDF

1. Click the orange “打印 / 存为 PDF” button.
2. In the browser print dialog, choose **“Save as PDF”** (or the system PDF printer) as the destination.
3. Paper size: **A4**; scale: **Default / 100%**; margins: **Default**.
4. **Uncheck “Headers and footers”** — otherwise the browser adds the URL, date, and page numbers in the margins.
5. If accent colors, rules, or blocks are missing, enable “Background graphics”. Styles declare forced print color, but browsers differ slightly.
6. Save. Only the A4 proof pages are printed — no toolbar, editor, headers/footers, or watermark.

> Why no built-in PDF generator? Native printing uses your system's fonts and layout engine, so Chinese line breaking, spacing, and pagination match the proof without shipping a several-hundred-KB PDF library. The trade-off is that fonts vary slightly across machines, so **export and inspect the PDF on the same computer you're applying from**.

### 6. Save, back up, and move devices

- Your resume is autosaved to the current browser's `localStorage`, so refreshing or reopening keeps it.
- Before switching computers, browsers, clearing site data, or changing domains: click “导出 JSON” to save `Name-一页简历.json`; on the new device click “导入 JSON” and confirm (template, accent, and density are included).
- Importing **replaces** the current resume; a confirmation dialog appears first, and Cancel keeps your data. If you're recovering from a mistake, export the current version first.
- Clearing browser data, private windows, and other browsers/devices do not sync — there is no cloud sync.

## JSON backup format

Exports are UTF-8 JSON with this shape:

```json
{
  "app": "onepage-resume",
  "version": 1,
  "exportedAt": "2026-12-26T00:00:00.000Z",
  "data": {
    "basics": {
      "name": "Lin Zhiyuan",
      "role": "Senior Frontend Engineer",
      "email": "lin.zhiyuan@example.com",
      "phone": "138 0000 1234",
      "city": "Shanghai",
      "website": "linzhiyuan.dev",
      "handle": "github.com/linzhiyuan",
      "photo": "",
      "showPhoto": false
    },
    "summary": "Two or three sentences about who you are.",
    "experience": [
      { "company": "Company", "role": "Title", "period": "2022.03 — Present", "location": "Shanghai", "bullets": "First bullet\nSecond bullet" }
    ],
    "projects": [
      { "name": "Project", "role": "Role", "period": "2023 — Present", "link": "github.com/you/repo", "bullets": "Highlights" }
    ],
    "education": [
      { "school": "University", "degree": "B.Eng. in Software Engineering", "period": "2016.09 — 2020.06", "detail": "Notes" }
    ],
    "skills": [
      { "category": "Languages", "items": "TypeScript / JavaScript / SQL" }
    ],
    "extras": [
      { "title": "CET-6", "content": "612" }
    ]
  },
  "settings": { "template": "modern", "accent": "cobalt", "density": "normal" }
}
```

Import rules:

- Accepts the `{ app, version, data, settings }` wrapper or a bare document with resume fields. A different `app` value or a JSON object with no known resume fields is rejected.
- Maximum file size is 5 MB. Invalid JSON, bad structure, or read failures show a plain-language error and leave the current resume untouched.
- Each list is capped at 24 entries; `bullets` is capped at 8,000 characters, `detail` at 2,000, other entry fields and basics fields at 800/400, and `summary` at 4,000. Longer text is truncated.
- Photos are accepted only as `data:image/png|jpeg|webp;base64,...` (≤ 900,000 characters); other values are cleared.
- `javascript:`, `data:`, `vbscript:`, and `file:` links are stripped; plain domains are prefixed with `https://`.
- Unknown template / accent / density values fall back to defaults (modern / cobalt / normal).

## Supported formats and known limitations

| Item | Details |
| --- | --- |
| Paper | A4 only (210×297 mm); Letter, B5, etc. are not supported |
| Output | PDF or paper via the browser's native print dialog. No built-in PDF generator and no `.docx` export |
| Templates | Three single-column templates; no custom HTML / CSS or font uploads |
| Language | The UI is Simplified Chinese; resume text can be any Chinese or English content |
| Fonts | Uses system fonts (sans: PingFang SC / Microsoft YaHei / Noto Sans SC; serif: Songti SC / SimSun / Noto Serif SC). Fonts vary across machines, so line breaks and page counts can shift by a line or two — verify the PDF on the exporting machine |
| Long entries | A single block taller than one page is not split; it is flagged “有内容超页” and clipped at the bottom. Shorten it or split it into two entries |
| Photo | Stored as a 240×240 JPEG only; leave it off for ATS / overseas applications; EXIF is not preserved |
| Autosave | Current browser's `localStorage` only, no cross-device sync; clearing site data, private browsing, or switching browsers loses visibility — keep a JSON backup |
| Print colors | The browser's “Background graphics” setting can affect accents and rules; enable it if they're missing |
| Browsers | Recent Chrome / Edge / Firefox / Safari with `canvas`, `localStorage`, `window.print()`, and CSS `zoom` support |

## FAQ

**Is it really free and watermark-free?**

Yes. No login, no membership, no paid templates, no export limits, no watermarks, and no footer ads. It is an MIT-licensed open-source project.

**Is my resume uploaded anywhere?**

No. The page's CSP sets `default-src 'none'` and `connect-src 'none'`, so scripts cannot make a single network request. Content lives in your browser's localStorage. Double-click `index.html` with the network unplugged and it still edits and prints.

**How do I get a PDF?**

Click “打印 / 存为 PDF” → choose “Save as PDF” as the destination → A4, default margins, uncheck “Headers and footers” → Save. The PDF page count matches the proof and contains no toolbar or watermark.

**Why are some colors / accent bars missing from my PDF?**

Browsers treat print backgrounds differently. Enable “Background graphics” in the print dialog. Text, rules, and body content are unaffected.

**Why did switching templates turn one page into two?**

Templates differ slightly in font size, line height, and heading spacing. When content sits right at the page boundary, a template or density switch can add a couple of lines. The badge shows `N 页 · 偏长`; try Compact or trim weaker items.

**Why does the badge say “偏长” or “有内容超页”?**

- `偏长` (too long): content exceeds one page and has been split automatically; tighten it or switch to Compact.
- `有内容超页` (block exceeds page): a single entry is taller than a whole page and can't be split automatically; break it into two entries or cut text.

**Why is my exported PDF occasionally one line different from the proof?**

Pagination is measured in your current browser. A different computer, OS font set, or browser can change text metrics and line breaks slightly. Always verify the PDF on the same machine and browser that exported it.

**How do I move my resume to another computer?**

Export JSON on the old computer, transfer `Name-一页简历.json` securely, then click “导入 JSON” and confirm on the new device. The file contains plain-text personal data and Base64 photos — store it like a sensitive document and don't post it publicly.

**I clicked “清空重写” by accident — can I undo it?**

A confirmation dialog appears first; once confirmed, the content is cleared and autosaved immediately, and there is no undo. Export a JSON backup before making risky edits.

**Should I include a photo?**

It depends: some domestic portal systems expect one; internet companies, multinationals, overseas roles, and ATS screening usually prefer no photo. The tool keeps photos hidden by default — your call.

**Can I use it commercially or redistribute it?**

Yes. The code is MIT-licensed: use, modify, distribute, and sell freely, keeping the copyright and license notice in `LICENSE`.

## Privacy and security

- No backend, accounts, analytics, remote fonts, CDN assets, or ads;
- Strict CSP: `default-src 'none'`, `connect-src 'none'`, `form-action 'none'`, etc. — the page cannot make network requests;
- Resume content and photos stay in the current browser's `localStorage` (key `onepage-resume:v1`); nothing is uploaded or synced;
- Exported JSON is plaintext (with Base64 photos); treat it as sensitive;
- JSON import validates the app marker, caps file size (5 MB) and field lengths, and rejects unsafe link schemes and non-image data URLs;
- The page does not auto-update or execute remote code.

See [SECURITY.md](SECURITY.md) for details and how to report vulnerabilities.

## Development and testing

```bash
# 1. Core unit tests (zero dependencies, Node 18+)
node --test tests/core.test.mjs        # or npm test

# 2. Browser end-to-end tests (optional; needs Playwright + Chromium)
pip install playwright
python -m playwright install chromium
python tests/e2e.py                   # or npm run test:e2e

# 3. Regenerate README screenshots, demo GIF and social preview (needs Pillow)
pip install pillow
python tests/make_growth_assets.py
```

The end-to-end suite drives the editor in Chromium, imports a long multi-page resume, calls `page.pdf()`, and asserts that the exported PDF page count equals the proof page count while print media hides everything except the A4 pages. On Linux / CI set `PLAYWRIGHT_USE_BUNDLED=1` to launch Playwright's bundled Chromium directly; `.github/workflows/test.yml` already does this for GitHub Actions.

### Project layout

```text
onepage-resume/
├── index.html              # single-file app (CSS + pagination core + UI + print styles inline)
├── assets/                 # README screenshots, demo.gif & social cover
│   ├── demo.gif
│   ├── og-cover.png
│   ├── screenshot-desktop.png
│   ├── screenshot-templates.png
│   ├── screenshot-multipage.png
│   └── screenshot-mobile.png
├── tests/
│   ├── core.test.mjs       # pure-function unit tests
│   ├── e2e.py              # Chromium end-to-end regression (includes PDF page-count check)
│   ├── screenshots.py      # regenerate README screenshots
│   └── make_growth_assets.py  # regenerate demo.gif + og-cover.png
├── robots.txt / sitemap.xml
├── .github/                # Actions workflow, issue / PR templates
├── CONTRIBUTING.md
├── CHANGELOG.md
├── SECURITY.md
├── LICENSE
└── README.zh-CN.md
```

### Browser support

Modern browsers with `canvas`, `localStorage`, `window.print()`, CSS `zoom`, and ES2017+: Chrome / Edge 90+, Firefox 90+, Safari 15+. On phones, use the system browser or a recent Chrome / Safari.

## Contributing

Issues and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). When changing layout or print styles, please verify PDF page count and page background with `page.pdf()`.

## Roadmap

Ideas, not commitments:

- More accent colors and templates (still single-column and ATS-friendly);
- Optional `.docx` export (evaluated within the single-file constraint);
- Bilingual UI toggle (Chinese / English);
- Local “paste existing resume text” smart block splitter;
- A pre-print checklist (missing contact info, overly long bullets, etc.).

## Disclaimer

This tool is provided “AS IS”, without warranty of any kind, express or implied, including but not limited to merchantability, fitness for a particular purpose, and non-infringement.

- OnePage Resume is a **typesetting and pagination tool**. It does not write, polish, verify, or provide career advice, and it makes no guarantee about interviews, offers, or ATS outcomes. You are solely responsible for the truthfulness, accuracy, and legality of your resume content; do not fabricate experience, degrees, or certificates, or impersonate anyone.
- Templates, pagination, and print output depend on your browser, operating system, installed fonts, zoom level, and print settings, and may differ from screenshots. **Inspect every page of the exported PDF on the same device before submitting** to confirm nothing is clipped, misaligned, missing, or carrying extra headers/footers.
- Content is autosaved only in the current browser's `localStorage`, with no cloud backup or version history. Clearing browser data, switching devices, private browsing, or a browser failure can lose content. Export and safeguard JSON backups regularly. The authors and contributors are not liable for data loss, resume disclosure, malformed exports, missed opportunities, or any direct, indirect, incidental, or consequential damages.
- After using a shared computer, clear the browser data or click “清空重写”; exported JSON and PDF files contain personal information and should not be shared publicly.

## Star OnePage Resume

If this tool saved you a resume-site subscription or an upload of your phone number and photo, **give it a star** so more job seekers can find it — and share the [live link](https://crx1314.github.io/onepage-resume/) with someone who is still fighting a paywalled template site.

[![GitHub stars](https://img.shields.io/github/stars/crx1314/onepage-resume?style=social)](https://github.com/crx1314/onepage-resume)

## License

[MIT](LICENSE) © 2026 OnePage Resume contributors