#!/usr/bin/env python3
"""Render every chapter, keep each one as its own mp4, and join them into the full video.

usage:  python render_all.py [draft|hd] [-j JOBS] [--only s04_green ...]
  draft : 854x480 @ 15 fps (fast preview)
  hd    : 1920x1080 @ 30 fps (default)

Output (hd):
  chapters/00_Roadmap.mp4 ... chapters/09_Summary.mp4
  MATH314_Vector_Calculus_Theorems.mp4          (all chapters, in order)
Draft output goes to chapters_draft/ and *_draft.mp4 (git-ignored).
"""
import argparse, subprocess, sys, pathlib, concurrent.futures as cf

HERE = pathlib.Path(__file__).resolve().parent
SCENES = HERE / "scenes"
ORDER = [
    ("s00_roadmap", "S00_Roadmap", "00_Roadmap"),
    ("s01_tiny_piece", "S01_TinyPiece", "01_The_tiny_piece"),
    ("s02_gradient", "S02_Gradient", "02_Gradient_theorem"),
    ("s03_curl", "S03_Curl", "03_Curl_circulation_density"),
    ("s04_green", "S04_Green", "04_Greens_theorem"),
    ("s05_stokes", "S05_Stokes", "05_Stokes_theorem"),
    ("s06_divergence", "S06_Divergence", "06_Divergence_flux_density"),
    ("s07_divthm", "S07_DivThm", "07_Divergence_theorem"),
    ("s08_drill", "S08_Drill", "08_Decision_drill"),
    ("s09_summary", "S09_Summary", "09_Summary"),
]
QUAL = {"draft": (["-ql"], "480p15"), "hd": (["--resolution", "1920,1080", "--fps", "30"], "1080p30")}


def render(item, flags, manim):
    f, cls, _ = item
    log = SCENES / f"{f}.render.log"
    with open(log, "w") as fh:
        r = subprocess.run([manim, *flags, f"{f}.py", cls], cwd=SCENES, stdout=fh, stderr=subprocess.STDOUT)
    return f, r.returncode


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("quality", nargs="?", default="hd", choices=QUAL)
    ap.add_argument("-j", "--jobs", type=int, default=3)
    ap.add_argument("--manim", default="manim")
    ap.add_argument("--only", nargs="*", help="re-render only these scene files (others are reused)")
    ap.add_argument("--no-render", action="store_true", help="only re-encode and join existing renders")
    a = ap.parse_args()
    flags, folder = QUAL[a.quality]
    hd = a.quality == "hd"

    todo = [it for it in ORDER if not a.only or it[0] in a.only]
    if not a.no_render:
        todo.sort(key=lambda x: -(SCENES / f"{x[0]}.py").stat().st_size)   # longest first
        with cf.ThreadPoolExecutor(a.jobs) as ex:
            for f, rc in ex.map(lambda it: render(it, flags, a.manim), todo):
                print(f"{'OK ' if rc == 0 else 'FAIL'} {f}", flush=True)
                if rc:
                    sys.exit(f"render failed, see scenes/{f}.render.log")

    outdir = HERE / ("chapters" if hd else "chapters_draft")
    outdir.mkdir(exist_ok=True)
    chapters = []
    for f, cls, name in ORDER:
        src = SCENES / f"media/videos/{f}/{folder}/{cls}.mp4"
        dst = outdir / f"{name}.mp4"
        # one x264 encode per chapter (tuned for flat animation); the full video is a lossless join of these
        venc = ["-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", 24 if hd else 28,
                "-pix_fmt", "yuv420p", "-r", 30 if hd else 15]
        ffmpeg("-i", src, "-an", *venc, "-movflags", "+faststart", dst)
        chapters.append(dst)
        print("wrote", dst.relative_to(HERE), flush=True)

    lst = outdir / "concat.txt"
    lst.write_text("".join(f"file '{c.resolve()}'\n" for c in chapters))
    full = HERE / f"MATH314_Vector_Calculus_Theorems{'' if hd else '_draft'}.mp4"
    ffmpeg("-f", "concat", "-safe", 0, "-i", lst, "-c", "copy", "-movflags", "+faststart", full)
    lst.unlink()
    print("wrote", full.relative_to(HERE))


if __name__ == "__main__":
    main()
