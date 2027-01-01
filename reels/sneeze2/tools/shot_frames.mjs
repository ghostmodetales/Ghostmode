// prints one frame per shot (at 55 % of each shot) + frame 0 and the last frame: for stills QC
import fs from "fs";
const src = fs.readFileSync("src/hat/story.ts", "utf8");
const w = JSON.parse(fs.readFileSync("src/hat/words.json", "utf8"));
const by = {}; for (const x of w) (by[x.line] ||= []).push(x);
const W = (l, i) => Math.round(by[l][i].s * 30);
const TOTAL = Math.round(w[w.length - 1].e * 30) + 40;
const starts = [...src.matchAll(/\{ a: (.+?), name: "([^"]+)"/g)].map((m) => [eval(m[1]), m[2]]);
const out = [0];
starts.forEach(([a, n], i) => { const b = i + 1 < starts.length ? starts[i + 1][0] : TOTAL; out.push(Math.round(a + (b - a) * 0.55)); });
out.push(TOTAL - 2);
console.log([...new Set(out)].join(","));
