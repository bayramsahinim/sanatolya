// captions.js — one word (or a short pair) at a time, synced to the voice (STIL_KITABI §6).
// White, heavy, dark stroke + soft shadow, centred at 70 % of the height.
// mode 'phrase' (the r11 reference): a short line of 3-4 words (up to maxChars), broken after punctuation,
// shown whole for as long as its words are spoken
export function groupPhrases(words, maxChars = 22) {
  const out = []; let cur = null;
  for (const w of words) {
    if (cur && (cur.text + ' ' + w.word).length <= maxChars && !/[.,:;!?]["”']?$/.test(cur.text)) { cur.text += ' ' + w.word; cur.end = w.end; }
    else { cur = { text: w.word, start: w.start, end: w.end }; out.push(cur); }
  }
  for (let i = 0; i < out.length; i++) out[i].until = out[i + 1] ? out[i + 1].start : out[i].end + .4;
  return out;
}
export function groupWords(words) {
  const out = [];
  for (let i = 0; i < words.length; i++) {
    const w = words[i], n = words[i + 1];
    const bare = w.word.replace(/[^\p{L}\p{N}]/gu, '');
    if (n && bare.length <= 3 && !/[.,:;!?"]$/.test(w.word) && (w.word + ' ' + n.word).length <= 14) {
      out.push({ text: w.word + ' ' + n.word, start: w.start, end: n.end }); i++;
    } else out.push({ text: w.word, start: w.start, end: w.end });
  }
  for (let i = 0; i < out.length; i++) out[i].until = out[i + 1] ? out[i + 1].start : out[i].end + .4;
  return out;
}

export function drawCaption(g, groups, t, W, H, { font = '"Segoe UI Black", "Arial Black", sans-serif', size = 74, y = .70, weight = 900, stroke = .2, shadow = .18, hl = null } = {}) {
  const c = groups.find(c => t >= c.start - .02 && t < c.until);
  if (!c) return;
  const text = c.text.replace(/^"|"$/g, '').replace(/"/g, '');
  const age = t - c.start, pop = age < .07 ? 1.06 - age / .07 * .06 : 1;
  const s = size * W / 1080 * pop;
  g.save();
  g.font = `${weight} ${s}px ${font}`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineJoin = 'round'; g.miterLimit = 2;
  g.shadowColor = 'rgba(10,6,20,.6)'; g.shadowBlur = s * shadow; g.shadowOffsetY = s * .08;
  g.strokeStyle = '#140c1c'; g.lineWidth = s * stroke; g.strokeText(text, W / 2, H * y);
  g.shadowColor = 'transparent';
  if (!hl) { g.fillStyle = '#ffffff'; g.fillText(text, W / 2, H * y); }
  else {                                     // keyword colours: { word (lower case, letters only): '#hex' }, word by word
    const parts = text.split(' '), sp = g.measureText(' ').width, ws = parts.map(w => g.measureText(w).width);
    let x = W / 2 - (ws.reduce((a, b) => a + b, 0) + sp * (parts.length - 1)) / 2; g.textAlign = 'left';
    parts.forEach((w, i) => { g.fillStyle = hl[w.toLowerCase().replace(/[^a-z0-9']/g, '').replace(/'$/, '')] || '#ffffff'; g.fillText(w, x, H * y); x += ws[i] + sp; });
  }
  g.restore();
}
