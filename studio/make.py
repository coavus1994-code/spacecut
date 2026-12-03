"""The Space Cut studio — one command from scene script to checked mp4.

  python studio/make.py <scene>                       # audio + video + mux + contact sheet + loop check
  python studio/make.py <scene> --stills 0.5,3,7.2    # quick pre-render check of chosen moments
  python studio/make.py <scene> --out ~/renders

<scene> is a file name in studio/scenes/ without .py (moonfall, voyager, nospin, walk2, ...).
Outputs go to studio/out/ by default (git-ignored).
"""
import argparse, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.join(HERE, "scenes")
ENV = dict(os.environ, PYTHONPATH=os.pathsep.join([HERE, SCENES, os.environ.get("PYTHONPATH", "")]))


def sh(*cmd):
    print("$", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, env=ENV, cwd=SCENES)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scene")
    ap.add_argument("--out", default=os.path.join(HERE, "out"))
    ap.add_argument("--stills", help="comma-separated seconds for a contact sheet only")
    a = ap.parse_args()
    script = os.path.join(SCENES, a.scene + ".py")
    if not os.path.exists(script):
        sys.exit(f"no scene {script}; available: {', '.join(sorted(f[:-3] for f in os.listdir(SCENES) if f.endswith('.py')))}")
    out = os.path.abspath(os.path.expanduser(a.out))
    os.makedirs(out, exist_ok=True)
    base = os.path.join(out, a.scene)
    py = sys.executable

    if a.stills:
        sh(py, script, "stills", base + "_stills.png", a.stills)
        print("->", base + "_stills.png")
        return

    wav, silent, final = base + ".wav", base + "_silent.mp4", base + ".mp4"
    audio_script = os.path.join(SCENES, a.scene + "_audio.py")
    if os.path.exists(audio_script):          # older scenes keep audio in a separate file
        sh(py, audio_script, wav)
    else:
        sh(py, script, "audio", wav)
    sh(py, script, "video", silent)
    sh("ffmpeg", "-v", "error", "-y", "-i", silent, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
       "-shortest", "-movflags", "+faststart", final)
    # post-render checks: frames every 0.5 s, and last frame next to first (loop)
    sh("ffmpeg", "-v", "error", "-y", "-i", final, "-vf", "fps=2,scale=216:-1,tile=10x3", "-frames:v", "1", base + "_sheet.png")
    sh("ffmpeg", "-v", "error", "-y", "-sseof", "-0.1", "-i", final, "-frames:v", "1", base + "_last.png")
    sh("ffmpeg", "-v", "error", "-y", "-i", final, "-frames:v", "1", base + "_first.png")
    from PIL import Image
    l = Image.open(base + "_last.png").resize((360, 640))
    f = Image.open(base + "_first.png").resize((360, 640))
    s = Image.new("RGB", (720, 640)); s.paste(l, (0, 0)); s.paste(f, (360, 0)); s.save(base + "_loop.png")
    for p in (silent, base + "_last.png", base + "_first.png"):
        os.remove(p)
    print("->", final, "\n->", base + "_sheet.png", "\n->", base + "_loop.png  (left = last frame, right = first frame)")


if __name__ == "__main__":
    main()
