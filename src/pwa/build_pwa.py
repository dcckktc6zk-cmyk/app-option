"""GitHub Pages용 설치형 웹앱(PWA) 폴더 만들기 → pwa/upload/
- 단지 데이터는 넣지 않음 (공개 주소이므로). 각자 폰/PC 브라우저에 저장.
- 처음 한 번 열면 인터넷 없이도 열림 (sw.js가 파일을 저장해 둠). PDF 도구도 함께 저장.
- GS건설 CI · 자이 BI 적용: 머리글 로고, 자이 색(딥블루·스카이블루), 첫 화면, 앱 아이콘 색."""
import re, os, shutil, json, hashlib, math
from PIL import Image, ImageDraw

VERSION, BUILT = '1.4.17', '2026-12-15'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'upload')
SRC = os.path.join(HERE, 'brand-src')
PDFJS = os.path.join(HERE, 'vendor')   # pdf.js (pdfjs-dist legacy build) — 바꿀 때는 이 폴더의 두 파일을 교체
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)

XI_DEEP, XI_SKY, XI_HERITAGE, XI_GRAY = (18, 45, 67), (75, 186, 230), (0, 133, 173), (216, 212, 205)
# 예시 파일: 시연용 가상 단지 '데모센트럴자이' (실제 고객·현장 자료 아님, ../demo/make_demo.py로 생성). 주소에 한글이 없도록 짧은 이름으로 올림
DEMO = os.path.join(ROOT, 'demo', 'out')
DEMO_FILES = [('demo-1a.xlsx', '데모센트럴자이 조합 유상옵션 계약현황_261020.xlsx'), ('demo-1b.xlsx', '데모센트럴자이 가전 계약현황_261020.xlsx'),
              ('demo-2a.xlsx', '데모센트럴자이 조합 유상옵션 계약현황_261120.xlsx'), ('demo-2b.xlsx', '데모센트럴자이 가전 계약현황_261120.xlsx')]
DEMO_JS = json.dumps({'1': [{'url': u, 'name': n} for u, n in DEMO_FILES[:2]], '2': [{'url': u, 'name': n} for u, n in DEMO_FILES[2:]]}, ensure_ascii=False)

# ── 로고: 받은 CI·BI 이미지에서 잘라 흰 바탕을 투명하게 (다시 그리지 않고 원본 그대로 사용) ──
def white_to_alpha(im):
    im = im.convert('RGB'); w, h = im.size; src = im.load()
    out = Image.new('RGBA', (w, h)); dst = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b = src[x, y]
            a = max(255 - r, 255 - g, 255 - b) / 255
            if a < 0.06: dst[x, y] = (0, 0, 0, 0); continue
            a = min(1.0, a * 1.04)
            un = lambda c: max(0, min(255, round((c - 255 * (1 - a)) / a)))
            dst[x, y] = (un(r), un(g), un(b), round(a * 255))
    return out
gs = Image.open(os.path.join(SRC, 'GSEC.jpg'))
gs_logo = white_to_alpha(gs.crop((236, 931, 770, 1119)))   # 'GS건설' 조합형
gs_logo.save(os.path.join(OUT, 'gs-logo.png'), optimize=True)
xi = Image.open(os.path.join(SRC, 'Xi_BI.png')).convert('RGBA')
bg = Image.new('RGBA', xi.size, (255, 255, 255, 255)); bg.alpha_composite(xi); xi_rgb = bg.convert('RGB')
crop = xi_rgb.crop((351, 107, 633, 263)); w, h = crop.size; px = crop.load()
mask = Image.new('L', (w, h)); mp = mask.load()
for y in range(h):
    for x in range(w):
        mp[x, y] = max(0, min(255, round((255 - px[x, y][1]) / (255 - XI_DEEP[1]) * 255)))  # 한 가지 색 로고 → 농도로 투명도
for name, col in (('xi-navy.png', XI_DEEP), ('xi-white.png', (255, 255, 255))):
    im = Image.new('RGBA', (w, h), col + (0,)); im.putalpha(mask); im.save(os.path.join(OUT, name), optimize=True)
GS_W = round(gs_logo.width * 20 / gs_logo.height); XI_W = round(w * 15 / h)

