import { createRequire } from 'module'; const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
await p.goto('file:///home/user/ghostmode-studio/studio/build/ghost-driver-3am/index.html');
for (const t of [3.7, 4.5, 5.7, 5.85, 6.5, 7.2, 7.29]) { await p.evaluate((t) => window.__timelines.main.seek(t, false), t);
  console.log(t, await p.evaluate(() => { const r = document.querySelector('#phoneG').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map(Math.round); })); }
await b.close();
