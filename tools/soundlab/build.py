"""Builds the Sound Lab page (soundlab.html) from the game's own sounds.
Run: python3 tools/soundlab/build.py   (from the repo root). Then publish soundlab.html as the Sound Lab artifact.
Checks: node tools/soundlab/rt.js (every game sound through the editor and back) after building."""
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(os.path.dirname(here))
rec = os.path.join(here, "recipes.json")
subprocess.check_call([sys.executable, "-I", os.path.join(here, "extract.py"), os.path.join(root, "game/scripts/audio.gd"), rec])
t = open(os.path.join(here, "template.html")).read()
out = t.replace("%%ENGINE%%", open(os.path.join(here, "engine.js")).read()).replace("%%RECIPES%%", open(rec).read())
open(os.path.join(here, "index.html"), "w").write(out)
print("wrote", os.path.join(here, "index.html"), len(out))