# ── 앱 아이콘: 자이 색으로 만든 전용 아이콘 (회사 로고를 아이콘으로 쓰지 않음 — 공식 앱으로 오해받지 않게) ──
def lerp(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
def icon(size, rounded=True):
    S = 1024; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); g = Image.new('RGBA', (S, S)); gp = g.load()
    for y in range(S):
        c = lerp(XI_HERITAGE, XI_DEEP, y / (S - 1)) + (255,)
        for x in range(S): gp[x, y] = c
    m = Image.new('L', (S, S), 0); d0 = ImageDraw.Draw(m)
    if rounded: d0.rounded_rectangle([41, 41, S - 42, S - 42], radius=225, fill=255)
    else: d0.rectangle([0, 0, S, S], fill=255)
    im.paste(g, (0, 0), m); d = ImageDraw.Draw(im); white = (255, 255, 255, 255)
    k = 1.0 if rounded else 0.84; ox = oy = 0 if rounded else (S - S * k) / 2
    T = lambda x, y: (ox + x * k, oy + y * k)
    ground = 812
    for x0, top, x1 in [(205, 470, 395), (415, 290, 615), (635, 540, 815)]:
        d.rectangle([*T(x0, top), *T(x1, ground)], fill=white)
        cw, ch, gx, gy = 46, 40, 34, 34
        cols = max(1, int((x1 - x0 - gx) // (cw + gx))); span = cols * cw + (cols - 1) * gx; sx = x0 + (x1 - x0 - span) / 2; yy = top + 48
        while yy + ch < ground - 40:
            for c in range(cols):
                xx = sx + c * (cw + gx); d.rectangle([*T(xx, yy), *T(xx + cw, yy + ch)], fill=XI_HERITAGE + (255,))
            yy += ch + gy
    d.rectangle([*T(150, ground), *T(874, ground + 26)], fill=white)
    cx, cy, R = 770, 770, 170
    d.ellipse([*T(cx - R - 26, cy - R - 26), *T(cx + R + 26, cy + R + 26)], fill=white)
    d.ellipse([*T(cx - R, cy - R), *T(cx + R, cy + R)], fill=XI_SKY + (255,))
    pts = [T(cx - R * .48, cy + R * .02), T(cx - R * .12, cy + R * .38), T(cx + R * .52, cy - R * .36)]
    d.line(pts, fill=XI_DEEP + (255,), width=round(48 * k), joint='curve')
    for x, y in (pts[0], pts[-1]): r = 24 * k; d.ellipse([x - r, y - r, x + r, y + r], fill=XI_DEEP + (255,))
    return im.resize((size, size), Image.LANCZOS)
icon(192).save(os.path.join(OUT, 'icon-192.png'), optimize=True)
icon(512).save(os.path.join(OUT, 'icon-512.png'), optimize=True)
icon(512, rounded=False).save(os.path.join(OUT, 'icon-maskable.png'), optimize=True)
icon(180, rounded=False).convert('RGB').save(os.path.join(OUT, 'apple-touch-icon.png'), optimize=True)
icon(64).save(os.path.join(OUT, 'favicon.png'), optimize=True)

# ── 화면(index.html) ──
src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
src = re.sub(r'<meta name="claude:viewport-fit-sides"[^>]*>\n', '', src)
src = re.sub(r'<link rel="stylesheet" href="https://fonts[^>]*>\n', '', src)
old_brand = re.search(r'<div class="brand">.*?</div>', src).group(0)
src = src.replace(old_brand, f'<div class="brand"><span class="gsl"><img src="gs-logo.png" alt="GS건설" width="{GS_W}" height="20"></span><img class="xil" src="xi-white.png" alt="Xi" width="{XI_W}" height="15"><span class="bt">옵션 관리</span></div>', 1)
brand_css = """<style id="brand">
/* GS건설 CI · 자이 BI: 자이 딥블루 머리글, 스카이블루 강조 */
:root{--accent:#122D43;--accent-rgb:18,45,67;--accent-ink:#00698A;--accent-soft:#E2F2FA;--on-accent:#FFFFFF;--hover:rgba(0,133,173,.07);--xi-deep:#122D43;--xi-sky:#4BBAE6;--xi-heritage:#0085AD;--xi-gray:#D8D4CD}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--accent:#4BBAE6;--accent-rgb:75,186,230;--accent-ink:#9CDDF5;--accent-soft:#103247;--on-accent:#06202E;--hover:rgba(75,186,230,.1)}}
:root[data-theme="dark"]{--accent:#4BBAE6;--accent-rgb:75,186,230;--accent-ink:#9CDDF5;--accent-soft:#103247;--on-accent:#06202E;--hover:rgba(75,186,230,.1)}
/* 선택지 구분 색(그래프 막대·점·배치도·알약): 자이 헤리티지 블루를 첫 색으로, 나머지는 따뜻한 주황·초록·보라.
   색약 구분(인접 ΔE ≥ 8)·밝기 범위·흰 바탕 대비 3:1을 검사해 고른 값. 글자로 쓸 때는 한 단계 진한 --kNt(옅은 바탕 위 5:1 이상) */
:root{--k1:#0079A0;--k1s:#E0F1F7;--k1t:#006689;--k2:#B4580F;--k2s:#FBEADB;--k2t:#984A0C;--k3:#17866A;--k3s:#DDF2EA;--k3t:#0E6C55;--k4:#8A56B8;--k4s:#EFE6F8;--k4t:#74449F;--base-bar:#CBD3DC}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--k1:#36A2CF;--k1s:#11303F;--k1t:#7CCBEA;--k2:#DB8641;--k2s:#3E2814;--k2t:#F0A86A;--k3:#35B086;--k3s:#0F3A2E;--k3t:#6CD3AE;--k4:#A283DC;--k4s:#30264D;--k4t:#C3A9EE;--base-bar:#3A4857}}
:root[data-theme="dark"]{--k1:#36A2CF;--k1s:#11303F;--k1t:#7CCBEA;--k2:#DB8641;--k2s:#3E2814;--k2t:#F0A86A;--k3:#35B086;--k3s:#0F3A2E;--k3t:#6CD3AE;--k4:#A283DC;--k4s:#30264D;--k4t:#C3A9EE;--base-bar:#3A4857}
.k1,.cell.k1{color:var(--k1t)} .k2,.cell.k2{color:var(--k2t)} .k3,.cell.k3{color:var(--k3t)} .k4,.cell.k4{color:var(--k4t)}
/* 고른 칩: 남색 테두리가 여러 개 모이면 무거워 보여, 글자와 같은 청록 테두리로 */
.chip[aria-pressed="true"]{border-color:var(--accent-ink)}
.bar{top:0;padding-top:env(safe-area-inset-top,0px);background:var(--xi-deep);border-bottom:0;color:#fff;box-shadow:0 1px 0 rgba(0,0,0,.08)}
/* 아이폰 상태 표시줄(시간·배터리) 자리: 머리글과 같은 남색. 밝은 띠가 남아 있으면 iOS가 그 띠를 남색 머리글 위로 번지게 그려 하얀 잔상처럼 보였음 */
body::before{background:var(--xi-deep)}
/* 화면을 아래로 당겨 튕길 때 머리글 위로 밝은 틈이 보이지 않게, 머리글 색을 위쪽으로 이어 둠 (페이지 바닥 쪽은 그대로 밝게) */
.bar::before{content:"";position:absolute;left:0;right:0;bottom:100%;height:100vh;background:inherit;pointer-events:none}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) body::before{background:#0B1F2E}}
:root[data-theme="dark"] body::before{background:#0B1F2E}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) .bar{background:#0B1F2E;box-shadow:0 1px 0 #1C3346}}
:root[data-theme="dark"] .bar{background:#0B1F2E;box-shadow:0 1px 0 #1C3346}
.brand{gap:10px;color:#fff}
.brand .gsl{display:inline-flex;align-items:center;background:#fff;border-radius:7px;padding:4px 8px;height:30px;box-sizing:border-box}
.brand .gsl img{height:20px;width:auto;display:block}
.brand .xil{height:15px;width:auto;display:block}
.brand .bt{font-size:15px;font-weight:700;letter-spacing:-.01em;color:#fff;padding-left:10px;border-left:1px solid rgba(255,255,255,.28);line-height:18px}
.proj select,.proj .proj-l:not(:empty){background-color:rgba(255,255,255,.1);border-color:rgba(255,255,255,.25);color:#fff}
.proj select option{color:#16202F;background:#fff}
.save{color:rgba(255,255,255,.7)}
.bar .btn.undo{background:transparent;border-color:rgba(255,255,255,.32);color:#fff}
.bar .btn.undo:hover{background:rgba(255,255,255,.1)}
.bar .btn.undo:disabled{opacity:.45}
.bar :focus-visible{outline-color:var(--xi-sky)}
@media (min-width:641px){
  .tabs a{color:rgba(255,255,255,.78)} .tabs a:hover{background:rgba(255,255,255,.1);color:#fff}
  .tabs a[aria-current="page"]{background:#fff;color:var(--xi-deep)}
  .tabs a[aria-current="page"] .badge{background:var(--xi-deep);color:#fff}
}
@media (max-width:640px){
  .brand .gsl,.brand .bt{display:none} .brand .xil{height:17px}
  .tabs a[aria-current="page"]{background:var(--accent-soft);color:var(--accent-ink)}
  .tabs a[aria-current="page"]::before{content:"";position:absolute;top:-4px;left:28%;right:28%;height:3px;border-radius:0 0 3px 3px;background:var(--xi-sky)}
}
/* 배치도 색(유상 개수): 자이 헤리티지 블루 → 딥블루 */
.cell.p1{background:linear-gradient(rgba(0,133,173,.14),rgba(0,133,173,.14)) var(--surface);color:var(--ink)}
.cell.p2{background:linear-gradient(rgba(0,133,173,.36),rgba(0,133,173,.36)) var(--surface);color:var(--ink)}
.cell.p3{background:#0085AD;color:#fff}
.cell.p4{background:#122D43;color:#fff}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) .cell.p1{background:linear-gradient(rgba(75,186,230,.16),rgba(75,186,230,.16)) var(--surface)}:root:not([data-theme="light"]) .cell.p2{background:linear-gradient(rgba(75,186,230,.34),rgba(75,186,230,.34)) var(--surface)}:root:not([data-theme="light"]) .cell.p3{background:#2C88AE;color:#fff}:root:not([data-theme="light"]) .cell.p4{background:#4BBAE6;color:#06202E}}
:root[data-theme="dark"] .cell.p1{background:linear-gradient(rgba(75,186,230,.16),rgba(75,186,230,.16)) var(--surface)} :root[data-theme="dark"] .cell.p2{background:linear-gradient(rgba(75,186,230,.34),rgba(75,186,230,.34)) var(--surface)} :root[data-theme="dark"] .cell.p3{background:#2C88AE;color:#fff} :root[data-theme="dark"] .cell.p4{background:#4BBAE6;color:#06202E}
.welcome{text-align:center;padding:30px 20px 24px}
.wl-logos{display:inline-flex;align-items:center;gap:16px;background:#fff;border-radius:14px;padding:14px 20px;box-shadow:var(--shadow);margin-bottom:18px}
.wl-logos img{display:block;height:34px;width:auto} .wl-logos .wl-xi{height:26px}
.wl-logos i{width:1px;height:30px;background:#D3DAE4}
.welcome h2{font-size:22px;margin:0 0 6px}
.wl-steps{list-style:none;padding:0;margin:18px auto;max-width:440px;text-align:left;display:flex;flex-direction:column;gap:10px;counter-reset:s}
.wl-steps li{counter-increment:s;display:grid;grid-template-columns:28px 1fr;gap:2px 10px;font-size:14px;color:var(--ink-2)}
.wl-steps li::before{content:counter(s);grid-row:span 2;width:26px;height:26px;border-radius:50%;background:var(--xi-deep);color:#fff;display:grid;place-items:center;font-weight:700;font-size:13px}
.wl-steps b{color:var(--ink)}
.wl-steps a{color:var(--accent-ink);font-weight:600}
.a2hs{text-align:left;max-width:520px;margin:20px auto 0;scroll-margin-top:84px}
.a2hs>h3{font-size:16px;margin:0 0 4px} .a2hs>p{margin:0 0 10px;font-size:13px;color:var(--ink-2)}
.a2hs details{border:1px solid var(--line);border-radius:12px;background:var(--surface);margin-top:8px;overflow:hidden}
.a2hs summary{cursor:pointer;padding:12px 14px;font-weight:700;font-size:15px;list-style:none;display:flex;align-items:center;gap:8px}
.a2hs summary::-webkit-details-marker{display:none}
.a2hs summary::after{content:'';margin-left:auto;width:8px;height:8px;border-right:2px solid var(--ink-3);border-bottom:2px solid var(--ink-3);transform:rotate(45deg);transition:transform .15s}
.a2hs details[open] summary::after{transform:rotate(-135deg)}
.a2hs summary small{font-weight:400;color:var(--ink-3);font-size:12px}
.a2hs .now{font-size:11px;font-weight:700;background:var(--accent);color:var(--on-accent);border-radius:6px;padding:2px 6px}
.a2hs ol{margin:0;padding:0 14px 4px 34px;font-size:14px;line-height:1.6;color:var(--ink-2)} .a2hs ol li{margin:0 0 6px}
.a2hs b{color:var(--ink)} .a2hs kbd{font:inherit;font-weight:700;color:var(--ink);background:var(--surface-2);border:1px solid var(--line);border-radius:6px;padding:0 5px;white-space:nowrap}
.a2hs .note{margin:4px 14px 12px;padding:8px 10px;border-radius:8px;background:var(--surface-2);font-size:13px;line-height:1.55;color:var(--ink-2)}
.a2hs .note.warn{background:var(--danger-soft);color:var(--ink)}
.a2hs .a2hs-go{display:none;margin:2px 14px 12px} .a2hs-can .a2hs .a2hs-go{display:inline-flex}
.a2hs .addr{font-family:var(--mono);font-size:12px;word-break:break-all;color:var(--ink)}
.welcome .a2hs{margin-top:22px;padding-top:18px;border-top:1px solid var(--line)}
.panel-b .a2hs{margin:4px 0 0;max-width:none}
#installTip{position:fixed;z-index:20;left:12px;right:12px;bottom:calc(84px + env(safe-area-inset-bottom,0px));background:var(--xi-deep);color:#fff;border-radius:12px;padding:12px 14px;display:flex;gap:10px;align-items:center;box-shadow:0 10px 30px rgba(0,0,0,.25);font-size:14px;line-height:1.45}
#installTip p{margin:0;flex:1}
#installTip button{flex:0 0 auto;border:0;border-radius:8px;padding:8px 12px;font-weight:700;cursor:pointer}
#installTip .go{background:var(--xi-sky);color:var(--xi-deep)} #installTip .x{background:transparent;color:rgba(255,255,255,.8);padding:8px}
@media (min-width:641px){ #installTip{left:auto;right:20px;bottom:20px;max-width:420px} }
</style>
"""
src = src.replace('</style>\n', '</style>\n' + brand_css, 1)
local = open(os.path.join(ROOT, 'local.js'), encoding='utf-8').read()
local = local.replace("/* 독립 실행용 저장소: 이 브라우저(localStorage)에 저장하고, 파일은 일반 다운로드로 내보낸다. */",
                      "/* 설치형 웹앱 저장소: 이 기기의 브라우저에 저장 (다른 사람·다른 기기와 공유되지 않음) */")
extra = """
/* 설치형 웹앱 전용: PDF 도구(같은 폴더), 저장 공간 보호, 오프라인, 버전, 첫 화면, 설치 안내 */
window.__pdfLib = async () => {
  if (!window.pdfjsLib) { const m = await import(new URL('pdf.min.mjs', location.href).href); m.GlobalWorkerOptions.workerSrc = new URL('pdf.worker.min.mjs', location.href).href; window.pdfjsLib = m; }
  return window.pdfjsLib;
};
window.__demoFiles = __DEMO__;   // 예시 파일(시연용 가상 단지) — 관리 화면·첫 화면의 '예시' 버튼
window.__maskDefault = true;   // 폰 분실 대비: 엑셀을 가져올 때 계약자명 가리기를 기본으로 (가져오기 화면에서 끌 수 있음)
try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist().then(v => { if (window.__localInfo) window.__localInfo.persisted = v; }); } catch (e) {}
if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost')) window.addEventListener('load', () => { navigator.serviceWorker.register('sw.js').catch(() => {}); });
(() => {
  const V = '__VERSION__', B = '__BUILT__';
  if (window.__localInfo) window.__localInfo.about = `앱 버전 ${V} (${B}) · 현장 업무 보조용 개인 제작 도구이며, 회사 공식 시스템이 아닙니다.`;
  try { const pv = localStorage.getItem('aptopt-ver'); if (pv && pv !== V) window.__startupNote = `새 버전(${V})으로 업데이트되었습니다. 저장된 데이터는 그대로입니다.`; localStorage.setItem('aptopt-ver', V); } catch (e) {}
  // 홈 화면에 추가하는 방법 (첫 화면·관리). 기종(UA)에 맞는 칸을 펼쳐 두고, 이미 아이콘으로 열었으면 안 보인다
  const isApp = () => matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
  window.__a2hsDeferred = null;
  window.addEventListener('beforeinstallprompt', e => { e.preventDefault(); window.__a2hsDeferred = e; document.documentElement.classList.add('a2hs-can'); });
  window.addEventListener('appinstalled', () => { window.__a2hsDeferred = null; document.documentElement.classList.remove('a2hs-can'); });
  document.addEventListener('click', async e => {
    const j = e.target.closest && e.target.closest('[data-a2hs-jump]');
    if (j) { e.preventDefault(); const g = document.getElementById('a2hs'); if (g) g.scrollIntoView({behavior: 'smooth', block: 'start'}); return; }
    const b = e.target.closest && e.target.closest('.a2hs-go'); if (!b) return;
    const d = window.__a2hsDeferred; if (!d) return;
    window.__a2hsDeferred = null; document.documentElement.classList.remove('a2hs-can');
    try { d.prompt(); await d.userChoice; } catch (err) {}
  });
  window.__a2hsHTML = (opt = {}) => {
    if (isApp()) return '';
    const ua = navigator.userAgent, ios = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
    const sam = /SamsungBrowser/i.test(ua), and = /Android/i.test(ua);
    const pick = ios ? 'ios' : sam ? 'sam' : and ? 'gc' : '';
    const op = k => (opt.closed || pick !== k) ? '' : ' open', now = k => pick === k ? ' <span class="now">지금 쓰는 기기</span>' : '';
    const addr = location.origin + location.pathname.replace(/index[.]html$/, '');
    return `<div class="a2hs" id="a2hs"><h3>홈 화면에 추가하는 방법</h3>
    <p>한 번만 하면 됩니다. 추가하면 아이콘(「옵션관리」)으로 바로 열리고, 인터넷이 안 되는 곳에서도 열립니다. <b>먼저 홈 화면에 추가하고, 아이콘으로 연 다음 엑셀을 가져오세요.</b></p>
    <details${op('gc')}><summary>갤럭시 · 크롬${now('gc')}</summary><ol>
      <li><b>크롬</b>으로 이 주소를 엽니다. 카톡에서 눌렀다면 자동으로 브라우저로 넘어갑니다(안 넘어가면 카톡 화면 오른쪽 위 <kbd>⋮</kbd> → 「다른 브라우저로 열기」).</li>
      <li>화면 아래에 「앱으로 설치하면…」 안내가 뜨면 <kbd>설치</kbd>를 누르고, 다시 <kbd>설치</kbd>를 누르면 끝입니다.</li>
      <li>안내가 안 뜨면 주소창 오른쪽 <kbd>⋮</kbd>(점 세 개) → 「<b>홈 화면에 추가</b>」(또는 「앱 설치」)를 누릅니다.</li>
      <li>「설치」와 「바로가기 만들기」 중에 고르라고 하면 <kbd>설치</kbd>를 고릅니다. 이어서 <kbd>설치</kbd>(또는 <kbd>추가</kbd>)를 누릅니다.</li>
      <li>홈 화면에 「옵션관리」 아이콘이 생깁니다. 홈 화면에 안 보이면 화면을 위로 쓸어 올린 앱스 화면에서 찾아 길게 눌러 홈 화면으로 옮기세요.</li>
    </ol><button class="btn pri a2hs-go" type="button">지금 바로 설치</button>
    <p class="note">크롬에서 쓰던 자료는 아이콘 앱에도 그대로 보입니다(같은 저장 공간).</p></details>
    <details${op('sam')}><summary>갤럭시 · 삼성 인터넷${now('sam')}</summary><ol>
      <li><b>삼성 인터넷</b>으로 이 주소를 엽니다.</li>
      <li>주소창 오른쪽에 설치 아이콘(아래 화살표 모양)이 보이면 누르고 <kbd>설치</kbd>를 누르면 끝입니다.</li>
      <li>아이콘이 없으면 화면 아래 오른쪽 <kbd>≡</kbd>(줄 세 개) → 「<b>현재 페이지 추가</b>」(또는 「페이지 추가」) → 「<b>홈 화면</b>」을 고릅니다.</li>
      <li>이름이 「옵션관리」인지 보고 <kbd>추가</kbd>를 누릅니다.</li>
      <li>홈 화면에 「옵션관리」 아이콘이 생깁니다. 안 보이면 앱스 화면에서 찾아 홈 화면으로 옮기세요.</li>
    </ol><button class="btn pri a2hs-go" type="button">지금 바로 설치</button>
    <p class="note">크롬과 삼성 인터넷은 자료를 따로 저장합니다. 한쪽 브라우저로 정해서 쓰세요(설치는 그 브라우저에서).</p></details>
    <details${op('ios')}><summary>아이폰 · 사파리${now('ios')}</summary><ol>
      <li><b>사파리</b>(파란 나침반 아이콘)로 이 주소를 엽니다. 카톡에서 눌렀다면 자동으로 사파리로 넘어갑니다(안 넘어가면 카톡 화면 오른쪽 아래 <kbd>⋯</kbd> 또는 공유 버튼 → 「Safari로 열기」).</li>
      <li>화면 아래의 <b>공유 버튼</b> <kbd>□↑</kbd>(네모에 위쪽 화살표)을 누릅니다. 아이패드는 화면 위 오른쪽에 있습니다.<br>
        공유 버튼이 안 보이면(최신 iOS) 주소창 옆 <kbd>⋯</kbd>을 누른 다음 「공유」를 누릅니다. 화면을 조금 위로 올리면 아래 막대가 다시 나타납니다.</li>
      <li>열린 목록을 위로 올려 「<b>홈 화면에 추가</b>」(□+ 모양)를 누릅니다. 안 보이면 맨 아래 「동작 편집…」에서 「홈 화면에 추가」 옆 <kbd>+</kbd>를 눌러 꺼내 둡니다.</li>
      <li>이름이 「옵션관리」인지 보고, 「웹 앱으로 열기」가 보이면 켜진 채로 두고, 오른쪽 위 <kbd>추가</kbd>를 누릅니다.</li>
      <li>홈 화면의 「옵션관리」 아이콘을 눌러 엽니다. 위쪽 주소창이 없으면 제대로 된 것입니다.</li>
    </ol>
    <p class="note warn"><b>아이폰은 꼭 아이콘으로 연 다음 엑셀을 가져오세요.</b> 아이폰에서는 사파리와 아이콘 앱이 자료를 따로 저장합니다. 사파리에서 넣은 자료는 아이콘 앱에 보이지 않습니다. 이미 사파리에서 넣었다면 사파리에서 「관리 → 백업 파일 저장」을 하고, 아이콘 앱의 「관리 → 파일 선택」에서 그 백업 파일을 고르면 그대로 옮겨집니다.</p>
    <p class="note">크롬·네이버 앱 등 다른 브라우저에서는 메뉴가 다르거나 안 될 수 있습니다. 사파리를 쓰세요.</p></details>
    <details><summary>안 될 때 · 알아 두기</summary><ol>
      <li>메뉴에 「홈 화면에 추가」가 없으면 카톡·네이버·밴드 같은 앱 <b>안의 화면</b>일 가능성이 큽니다. 위쪽에 앱 이름이 보이면 크롬(갤럭시)·사파리(아이폰)로 다시 여세요. 주소: <span class="addr">${addr}</span></li>
      <li>「이미 설치됨」, 「열기」만 보이면 이미 추가된 것입니다. 홈 화면이나 앱스 화면에서 「옵션관리」를 찾으세요.</li>
      <li>업데이트는 따로 할 것이 없습니다. 인터넷이 될 때 열면 새 버전으로 바뀌고 알림이 뜹니다. 자료는 그대로입니다.</li>
      <li>아이콘을 지우면 자료가 지워질 수 있습니다(아이폰은 지워집니다). 지우기 전에 「관리 → 백업 파일 저장」을 하세요.</li>
      <li>폰을 바꾸면 자료가 따라오지 않습니다. 옛 폰에서 백업 파일을 저장해 새 폰으로 보낸 뒤, 새 폰에서 홈 화면에 추가하고 그 파일을 가져오세요.</li>
    </ol></details></div>`;
  };
  window.__welcomeHTML = () => `<div class="panel welcome"><div class="wl-logos"><img src="gs-logo.png" alt="GS건설"><i></i><img class="wl-xi" src="xi-navy.png" alt="Xi"></div>
    <h2>아파트 옵션 관리</h2><p class="muted" style="margin:0">세대별 유상옵션을 폰에서 바로 찾아보고 비교합니다.<br>데이터는 이 기기에만 저장됩니다.</p>
    <div class="row" style="justify-content:center;gap:8px;margin-top:16px"><a class="btn pri" href="#manage">엑셀 가져오러 가기</a><button class="btn" type="button" data-act="demo-load" data-v="1">예시 단지로 먼저 둘러보기</button></div>
    <ol class="wl-steps">${isApp() ? '' : `<li><b>홈 화면에 추가 (먼저)</b><span>아이콘으로 바로 열리고, 인터넷이 없어도 쓸 수 있습니다. <a href="#a2hs" data-a2hs-jump>갤럭시·아이폰 방법 보기 ↓</a></span></li>`}
    <li><b>엑셀 가져오기</b><span>관리 → 파일 선택에서 형별계약내역 엑셀(또는 백업 파일)을 고르세요.${isApp() ? '' : ' 아이폰은 아이콘으로 연 다음에 하세요.'}</span></li>
    <li><b>가끔 백업</b><span>관리 → 백업 파일 저장. 폰을 바꿔도 그대로 복원됩니다.</span></li></ol>
    ${window.__a2hsHTML()}
    <p class="faint" style="font-size:12px;margin:16px 0 0">현장 업무 보조용 개인 제작 도구 · 회사 공식 시스템이 아닙니다 · v${V}</p></div>`;
  // 카톡 안의 브라우저로 열리면 기본 브라우저(안드로이드 크롬 등·아이폰 사파리)로 넘긴다. 카톡 안에서는 자료가 카톡 쪽에 따로
  // 저장되고 홈 화면 설치도 안 되기 때문. 카카오톡의 kakaotalk://web/openExternal 주소를 쓰고, 안 넘어갔을 때를 위해 안내와 버튼을 띄운다
  if (/KAKAOTALK/i.test(navigator.userAgent)) {
    const ext = () => { location.href = 'kakaotalk://web/openExternal?url=' + encodeURIComponent(location.href); };
    window.addEventListener('load', () => setTimeout(ext, 300));
    setTimeout(() => {
      const k = document.createElement('div'); k.id = 'installTip'; k.setAttribute('role', 'status');
      k.innerHTML = '<p>카카오톡 안의 화면입니다. 여기서 넣은 자료는 카톡 안에만 저장되고 설치도 안 됩니다. 기본 브라우저에서 여세요.</p><button class="go" type="button">브라우저로 열기</button><button class="x" type="button" aria-label="닫기">✕</button>';
      document.body.appendChild(k);
      k.querySelector('.go').onclick = ext;
      k.querySelector('.x').onclick = () => k.remove();
    }, 1200);
    return;
  }
  // 홈 화면 설치 안내 (설치 전, 한 번 닫으면 다시 안 뜸)
  const standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
  let off = false; try { off = localStorage.getItem('aptopt-install-x') === '1'; } catch (e) {}
  if (standalone || off) return;
  let deferred = null, el = null;
  const hide = keep => { if (el) el.remove(); el = null; if (keep) try { localStorage.setItem('aptopt-install-x', '1'); } catch (e) {} };
  const show = (msg, canInstall) => {
    if (el) el.remove(); el = document.createElement('div'); el.id = 'installTip'; el.setAttribute('role', 'status');
    el.innerHTML = '<p></p>' + (canInstall ? '<button class="go" type="button">설치</button>' : '') + '<button class="x" type="button" aria-label="닫기">✕</button>';
    el.querySelector('p').textContent = msg; document.body.appendChild(el);
    el.querySelector('.x').onclick = () => hide(true);
    if (canInstall) el.querySelector('.go').onclick = async () => { if (!deferred) return; deferred.prompt(); try { await deferred.userChoice; } catch (e) {} deferred = null; hide(true); };
  };
  window.addEventListener('beforeinstallprompt', e => { e.preventDefault(); deferred = e; show('앱으로 설치하면 홈 화면 아이콘으로 바로 열리고, 인터넷이 없어도 쓸 수 있습니다.', true); });
  window.addEventListener('appinstalled', () => hide(true));
  const ua = navigator.userAgent, ios = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  if (ios) setTimeout(() => show(/CriOS|FxiOS|EdgiOS|KAKAOTALK|NAVER|Instagram/i.test(ua) ? '아이폰은 사파리에서 이 주소를 열어야 홈 화면에 추가할 수 있습니다.' : '아래 공유 버튼(□↑) → 「홈 화면에 추가」를 누르면 앱처럼 쓸 수 있습니다.', false), 1500);
  else if (/KAKAOTALK|NAVER|Instagram|; wv\\)/i.test(ua)) setTimeout(() => show('카톡 등 앱 안의 브라우저에서는 설치가 안 됩니다. 오른쪽 위 메뉴에서 「다른 브라우저로 열기」(크롬)를 누르세요.', false), 1500);
})();
""".replace('__VERSION__', VERSION).replace('__BUILT__', BUILT).replace('__DEMO__', DEMO_JS)
i = src.index('<script>\n(() => {')
body = src[:i] + '<script id="seed" type="application/json">{}</script>\n<script>\n' + local + extra + '</script>\n' + src[i:]
t = re.search(r'<title>.*?</title>\n', body).group(0); body = body.replace(t, '')
head = ('<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
        '<title>아파트 옵션 관리</title>\n'
        '<link rel="manifest" href="manifest.webmanifest">\n'
        '<link rel="icon" href="favicon.png">\n<link rel="apple-touch-icon" href="apple-touch-icon.png">\n'
        '<meta name="theme-color" content="#122D43">\n'
        '<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-capable" content="yes">\n'
        '<meta name="apple-mobile-web-app-title" content="옵션관리">\n<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
        '<meta name="format-detection" content="telephone=no">\n'
        '<style>body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>\n</head>\n<body>\n')
html = head + body + '\n</body>\n</html>\n'
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
for f in ('pdf.min.mjs', 'pdf.worker.min.mjs'): shutil.copy(os.path.join(PDFJS, f), os.path.join(OUT, f))
for url, nm in DEMO_FILES: shutil.copy(os.path.join(DEMO, nm), os.path.join(OUT, url))

json.dump({
    'name': '아파트 옵션 관리', 'short_name': '옵션관리', 'lang': 'ko', 'id': './',
    'description': '아파트 세대별 유상옵션 확인·비교 (데이터는 이 기기에만 저장)',
    'start_url': './', 'scope': './', 'display': 'standalone', 'orientation': 'any',
    'background_color': '#122D43', 'theme_color': '#122D43',
    'icons': [{'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
              {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
              {'src': 'icon-maskable.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}],
}, open(os.path.join(OUT, 'manifest.webmanifest'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

files = ['index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'icon-maskable.png', 'apple-touch-icon.png', 'favicon.png',
         'gs-logo.png', 'xi-white.png', 'xi-navy.png', 'pdf.min.mjs', 'pdf.worker.min.mjs'] + [u for u, _ in DEMO_FILES]
h = hashlib.sha256(b''.join(open(os.path.join(OUT, f), 'rb').read() for f in files)).hexdigest()[:10]
sw = f"""/* 오프라인용: 처음 열 때 파일을 저장해 두고, 인터넷이 없으면 저장본으로 연다.
   화면(index.html)은 인터넷이 되면 새 버전을 먼저 받는다. 신호가 약해 4초 안에 못 받으면 저장본으로 열고, 받던 새 버전은 다음에 열 때 쓴다.
   저장본은 앱 주소(폴더 자체·index.html)의 정상 응답으로만 바꾼다 — 없는 주소의 404 화면이 저장본을 덮어쓰지 않게. */
const CACHE = 'aptopt-{h}';
const ROOT = new URL('./', location.href).pathname;
const FILES = ['./', {', '.join(repr(f) for f in files)}];
self.addEventListener('install', e => {{ e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); }});
self.addEventListener('activate', e => {{ e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); }});
self.addEventListener('fetch', e => {{
  const r = e.request; if (r.method !== 'GET' || new URL(r.url).origin !== location.origin) return;
  if (r.mode === 'navigate') {{
    const path = new URL(r.url).pathname, app = path === ROOT || path === ROOT + 'index.html';
    const saved = () => caches.match('./').then(m => m || caches.match('index.html'));
    const net = fetch(r).then(res => {{ if (!app || !res.ok) return res; const cp = res.clone(); return caches.open(CACHE).then(c => c.put('./', cp)).then(() => res, () => res); }});
    e.waitUntil(net.catch(() => {{}}));
    if (!app) {{ e.respondWith(net.catch(() => saved().then(m => m || Response.error()))); return; }}
    e.respondWith(new Promise(done => {{
      let over = false; const fin = x => {{ if (!over) {{ over = true; done(x); }} }};
      const t = setTimeout(() => saved().then(m => {{ if (m) fin(m); }}), 4000);
      net.then(res => {{ clearTimeout(t); if (res.ok) fin(res); else saved().then(m => fin(m || res)); }},
               () => {{ clearTimeout(t); saved().then(m => fin(m || Response.error())); }});
    }}));
    return;
  }}
  e.respondWith(caches.match(r, {{ignoreSearch: true}}).then(m => m || fetch(r)));
}});
"""
open(os.path.join(OUT, 'sw.js'), 'w', encoding='utf-8').write(sw)
for f in sorted(os.listdir(OUT)): print(f'{f:24s} {os.path.getsize(os.path.join(OUT, f)):>9,d}')
