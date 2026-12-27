import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import vm from 'node:vm';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const html = readFileSync(join(root, 'index.html'), 'utf8');
const match = html.match(/<script id="core-js">([\s\S]*?)<\/script>/);
assert.ok(match, 'core-js script block must exist');

const sandbox = { Set, Map, JSON, Date, Math, Number, String, Array, Object, RegExp, isFinite };
sandbox.globalThis = sandbox;
vm.runInNewContext(match[1], sandbox, { filename: 'core-js' });
const C = sandbox.OnePageCore;

test('sampleDoc is complete and emptyDoc is truly empty', () => {
  const s = C.sampleDoc();
  for (const k of ['basics', 'summary', 'experience', 'projects', 'education', 'skills', 'extras']) assert.ok(k in s, k);
  assert.equal(s.basics.name, '林知远');
  assert.equal(s.experience.length, 2);
  assert.equal(C.isDocEmpty(s), false);
  const e = C.emptyDoc();
  assert.equal(C.isDocEmpty(e), true);
  assert.deepEqual(Array.from(C.ARRAY_NAMES), ['experience', 'projects', 'education', 'skills', 'extras']);
  for (const arr of C.ARRAY_NAMES) {
    const b = C.blankEntry(arr);
    assert.deepEqual(Object.keys(b), Array.from(C.ENTRY_KEYS[arr]), arr);
    assert.ok(Object.values(b).every((v) => v === ''));
  }
});

test('clone() detaches nested objects', () => {
  const s = C.sampleDoc();
  const c = C.clone(s);
  c.basics.name = '别人';
  c.experience[0].company = '别家公司';
  assert.equal(s.basics.name, '林知远');
  assert.equal(s.experience[0].company, '澄明科技');
});

test('isDocEmpty ignores whitespace and sees any real field', () => {
  const e = C.emptyDoc();
  e.basics.name = '   ';
  e.summary = '\n\t ';
  e.experience = [C.blankEntry('experience')];
  assert.equal(C.isDocEmpty(e), true);
  e.experience[0].bullets = '做了一件事';
  assert.equal(C.isDocEmpty(e), false);
  const p = C.emptyDoc();
  p.basics.photo = 'data:image/jpeg;base64,AAAA';
  assert.equal(C.isDocEmpty(p), false);
});

test('splitLines normalises newlines, trims and drops empty lines', () => {
  assert.deepEqual(Array.from(C.splitLines('  a  \r\n\n b\r c \n ')), ['a', 'b', 'c']);
  assert.deepEqual(Array.from(C.splitLines('')), []);
  assert.deepEqual(Array.from(C.splitLines(null)), []);
  assert.deepEqual(Array.from(C.splitLines('一条  中间有空格')), ['一条  中间有空格']);
});

test('safeHref allows normal links and blocks dangerous schemes', () => {
  assert.equal(C.safeHref('email', 'a@b.com'), 'mailto:a@b.com');
  assert.equal(C.safeHref('email', 'a b@c.com'), '');
  assert.equal(C.safeHref('url', 'github.com/foo/bar'), 'https://github.com/foo/bar');
  assert.equal(C.safeHref('url', 'https://example.com/a?b=1#c'), 'https://example.com/a?b=1#c');
  assert.equal(C.safeHref('url', 'http://example.com'), 'http://example.com');
  assert.equal(C.safeHref('url', 'localhost:3000/me'), 'https://localhost:3000/me');
  assert.equal(C.safeHref('url', 'javascript:alert(1)'), '');
  assert.equal(C.safeHref('url', 'JaVaScRiPt:alert(1)'), '');
  assert.equal(C.safeHref('url', 'data:text/html,<script>'), '');
  assert.equal(C.safeHref('url', 'file:///etc/passwd'), '');
  assert.equal(C.safeHref('url', 'not a url'), '');
  assert.equal(C.safeHref('url', 'hello'), '');
  assert.equal(C.safeHref('url', ''), '');
});

