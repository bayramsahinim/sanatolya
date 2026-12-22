// The cover image -> output/HowToWalk_cover.jpg: the ?cover=1 still of story.js + a cartoon title (Luckiest Guy).
// usage (from yumurta/engine): CHROME_PATH=... SWGL=1 node ../stories/walk-en/cover.mjs
import { execFileSync } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { createRequire } from 'node:module';
const D = path.dirname(fileURLToPath(import.meta.url)), E = path.join(D, '../../engine'), puppeteer = createRequire(path.join(E, 'x.js'))('puppeteer-core');
execFileSync('node', ['render.mjs', 'walk-en', '--stills=0', '--name=cover_prev.jpg'], { cwd: E, env: { ...process.env, RENDER_QS: '&cover=1&nocap=1' } });
const uri = (f, m) => `data:${m};base64,` + fs.readFileSync(f).toString('base64');
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: 'new', args: ['--no-sandbox'] }), page = await browser.newPage();
const out = await page.evaluate(async (bgU, fontU) => {
  const f = new FontFace('LG', `url(${fontU})`); await f.load(); document.fonts.add(f);
  const bg = new Image(); bg.src = bgU; await bg.decode();
  const c = document.createElement('canvas'); c.width = 1080; c.height = 1920; const g = c.getContext('2d'); g.drawImage(bg, 0, 0);
  // one word: a white sticker edge, a thin dark outline, a solid 3D side, a soft top-to-bottom gradient
  const word = (txt, size, x, y, ls, top, bot, side, line, depth) => {
    g.save(); g.translate(x, y); g.rotate(-.045); g.font = `${size}px LG`; g.letterSpacing = ls + 'px'; g.textAlign = 'center'; g.lineJoin = 'round';
    g.save(); g.shadowColor = 'rgba(30,15,40,.45)'; g.shadowBlur = 26; g.shadowOffsetY = 14; g.strokeStyle = '#fff'; g.lineWidth = line + 30; g.strokeText(txt, 0, depth); g.restore();
    g.strokeStyle = '#fff'; g.lineWidth = line + 30; for (let d = 0; d <= depth; d += 2) g.strokeText(txt, 0, d);
    g.strokeStyle = '#2a1a2c'; g.lineWidth = line; for (let d = 0; d <= depth; d += 2) g.strokeText(txt, 0, d);
    g.fillStyle = side; for (let d = depth; d > 0; d--) g.fillText(txt, 0, d);
    const gr = g.createLinearGradient(0, -size * .72, 0, 0); gr.addColorStop(0, top); gr.addColorStop(1, bot); g.fillStyle = gr; g.fillText(txt, 0, 0); g.restore();
  };
  word('HOW TO', 200, 540, 232, 12, '#ff5a4a', '#e8202c', '#8e0f1e', 22, 14);
  word('WALK', 355, 543, 527, 12, '#ffe95e', '#ffb300', '#d85a00', 26, 22);
  return c.toDataURL('image/jpeg', .94);
}, uri(path.join(D, 'out/stills/s_0.00.png'), 'image/png'), uri(path.join(E, 'fonts/LuckiestGuy.woff2'), 'font/woff2'));
fs.writeFileSync(path.join(D, '../../../output/HowToWalk_cover.jpg'), Buffer.from(out.split(',')[1], 'base64')); await browser.close(); console.log('ok');
