#!/usr/bin/env python3
"""Render every scene and join them into one video.

usage:  python render_all.py [draft|hd] [-j JOBS]
  draft : 854x480 @ 15 fps (fast preview)
  hd    : 1920x1080 @ 30 fps (default)
Each scene is then re-encoded once with x264 (same CRF 23 as Manim, but the "slower" preset, ~30 % smaller at the same
quality) so the joined file stays under GitHub's 100 MB limit; the join itself is a lossless ffmpeg concat (-c copy).
Output: part4_star_formation_video/PHYS320_Part4_Star_Formation_ISM_Exoplanets[_draft].mp4
"""
import argparse, subprocess, sys, pathlib, concurrent.futures as cf

HERE = pathlib.Path(__file__).resolve().parent
SCENES = HERE / "scenes"
ORDER = [("s00_intro", "S00_Intro"), ("s01_jeans", "S01_Jeans"), ("s02_collapse_birth", "S02_CollapseBirth"),
         ("s03_imf", "S03_IMF"), ("s04_hii", "S04_HII"), ("s05_ism", "S05_ISM"), ("s06_detection", "S06_Detection"),
         ("s07_radial_velocity", "S07_RadialVelocity"), ("s08_transits", "S08_Transits"),
         ("s09_direct_imaging", "S09_DirectImaging"), ("s10_microlensing", "S10_Microlensing"),
         ("s11_habitable_zone", "S11_HabitableZone"), ("s12_summary", "S12_Summary")]
QUAL = {"draft": (["-ql"], "480p15"), "hd": (["--resolution", "1920,1080", "--fps", "30"], "1080p30")}


def render(item, flags, manim):
    f, cls = item
    log = SCENES / f"{f}.render.log"
    with open(log, "w") as fh:
        r = subprocess.run([manim, *flags, f"{f}.py", cls], cwd=SCENES, stdout=fh, stderr=subprocess.STDOUT)
    return f, r.returncode


def squeeze(item, folder):
    f, cls = item
    src = SCENES / f"media/videos/{f}/{folder}/{cls}.mp4"
    dst = SCENES / f"media/final/{folder}/{cls}.mp4"
    dst.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-c:v", "libx264", "-preset", "slower",
                        "-crf", "23", "-pix_fmt", "yuv420p", "-profile:v", "high", "-an", str(dst)])
    return f, r.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("quality", nargs="?", default="hd", choices=QUAL)
    ap.add_argument("-j", "--jobs", type=int, default=4)
    ap.add_argument("--manim", default="manim")
    a = ap.parse_args()
    flags, folder = QUAL[a.quality]
    longest_first = sorted(ORDER, key=lambda x: -(SCENES / f"{x[0]}.py").stat().st_size)
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for f, rc in ex.map(lambda it: render(it, flags, a.manim), longest_first):
            print(f"{'OK ' if rc == 0 else 'FAIL'} {f}", flush=True)
            if rc:
                sys.exit(f"render failed, see scenes/{f}.render.log")
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for f, rc in ex.map(lambda it: squeeze(it, folder), longest_first):
            if rc:
                sys.exit(f"re-encode failed for {f}")
    lst = SCENES / "concat.txt"
    lst.write_text("".join(f"file 'media/final/{folder}/{c}.mp4'\n" for f, c in ORDER))
    out = HERE / f"PHYS320_Part4_Star_Formation_ISM_Exoplanets{'' if a.quality == 'hd' else '_draft'}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", "-movflags", "+faststart", str(out)], check=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
