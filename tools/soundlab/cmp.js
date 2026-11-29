const SL = require("./engine.js");
const fs = require("fs");
const recs = JSON.parse(fs.readFileSync(process.argv[2]));
const ref = JSON.parse(fs.readFileSync(process.argv[3]));
let worst = 0, bad = [];
for (const r of recs) {
  const a = SL.render(r.tree), b = ref[r.name];
  if (a.length !== b.length) { bad.push(r.name + " len " + a.length + " vs " + b.length); continue; }
  let m = 0; for (let i = 0; i < a.length; i++) m = Math.max(m, Math.abs(a[i] - b[i]));
  worst = Math.max(worst, m); if (m > 2 / 32768) bad.push(r.name + " diff " + m.toFixed(6));
}
console.log("sounds", recs.length, "worst diff", worst, "bad", bad);
