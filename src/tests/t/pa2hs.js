// 첫 화면 「홈 화면에 추가하는 방법」 시험: 기종(UA)에 맞는 칸이 펼쳐지는지, 폰에서 가로로 넘치지 않는지,
// 아이콘으로 연 앱에서는 안 보이는지, 설치 가능 신호가 오면 「지금 바로 설치」가 보이고 눌리는지, 관리 화면에도 접힌 채 있는지. "bad": []이면 통과
// 먼저 python pwa/build_pwa.py, 그리고 src/에서 python -m http.server 8099 --bind 127.0.0.1
const { chromium, devices } = require('playwright');
const URL0 = 'http://localhost:8099/pwa/upload/', sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch(), R = {bad: []}, bad = m => R.bad.push(m);
  const SAM = 'Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/25.0 Chrome/121.0 Mobile Safari/537.36';
  const cases = [['iphone', devices['iPhone 13'], [0, 0, 1, 0]], ['chrome', devices['Pixel 7'], [1, 0, 0, 0]],
    ['samsung', {...devices['Pixel 7'], userAgent: SAM}, [0, 1, 0, 0]], ['pc', {viewport: {width: 1280, height: 900}}, [0, 0, 0, 0]]];
  for (const [lab, dev, want] of cases) {
    const ctx = await b.newContext(dev), p = await ctx.newPage(), errs = [];
    p.on('pageerror', e => errs.push(e.message));
    await p.goto(URL0); await sleep(1500);
    const g = await p.evaluate(() => { const a = document.getElementById('a2hs'); return a && {open: [...a.querySelectorAll('details')].map(d => d.open ? 1 : 0), over: document.documentElement.scrollWidth - innerWidth, text: a.textContent, first: document.querySelector('.wl-steps li b').textContent}; });
    if (!g) { bad(lab + ': 안내 없음'); await ctx.close(); continue; }
    if (g.open.join() !== want.join()) bad(lab + ': 펼친 칸 ' + g.open.join() + ' (기대 ' + want.join() + ')');
    if (g.over > 0) bad(lab + ': 가로 넘침 ' + g.over);
    for (const w of ['갤럭시 · 크롬', '갤럭시 · 삼성 인터넷', '아이폰 · 사파리', '홈 화면에 추가', '현재 페이지 추가', '공유', '따로 저장']) if (!g.text.includes(w)) bad(lab + ': 글자 없음 ' + w);
    if (!g.first.includes('홈 화면에 추가')) bad(lab + ': 첫 단계가 홈 화면 추가가 아님');
    await p.evaluate(() => document.getElementById('installTip')?.remove());
    await p.click('[data-a2hs-jump]'); await sleep(800);
    const j = await p.evaluate(() => ({hash: location.hash, top: document.getElementById('a2hs').getBoundingClientRect().top, end: scrollY + innerHeight >= document.documentElement.scrollHeight - 2}));
    if (j.hash) bad(lab + ': 방법 보기가 주소를 바꿈 ' + j.hash);
    if (j.top < 40 || (j.top > 140 && !j.end)) bad(lab + ': 방법 보기 스크롤 위치 ' + Math.round(j.top));
    if (lab === 'chrome') {
      if (await p.isVisible('.a2hs-go')) bad('설치 신호 전에 설치 버튼이 보임');
      await p.evaluate(() => { window.__pr = 0; const e = new Event('beforeinstallprompt'); e.prompt = () => { window.__pr++; }; e.userChoice = Promise.resolve({outcome: 'accepted'}); window.dispatchEvent(e); });
      await sleep(200); await p.evaluate(() => document.getElementById('installTip')?.remove());
      if (!(await p.isVisible('.a2hs details[open] .a2hs-go'))) bad('설치 버튼이 안 보임');
      else { await p.click('.a2hs details[open] .a2hs-go'); await sleep(200); if (await p.evaluate(() => window.__pr) !== 1) bad('설치 창이 안 뜸'); if (await p.isVisible('.a2hs-go')) bad('설치 뒤에도 버튼이 남음'); }
      await p.click('.welcome [data-act="demo-load"]'); await sleep(2500); await p.click('[data-act="imp-commit"]'); await sleep(1500);
      await p.goto(URL0 + '#manage'); await sleep(1500);
      const m = await p.evaluate(() => { const a = document.getElementById('a2hs'); return a && [...a.querySelectorAll('details')].map(d => d.open ? 1 : 0).join(); });
      if (m !== '0,0,0,0') bad('관리 화면 안내 ' + m);
    }
    if (errs.length) bad(lab + ': ' + errs.join(' / '));
    await ctx.close();
  }
  const ctx = await b.newContext(devices['iPhone 13']); await ctx.addInitScript(() => Object.defineProperty(navigator, 'standalone', {get: () => true}));
  const p = await ctx.newPage(); await p.goto(URL0); await sleep(1500);
  const s = await p.evaluate(() => ({has: !!document.getElementById('a2hs'), n: document.querySelectorAll('.wl-steps li').length}));
  if (s.has || s.n !== 2) bad('아이콘 앱에서 안내가 보임 ' + JSON.stringify(s));
  console.log(JSON.stringify(R, null, 1)); await b.close();
})();
