// Fast pipeline step 3: render places with N parallel headless browsers (SwiftShader WebGL, CPU only).
//   node run.cjs --places ST,KT,BR,PK --out <frames dir> [--workers 4] [--only f0-f1] [--every N] [--cfg '{"sun":1}']
// Each browser loads one place once, then renders contiguous frame ranges; PNGs are encoded in the page
// (in-page PNG = 40 ms/frame for 4 browsers at 1080x1920; raw-pixel transfer was 480 ms/frame).
const {chromium} = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const A = {}; process.argv.slice(2).forEach((v, i, a) => { if (v.startsWith('--')) A[v.slice(2)] = a[i + 1]; });
const DATA = path.join('/home/user/softgb_private/fast', process.env.EP || 'ep02');
const THREE_DIR = A.three || '/home/user/fastr/three';
const OUT = path.resolve(A.out); fs.mkdirSync(OUT, {recursive: true});
const NW = +(A.workers || 4), EVERY = +(A.every || 1);
const places = (A.places || 'ST,KT,BR,PK').split(',');
const PRESET = A.preset ? JSON.parse(fs.readFileSync(A.preset)) : {};
const cfgFor = P => A.cfg || JSON.stringify(PRESET[P] || {});
const LIST = A.list ? new Set(A.list.split(',').map(Number)) : null;
const [o0, o1] = A.only ? A.only.split('-').map(Number) : [1, 1e9];
const HERE = __dirname;
const srv = http.createServer((q, s) => {
  const u = new URL(q.url, 'http://x');
  if (u.pathname === '/frame') {
    const chunks = []; q.on('data', d => chunks.push(d));
    q.on('end', () => { fs.writeFileSync(path.join(OUT, 'f_' + String(u.searchParams.get('f')).padStart(4, '0') + '.png'), Buffer.concat(chunks)); s.end('ok'); });
    return;
  }
  let f = null;
  if (u.pathname === '/player.html') f = path.join(HERE, 'player.html');
  else if (u.pathname.startsWith('/three/')) f = path.join(THREE_DIR, u.pathname.slice(7));
  else if (u.pathname.startsWith('/data/')) f = path.join(DATA, decodeURIComponent(u.pathname.slice(6)));
  else if (u.pathname.startsWith('/fs/')) { const p = decodeURIComponent(u.pathname.slice(3)); if (p.startsWith('/home/user/softgb_private/')) f = p; }
  if (!f) { s.writeHead(404); s.end(); return; }
  fs.readFile(f, (e, d) => { if (e) { s.writeHead(404); s.end(); return; }
    s.writeHead(200, {'Content-Type': f.endsWith('.js') ? 'text/javascript' : f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : 'application/octet-stream'}); s.end(d); });
});
(async () => {
  await new Promise(r => srv.listen(0, r)); const port = srv.address().port;
  const t0 = Date.now();
  // jobs: each place split into NW contiguous ranges of the frames still missing
  const jobs = [];
  for (const P of places) {
    const meta = JSON.parse(fs.readFileSync(path.join(DATA, P, 'meta.json')));
    const todo = meta.frames.filter((f, i) => f >= o0 && f <= o1 && i % EVERY === 0 && (!LIST || LIST.has(f)) && !fs.existsSync(path.join(OUT, 'f_' + String(f).padStart(4, '0') + '.png')));
    const n = Math.min(NW, Math.max(1, Math.ceil(todo.length / 20)));
    for (let k = 0; k < n; k++) { const part = todo.slice(Math.floor(k * todo.length / n), Math.floor((k + 1) * todo.length / n)); if (part.length) jobs.push({P, frames: part}); }
  }
  const total = jobs.reduce((a, j) => a + j.frames.length, 0);
  console.log('JOBS', jobs.length, 'frames', total);
  let done = 0;
  const LAUNCH = {args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-sandbox']};
  const browsers = [];
  const worker = async (wi) => {
    const browser = await chromium.launch(LAUNCH); browsers.push(browser);   // one GPU process (SwiftShader) per worker
    let page = null, cur = null;
    while (jobs.length) {
      const j = jobs.shift();
      if (cur !== j.P) {
        if (page) await page.context().close();
        const ctx = await browser.newContext({viewport: {width: 64, height: 64}}); page = await ctx.newPage();
        page.on('console', m => { if (m.type() === 'error') console.log('PAGE', wi, m.text()); });
        page.on('pageerror', e => console.log('PAGEERR', wi, e.message));
        const tl = Date.now();
        await page.goto(`http://localhost:${port}/player.html?place=${j.P}&cfg=${encodeURIComponent(cfgFor(j.P))}${A.w ? '&w=' + A.w + '&h=' + A.h : ''}`);
        await page.waitForFunction('window.READY', null, {timeout: 300000});
        console.log('LOAD', wi, j.P, Date.now() - tl, 'ms', JSON.stringify(await page.evaluate('window.INFO')));
        cur = j.P;
      }
      for (const f of j.frames) { await page.evaluate(`render(${f})`); done++; }
      if (A.tim) console.log('TIM', JSON.stringify(await page.evaluate('(()=>{const t=window.TIM;const o={};for(const k of ["set","draw","enc","send"])o[k]=Math.round(t[k]/t.n);return o})()')));
      console.log('PROGRESS', done, '/', total, ((Date.now() - t0) / 1000).toFixed(0) + 's');
    }
    if (page) await page.context().close();
  };
  await Promise.all([...Array(NW)].map((_, i) => worker(i)));
  for (const b of browsers) await b.close(); srv.close();
  const dt = (Date.now() - t0) / 1000;
  console.log('RENDERED', total, 'frames in', dt.toFixed(1), 's =', (1000 * dt / Math.max(total, 1)).toFixed(0), 'ms/frame');
})();
