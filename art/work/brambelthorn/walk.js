// Brambelthorn's walk (Codixel step 4): a heavy, lumbering stomp in 8 frames. Each foot lifts in turn (the
// thigh swings out, the shin folds in under it) while the other carries him; his weight shifts over the foot on
// the ground and the whole body sinks a pixel as each foot lands; the arms swing against the legs, the rose arm
// slower (it's heavy); the head steadies against the sway; the leaf lags behind the hips.
const { P, spr, rig } = require("./rig.js");
const N = 8, PAD = 10;
const frames = [];
for (let k = 0; k < N; k++) {
  const p = k / N, s = Math.sin(2 * Math.PI * p);
  const liftL = Math.max(0, Math.sin(2 * Math.PI * p)), liftR = Math.max(0, -Math.sin(2 * Math.PI * p));
  const eL = P.ease.sine(liftL), eR = P.ease.sine(liftR);
  const land = Math.abs(Math.cos(2 * Math.PI * p));           // 1 when both feet are down (between steps)
  const pose = {
    hips: { a: 0, dx: Math.round(1.4 * s), dy: Math.round(1.2 * land) },
    torso: 0.035 * s,
    head: -0.03 * s,
    leaf: -0.1 * s,
    // (a front-facing step: the whole leg lifts, its thigh turning out a little and the shin folding back in, so
    // the foot comes up under the knee rather than swinging sideways)
    thighL: { a: 0.14 * eL, dy: -Math.round(7 * eL) }, shinL: -0.18 * eL,
    thighR: { a: -0.14 * eR, dy: -Math.round(7 * eR) }, shinR: 0.18 * eR,
    armL: 0.14 * s, handL: 0.1 * s,
    armR: 0.08 * s, rose: 0.06 * s,
  };
  const b = new P.Buf(spr.w + PAD * 2, spr.h + PAD);
  rig.draw(b, PAD, PAD - 2, pose);
  frames.push(b);
}
module.exports = frames;
if (require.main === module) {
  const bg = [34, 28, 40];
  const solid = frames.map((f) => { const o = new P.Buf(f.w, f.h); o.clear(bg); for (let i = 0; i < f.px.length; i++) if (f.px[i] >>> 24) o.px[i] = f.px[i]; return o; });
  P.save(P.sheet(solid.map((f, i) => ({ buf: f, label: "" + (i + 1) })), { cols: 4, scale: 3 }), "walk_sheet.png");
  require("fs").writeFileSync("walk.gif", P.gif(solid, { delay: 140, scale: 4 }));
  console.log("ok");
}