test('buildContactItems keeps order, drops blanks and builds safe hrefs', () => {
  const b = { email: ' a@b.com ', phone: '138', city: '', website: 'me.dev', handle: 'javascript:bad' };
  const items = JSON.parse(JSON.stringify(C.buildContactItems(b)));
  assert.deepEqual(items, [
    { kind: 'email', label: 'a@b.com', href: 'mailto:a@b.com' },
    { kind: 'phone', label: '138', href: '' },
    { kind: 'website', label: 'me.dev', href: 'https://me.dev' },
    { kind: 'handle', label: 'javascript:bad', href: '' }
  ]);
  assert.equal(C.buildContactItems({}).length, 0);
});

test('fileBaseName keeps Chinese, strips dangerous characters, falls back to resume', () => {
  assert.equal(C.fileBaseName('林知远'), '林知远');
  assert.equal(C.fileBaseName('  a/b:c*?  '), 'a_b_c__');
  assert.equal(C.fileBaseName('...'), 'resume');
  assert.equal(C.fileBaseName(''), 'resume');
  assert.equal(C.fileBaseName('x'.repeat(200)).length, 80);
});

test('normalizeDoc accepts exported wrapper and bare documents', () => {
  const sample = JSON.parse(JSON.stringify(C.sampleDoc()));
  const exported = JSON.stringify({ app: 'onepage-resume', version: 1, data: sample, settings: { template: 'grid', accent: 'pine', density: 'compact' } });
  const a = C.normalizeDoc(exported);
  assert.equal(a.ok, true);
  assert.deepEqual(JSON.parse(JSON.stringify(a.data)), sample);
  assert.deepEqual({ ...a.settings }, { template: 'grid', accent: 'pine', density: 'compact' });

  const b = C.normalizeDoc({ basics: { name: '只填名字' }, summary: '你好' });
  assert.equal(b.ok, true);
  assert.equal(b.data.basics.name, '只填名字');
  assert.equal(b.data.basics.email, '');
  assert.deepEqual(Array.from(b.data.experience), []);
  assert.deepEqual({ ...b.settings }, { template: 'modern', accent: 'cobalt', density: 'normal' });
});

test('normalizeDoc rejects junk, wrong apps and bad JSON', () => {
  assert.equal(C.normalizeDoc(null).ok, false);
  assert.equal(C.normalizeDoc('{').ok, false);
  assert.equal(C.normalizeDoc([]).ok, false);
  assert.equal(C.normalizeDoc({}).ok, false);
  assert.equal(C.normalizeDoc({ foo: 'bar' }).ok, false);
  assert.equal(C.normalizeDoc({ app: 'other-tool', data: { basics: { name: 'x' } } }).reason, 'wrong-app');
  assert.equal(C.normalizeDoc('null').ok, false);
});

test('normalizeDoc sanitises photo, arrays, limits and settings', () => {
  const raw = {
    app: 'onepage-resume',
    data: {
      basics: { name: 123, photo: 'javascript:alert(1)', showPhoto: true, evil: 'x' },
      summary: 42,
      experience: 'not-an-array',
      projects: Array.from({ length: 40 }, (_, i) => ({ name: 'p' + i, extra: 'nope' })),
      education: [{ school: 'A', detail: 'ok', __proto__: { polluted: true } }],
      skills: null,
      extras: [{ title: 'x', content: 'y' }]
    },
    settings: { template: 'nope', accent: 'neon', density: 'huge' }
  };
  const r = C.normalizeDoc(raw);
  assert.equal(r.ok, true);
  assert.equal(r.data.basics.name, '123');
  assert.equal(r.data.basics.photo, '');
  assert.equal(r.data.basics.showPhoto, false);
  assert.equal('evil' in r.data.basics, false);
  assert.equal(r.data.summary, '42');
  assert.deepEqual(Array.from(r.data.experience), []);
  assert.equal(r.data.projects.length, 24);
  assert.deepEqual(Object.keys(r.data.projects[0]), Array.from(C.ENTRY_KEYS.projects));
  assert.equal(r.data.education[0].detail, 'ok');
  assert.equal(r.data.education[0].polluted, undefined);
  assert.equal(({}).polluted, undefined);
  assert.deepEqual({ ...r.settings }, { template: 'modern', accent: 'cobalt', density: 'normal' });

  const okPhoto = 'data:image/png;base64,iVBORw0KGgo=';
  const r2 = C.normalizeDoc({ basics: { photo: okPhoto, showPhoto: true } });
  assert.equal(r2.data.basics.photo, okPhoto);
  assert.equal(r2.data.basics.showPhoto, true);
  const r3 = C.normalizeDoc({ basics: { photo: okPhoto, showPhoto: false } });
  assert.equal(r3.data.basics.showPhoto, false);
  const longBullets = 'x'.repeat(9000);
  const r4 = C.normalizeDoc({ experience: [{ company: 'A', bullets: longBullets }] });
  assert.equal(r4.data.experience[0].bullets.length, 8000);
});

