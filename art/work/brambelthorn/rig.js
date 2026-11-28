// Brambelthorn's bones (Codixel step 3): read off the ruler. Hips at the root; the torso, the leaf and both legs
// hang from them; the head and both arms from the torso. The legs and the claw arm are drawn behind the body, the
// rose arm and the head in front.
const P = require("/home/claude/mankidev/codixel/core/pixel.js");
const spr = P.load("5_antlers_96.png");
const rig = new P.Rig(spr)
  .bone("hips", null, 37, 53, 37, 47, 2)
  .bone("torso", "hips", 37, 47, 38, 17, 3)
  .bone("head", "torso", 38, 17, 38, 2, 6)
  .bone("leaf", "hips", 36, 55, 37, 74, 4)
  .bone("thighL", "hips", 31, 53, 23, 70, 0)
  .bone("shinL", "thighL", 23, 70, 15, 92, 0)
  .bone("thighR", "hips", 44, 53, 55, 67, 0)
  .bone("shinR", "thighR", 55, 67, 61, 92, 0)
  .bone("armL", "torso", 27, 21, 18, 34, 1)
  .bone("handL", "armL", 18, 34, 6, 48, 1)
  .bone("armR", "torso", 50, 21, 58, 31, 5)
  .bone("rose", "armR", 58, 31, 70, 46, 5)
  .bind({ joint: 2, paint: {
    // the rose and its thorns belong to the forearm, the leaf to its bone, the antlers to the head
    // (the root tips between his feet went to the leaf's bone, nearest to them, and stayed behind on the
    // ground when a foot lifted: below the knees everything left of the middle is the left shin's, right the right)
    shinL: [[0, 74], [37, 74], [37, 96], [0, 96]],
    shinR: [[37, 70], [86, 70], [86, 96], [37, 96]],
    rose: [[55, 30], [86, 30], [86, 62], [55, 62]],
    leaf: [[30, 56], [43, 56], [40, 76], [33, 76]],
    head: [[24, 0], [52, 0], [52, 14], [24, 14]],
  } });
module.exports = { P, spr, rig };
if (require.main === module) {
  const grid = P.ruler(spr, 6, { step: 4 });
  rig.drawBones(grid, 0, 0, {}, { scale: 6 });
  const own = P.ruler(rig.ownerMap(), 6, { step: 4 });
  rig.drawBones(own, 0, 0, {}, { scale: 6 });
  P.save(P.sheet([{ buf: grid, label: "BONES" }, { buf: own, label: "WHICH PIXELS EACH BONE MOVES" }, { buf: rig.legend(), label: "BONES" , scale: 3}]), "bones.png");
}
