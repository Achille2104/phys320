#!/usr/bin/env python3
"""Render every scene and join them into one video.

usage:  python render_all.py [draft|hd] [-j JOBS] [--manim PATH] [--only s05_friedmann ...]
  draft : 854x480 @ 15 fps (fast preview)
  hd    : 1920x1080 @ 30 fps (default)
Output: part6_cosmology_video/PHYS320_Part6_Cosmology[_draft].mp4

The clips are joined with ffmpeg's concat demuxer and `-c copy` (no re-encode, no quality loss).
If the result is over 95 MB (GitHub refuses files over 100 MB) it is re-encoded once with x264 at a
higher CRF until it fits.
"""
import argparse, subprocess, sys, pathlib, concurrent.futures as cf

HERE = pathlib.Path(__file__).resolve().parent
SCENES = HERE / "scenes"
ORDER = [("s00_intro", "S00_Intro"), ("s01_olbers", "S01_Olbers"), ("s02_distance_ladder", "S02_DistanceLadder"),
         ("s03_hubble", "S03_Hubble"), ("s04_relativity", "S04_Relativity"),
         ("s05_friedmann", "S05a_Friedmann"), ("s05_friedmann", "S05b_Friedmann"),   # §5.1–5.3 and §5.4–5.6
         ("s06_redshift", "S06_Redshift"), ("s07_cmb", "S07_CMB"), ("s08_summary", "S08_Summary")]
QUAL = {"draft": (["-ql"], "480p15"), "hd": (["--resolution", "1920,1080", "--fps", "30"], "1080p30")}
LIMIT_MB = 95


def render(item, flags, manim):
    f, cls = item
    log = SCENES / f"{f}.{cls}.render.log"
    with open(log, "w") as fh:
        r = subprocess.run([manim, *flags, f"{f}.py", cls], cwd=SCENES, stdout=fh, stderr=subprocess.STDOUT)
    return f"{f}.{cls}", r.returncode


def assemble(clips, out):
    concat = SCENES / "concat.txt"
    concat.write_text("".join(f"file '{c.resolve()}'\n" for c in clips))
    base = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat)]
    subprocess.run([*base, "-c", "copy", "-movflags", "+faststart", str(out)], check=True)
    crf = 24
    while out.stat().st_size / 1e6 > LIMIT_MB and crf <= 34:
        print(f"{out.stat().st_size / 1e6:.0f} MB > {LIMIT_MB} MB: re-encoding at crf {crf}", flush=True)
        subprocess.run([*base, "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", str(crf),
                        "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", str(out)], check=True)
        crf += 3
    concat.unlink()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("quality", nargs="?", default="hd", choices=QUAL)
    ap.add_argument("-j", "--jobs", type=int, default=4)
    ap.add_argument("--manim", default="manim")
    ap.add_argument("--only", nargs="*", help="render only these scene files (still assembles everything)")
    a = ap.parse_args()
    flags, folder = QUAL[a.quality]
    todo = [it for it in ORDER if not a.only or it[0] in a.only]
    longest_first = sorted(todo, key=lambda x: -(SCENES / f"{x[0]}.py").stat().st_size)
    failed = []
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for f, rc in ex.map(lambda it: render(it, flags, a.manim), longest_first):
            print(f"{'OK ' if rc == 0 else 'FAIL'} {f}", flush=True)  # f = file.Scene
            if rc:
                failed.append(f)
    if failed:
        sys.exit(f"render failed: {failed} (see scenes/<file>.<Scene>.render.log)")
    out = HERE / f"PHYS320_Part6_Cosmology{'' if a.quality == 'hd' else '_draft'}.mp4"
    assemble([SCENES / f"media/videos/{f}/{folder}/{c}.mp4" for f, c in ORDER], out)
    print(f"wrote {out}  ({out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