function pack(list, height) {
  const res = C.paginateBlocks(list, height);
  return { pages: JSON.parse(JSON.stringify(res.pages)), overflow: res.overflow };
}

test('paginateBlocks packs greedily and handles empty input', () => {
  assert.deepEqual(pack([], 1000), { pages: [[]], overflow: false });
  assert.deepEqual(pack([
    { type: 'entry', height: 400 }, { type: 'entry', height: 400 },
    { type: 'entry', height: 300 }, { type: 'entry', height: 300 }
  ], 1000), { pages: [[0, 1], [2, 3]], overflow: false });
  assert.deepEqual(pack([{ type: 'entry', height: 500 }, { type: 'entry', height: 500 }, { type: 'entry', height: 1 }], 1000).pages, [[0, 1], [2]]);
});

test('paginateBlocks never leaves a section heading alone at the bottom', () => {
  assert.deepEqual(pack([
    { type: 'entry', height: 700 }, { type: 'heading', height: 100 }, { type: 'entry', height: 300 }
  ], 1000), { pages: [[0], [1, 2]], overflow: false });
  assert.deepEqual(pack([
    { type: 'heading', height: 50 }, { type: 'entry', height: 700 },
    { type: 'heading', height: 80 }, { type: 'entry', height: 300 }
  ], 1000).pages, [[0, 1], [2, 3]]);
  // Heading fits, first entry does not -> both move to the next page.
  assert.deepEqual(pack([
    { type: 'entry', height: 850 }, { type: 'heading', height: 80 }, { type: 'entry', height: 120 }
  ], 1000).pages, [[0], [1, 2]]);
  // A normal section keeps heading + first entry together on the new page.
  assert.deepEqual(pack([
    { type: 'entry', height: 900 }, { type: 'heading', height: 90 }, { type: 'entry', height: 400 }, { type: 'entry', height: 300 }
  ], 1000).pages, [[0], [1, 2, 3]]);
});

test('paginateBlocks flags content that cannot fit on one page', () => {
  const one = pack([{ type: 'entry', height: 1200 }], 1000);
  assert.deepEqual(one.pages, [[0]]);
  assert.equal(one.overflow, true);
  const combo = pack([{ type: 'heading', height: 100 }, { type: 'entry', height: 950 }], 1000);
  assert.equal(combo.overflow, true);
});

test('index.html stays single-file, offline and print-ready', () => {
  assert.match(html, /connect-src 'none'/);
  assert.match(html, /@page\s*\{\s*size:\s*A4/);
  assert.match(html, /@media print/);
  // Print must force a light canvas, otherwise <meta name="color-scheme" content="dark"> prints dark margins.
  assert.match(html, /@media print\s*\{\s*:root\s*\{\s*color-scheme:\s*light\s*!important/);
  assert.match(html, /window\.print\(\)/);
  assert.doesNotMatch(html, /<script[^>]+src=/i);
  // Canonical metadata is allowed; stylesheets/preloads/external links are not.
  assert.doesNotMatch(html, /<link(?![^>]*rel=["']canonical["'])[^>]+href=["']https?:/i);
  assert.match(html, /<link rel="canonical" href="https:\/\/crx1314\.github\.io\/onepage-resume\/">/);
  assert.match(html, /<meta property="og:image" content="https:\/\/crx1314\.github\.io\/onepage-resume\/assets\/og-cover\.png">/);
  assert.doesNotMatch(html, /@import\s+url/i);
  assert.doesNotMatch(html, /\bfetch\s*\(/);
  assert.doesNotMatch(html, /XMLHttpRequest/);
  assert.doesNotMatch(html, /sendBeacon/);
  assert.doesNotMatch(html, /google-analytics|gtag\(|plausible|umami/i);
});