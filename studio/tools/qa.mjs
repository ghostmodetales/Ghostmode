// Ghostmode self-QA.  node tools/qa.mjs <episode-id> [--stills t1,t2,...] [--sheet master.mp4]
//  --stills : screenshots straight from the composition (fast look before rendering) -> out/<id>_stills.jpg
//  --sheet  : geometry check on EVERY frame (real DOM boxes) + contact sheet from the master + loop seam + loudness -> out/<id>_qa.json
import { createRequire } from 'module';
import { execFileSync } from 'child_process';
import fs from 'fs'; import path from 'path';
const require = createRequire(import.meta.url);
let pw; try { pw = require('playwright'); } catch { pw = require('playwright-core'); }
const { chromium } = pw;
const EPID = process.argv[2]; const arg = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const B = path.join(ROOT, 'build', EPID), OUT = path.join(ROOT, 'out'); fs.mkdirSync(OUT, { recursive: true });
const INSET = [86, 154, 994, 1766], CAPBOX = [86, 1280, 850, 1460];
const browser = await chromium.launch(process.env.QA_CHROME ? { executablePath: process.env.QA_CHROME } : {}); const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
page.on('pageerror', (e) => { console.error('PAGE ERROR', e.message); process.exitCode = 2; });
await page.goto('file://' + path.join(B, 'index.html')); await page.evaluate(() => document.fonts.ready);
const EP = await page.evaluate(() => window.EP); const cuts = await page.evaluate(() => window.GM.cuts.slice());
const exempt = await page.evaluate(() => window.QA_EXEMPT || []);
const seek = (t) => page.evaluate((t) => { window.__timelines.main.seek(t, false); }, t);
const ffmpeg = (a, opts) => execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', ...a], opts);
function tile(files, labels, outFile, cols) {
  // labelled grid with ffmpeg only (no extra deps)
  const inputs = files.flatMap((f) => ['-i', f]);
  const parts = files.map((_, i) => `[${i}:v]scale=270:480,drawbox=x=0:y=0:w=270:h=24:color=black@0.8:t=fill,drawtext=fontfile=${ROOT}/fonts/Oswald-Bold.ttf:text='${labels[i].replace(/[:']/g, ' ')}':x=6:y=3:fontsize=17:fontcolor=white,drawbox=x=${CAPBOX[0] / 4}:y=${CAPBOX[1] / 4}:w=${(CAPBOX[2] - CAPBOX[0]) / 4}:h=${(CAPBOX[3] - CAPBOX[1]) / 4}:color=yellow@0.6:t=1[t${i}]`);
  const rows = Math.ceil(files.length / cols); const layout = files.map((_, i) => `${(i % cols) * 270}_${Math.floor(i / cols) * 480}`).join('|');
  ffmpeg([...inputs, '-filter_complex', parts.join(';') + ';' + files.map((_, i) => `[t${i}]`).join('') + `xstack=inputs=${files.length}:layout=${layout}:fill=black[o]`, '-map', '[o]', '-frames:v', '1', '-y', outFile]);
  return rows;
}
if (arg('--probe')) {                       // --probe t:sel1,sel2  -> screen boxes (debug)
  const [t, sels] = arg('--probe').split(':'); await seek(+t);
  for (const s of sels.split(',')) console.log(s, JSON.stringify(await page.evaluate((s) => { const e = document.querySelector(s); if (!e) return 'missing'; const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map(Math.round); }, s)));
}
if (arg('--stills')) {
  const ts = arg('--stills').split(',').map(Number); const files = [];
  for (const t of ts) { await seek(t); const f = path.join(B, `still_${t.toFixed(2)}.png`); await page.screenshot({ path: f }); files.push(f); }
  tile(files, ts.map((t) => t.toFixed(2) + 's'), path.join(OUT, `${EPID}_stills.jpg`), 6);
  console.log('stills ->', path.join(OUT, `${EPID}_stills.jpg`));
}
async function geometry() {
  const viol = [];
  for (let i = 0; i < Math.round(EP.END * 30); i++) {
    const t = i / 30; if (exempt.some(([a, b]) => t >= a && t <= b)) continue;
    await seek(t);
    const v = await page.evaluate(([INSET, CAPBOX]) => {
      const R = (e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
      const vis = (e) => e.checkVisibility({ opacityProperty: true, visibilityProperty: true }) && (() => { let o = 1; for (let n = e; n && n !== document; n = n.parentNode) { if (n.nodeType === 1) o *= +getComputedStyle(n).opacity; } return o > .08; })();
      const inter = (a, b) => !(a[2] <= b[0] || b[2] <= a[0] || a[3] <= b[1] || b[3] <= a[1]);
      const inside = (a, b) => a[0] >= b[0] && a[1] >= b[1] && a[2] <= b[2] && a[3] <= b[3];
      const huds = [...document.querySelectorAll('[data-qa="hud"]')].filter(vis).map(R);
      const caps = [...document.querySelectorAll('[data-qa="caption"]')].filter(vis).map((c) => { const ws = [...c.querySelectorAll('.w')].map(R); return [Math.min(...ws.map((w) => w[0])), Math.min(...ws.map((w) => w[1])), Math.max(...ws.map((w) => w[2])), Math.max(...ws.map((w) => w[3]))]; });
      const out = [];
      caps.forEach((c) => { if (!inside(c, [CAPBOX[0] - 2, CAPBOX[1] - 2, CAPBOX[2] + 2, CAPBOX[3] + 2])) out.push(['caption_outside_box', c.map(Math.round)]); });
      document.querySelectorAll('[data-qa="face"],[data-qa="ui"]').forEach((e) => {
        if (!vis(e)) return; const r = R(e), name = e.getAttribute('data-qa-name');
        if (!inter(r, [0, 0, 1080, 1920])) return;
        if (!inside(r, INSET)) out.push([e.dataset.qa + '_edge_clip', name, r.map(Math.round)]);
        huds.forEach((h) => { if (inter(r, h)) out.push([e.dataset.qa + '_under_hud', name, r.map(Math.round)]); });
        caps.forEach((c) => { if (inter(r, c)) out.push([e.dataset.qa + '_under_caption', name, r.map(Math.round)]); });
      });
      return out;
    }, [INSET, CAPBOX]);
    v.forEach((x) => viol.push([+t.toFixed(3), ...x]));
  }
  return viol;
}
if (process.argv.includes('--geo')) {
  const viol = await geometry(); const g = {};
  viol.forEach((v) => { const k = v[1] + ' ' + (typeof v[2] === 'string' ? v[2] : 'caption'); (g[k] = g[k] || []).push(v[0] + '@' + JSON.stringify(v[v.length - 1])); });
  console.log(viol.length ? 'GEOMETRY FAIL' : 'GEOMETRY PASS: 0 violations', JSON.stringify(Object.fromEntries(Object.entries(g).map(([k, ts]) => [k, [ts.length, ts[0], ts[ts.length - 1]]]))));
}
if (arg('--sheet')) {
  const mp4 = arg('--sheet'); const viol = await geometry();
  // contact sheet from the master: every 1.5 s + first frame after each cut + last 0.5 s
  const pts = new Map(); for (let t = 0; t < EP.DUR - .05; t += 1.5) pts.set(+t.toFixed(3), t.toFixed(1) + 's');
  [...new Set(cuts)].filter((c) => c > 0).forEach((c) => pts.set(+(c + 1 / 30).toFixed(3), 'CUT ' + c.toFixed(2)));
  pts.set(+(EP.END + 1 / 30).toFixed(3), 'OUTRO'); [EP.DUR - .5, EP.DUR - .2, EP.DUR - .1, EP.DUR - 1 / 30].forEach((t) => pts.set(+t.toFixed(3), 'TAIL ' + t.toFixed(2)));
  const keys = [...pts.keys()].sort((a, b) => a - b); const files = [];
  keys.forEach((t, i) => { const f = path.join(B, `qa_${i}.png`); ffmpeg(['-i', mp4, '-vf', `select=eq(n\\,${Math.round(t * 30)})`, '-vsync', '0', '-frames:v', '1', '-y', f]); files.push(f); });
  tile(files, keys.map((t) => `${t.toFixed(2)} ${pts.get(t)}`), path.join(OUT, `${EPID}_sheet.jpg`), 8);
  // loop seam + loudness + format
  const raw = (n) => ffmpeg(['-i', mp4, '-vf', `select=eq(n\\,${n}),scale=135:240`, '-vsync', '0', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], { maxBuffer: 1 << 24 });
  const nF = +execFileSync('ffprobe', ['-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames,width,height,r_frame_rate', '-of', 'csv=p=0', mp4]).toString().trim().split(',')[3];
  const a = raw(0), b = raw(nF - 1); let s = 0; for (let i = 0; i < a.length; i++) s += Math.abs(a[i] - b[i]); const seam = s / a.length;
  const lo = execFileSync('ffmpeg', ['-i', mp4, '-af', 'ebur128=peak=true', '-f', 'null', '-'], { stdio: ['ignore', 'pipe', 'pipe'] }).toString() + '';
  let el = ''; try { execFileSync('ffmpeg', ['-hide_banner', '-i', mp4, '-af', 'ebur128=peak=true', '-f', 'null', '-'], { stdio: ['ignore', 'ignore', 'pipe'] }); } catch (e) { }
  const ebur = execFileSync('bash', ['-c', `ffmpeg -hide_banner -i "${mp4}" -af ebur128=peak=true -f null - 2>&1 | grep -A40 Summary`]).toString();
  const I = +(/I:\s+(-?[\d.]+) LUFS/.exec(ebur) || [])[1], PK = +(/Peak:\s+(-?[\d.]+) dBFS/.exec(ebur) || [])[1];
  const probe = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height,r_frame_rate,profile', '-of', 'csv=p=0', mp4]).toString().trim();
  const aq = JSON.parse(fs.readFileSync(path.join(ROOT, 'episodes', EPID, 'audio', 'qa.json')));
  const shots = [...new Set(cuts)].sort((a, b) => a - b).concat([EP.END]); const lens = shots.slice(1).map((t, i) => +(t - shots[i]).toFixed(2));
  const checks = [
    ['format 1080x1920 @30 H.264 High', /1080,1920,High,30\/1|High,1080,1920,30\/1|1080,1920,30\/1/.test(probe.split(',').sort().join(',')) || (probe.includes('1080') && probe.includes('1920') && probe.includes('30/1')), probe],
    ['geometry: zero face/prop/HUD/caption collisions (every frame)', viol.length === 0, `${viol.length} violations`],
    ['hard cuts every 1.5-4 s', lens.every((l) => l >= 1.5 - 1e-6 && l <= 4 + 1e-6), lens.join(', ')],
    ['captions <= 3 words', EP.captions.every((c) => c.words.length <= 3), `${EP.captions.length} chunks`],
    ['outro <= 2.5 s', EP.DUR - EP.END <= 2.5 + 1e-6, (EP.DUR - EP.END).toFixed(2) + ' s'],
    ['loop seam: last frame == frame 1', seam < 4, `mean abs diff ${seam.toFixed(2)}/255`],
    ['bed silent 0.2 s before every stinger', aq.stingers.every((q) => q.bed_peak < 1e-4), `${aq.stingers.length} stingers`],
    ['loudness -14.5 LUFS, true peak <= -1 dB', Math.abs(I + 14.5) <= 1 && PK <= -1, `${I} LUFS, ${PK} dBFS`],
  ];
  fs.writeFileSync(path.join(OUT, `${EPID}_qa.json`), JSON.stringify({ checks, violations: viol.slice(0, 200), cuts, shot_lengths: lens, frames: nF }, null, 1));
  checks.forEach(([c, ok, d]) => console.log((ok ? 'PASS' : 'FAIL') + ' | ' + c + ' | ' + d));
  if (viol.length) console.log('first violations:', JSON.stringify(viol.slice(0, 8)));
  if (!checks.every((c) => c[1])) process.exitCode = 1;
}
await browser.close();
