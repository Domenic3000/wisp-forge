const fs = require("fs");
const SL = require(__dirname + "/engine.js"); global.SL = SL;
const html = fs.readFileSync(__dirname + "/index.html","utf8");
const scr = html.split("<script>")[2].split("</script>")[0];
const core = scr.slice(scr.indexOf("const RECIPES"), scr.indexOf("// ---- state ----"));
const f = new Function("SL", core + "; return {RECIPES, conv, root, gd, render, line};");
const M = f(SL);
// the original GDScript lines
const src = fs.readFileSync(__dirname + "/../../game/scripts/audio.gd","utf8");
const orig = {}; for (const m of src.matchAll(/sfx\["(\w+)"\] = _wav\((.*)\)\n/g)) orig[m[1]] = m[2];
const norm = (s) => s.replace(/(\d+)\.0\b/g,"$1").replace(/\s+/g,"");
let same = 0, diff = [];
for (const r of M.RECIPES) {
  const t = M.root(M.conv(r.tree));
  const a = M.render(t), b = SL.render(r.tree);
  let m = a.length === b.length ? 0 : 1; if (!m) for (let i = 0; i < a.length; i++) m = Math.max(m, Math.abs(a[i]-b[i]));
  const code = M.gd(t);
  if (norm(code) === norm(orig[r.name])) same++; else diff.push([r.name, m, code, orig[r.name]]);
  if (m > 0) console.log("SOUND DIFFERS", r.name, m);
}
console.log("identical code:", same, "of", M.RECIPES.length);
for (const d of diff) console.log(d[0], "sound diff", d[1], "\n  lab: ", d[2], "\n  game:", d[3]);
