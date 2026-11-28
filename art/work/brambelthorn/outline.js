// Outline choices (Codixel: "show three versions side by side, with no outline, with P.selout, and with
// P.rimLight then P.selout, and let the user pick"), on the night ground and on a daytime sky.
const P = require("/home/claude/mankidev/codixel/core/pixel.js");
const spr = P.load("9_d_96.png");
// his own ramps, darkest to lightest: the bark (browns and the moss) and the pinks
const cols = P.colorCount(spr).map((e) => P.col(e.col));
const un = (c) => P.unpack(c), lum = (c) => { const [r, g, b] = un(c); return 0.3 * r + 0.59 * g + 0.11 * b; };
const isPink = (c) => { const [r, g, b] = un(c); return r > g * 1.6 && b > g * 1.05; };
const isMoss = (c) => { const [r, g, b] = un(c); return g > b * 1.8; };
const bark = cols.filter((c) => !isPink(c) && !isMoss(c)).sort((a, b) => lum(a) - lum(b));
const moss = cols.filter(isMoss).sort((a, b) => lum(a) - lum(b));
const pink = cols.filter(isPink).sort((a, b) => lum(a) - lum(b));
const rim = P.rimLight(P.rimLight(P.rimLight(spr, bark), pink), moss);
const lit = [118, 74, 56], shade = [34, 18, 22];
const versions = [
  ["NO OUTLINE", spr],
  ["OUTLINE", P.selout(spr, lit, shade)],
  ["RIM LIGHT + OUTLINE", P.selout(rim, lit, shade)],
];
const items = [];
for (const bg of [[34, 28, 40], [120, 160, 200]]) {
  for (const [name, b] of versions) {
    const o = new P.Buf(b.w + 8, b.h + 8); o.clear(bg);
    for (let y = 0; y < b.h; y++) for (let x = 0; x < b.w; x++) { const c = b.px[y * b.w + x]; if (c >>> 24) o.px[(y + 4) * o.w + x + 4] = c; }
    items.push({ buf: o, label: name, scale: 4 });
  }
}
P.save(P.sheet(items, { cols: 3 }), "/mnt/user-data/outputs/brambelthorn_outline_choices.png");
console.log(bark.length, pink.length);
