#!/usr/bin/env python3
"""Render every scene and join them into one video.

usage:  python render_all.py [draft|hd] [-j JOBS]
  draft : 854x480 @ 15 fps (fast preview)
  hd    : 1920x1080 @ 30 fps (default)
Output: part3_stellar_evolution_video/PHYS320_Part3_Stellar_Evolution[_draft].mp4
"""
import argparse, subprocess, sys, pathlib, concurrent.futures as cf

HERE = pathlib.Path(__file__).resolve().parent
SCENES = HERE / "scenes"
ORDER = [("s00_intro", "S00_Intro"), ("s01_main_sequence", "S01_MainSequence"), ("s02_clusters", "S02_Clusters"),
         ("s03_low_mass", "S03_LowMass"), ("s04_massive", "S04_Massive"), ("s05_white_dwarfs", "S05_WhiteDwarfs"),
         ("s06_core_collapse", "S06_CoreCollapse"), ("s07_neutron_stars", "S07_NeutronStars"),
         ("s08_pulsars", "S08_Pulsars"), ("s09_black_holes", "S09_BlackHoles"), ("s10_accretion", "S10_Accretion"),
         ("s11_summary", "S11_Summary")]
QUAL = {"draft": (["-ql"], "480p15"), "hd": (["--resolution", "1920,1080", "--fps", "30"], "1080p30")}


def render(item, flags, manim):
    f, cls = item
    log = SCENES / f"{f}.render.log"
    with open(log, "w") as fh:
        r = subprocess.run([manim, *flags, f"{f}.py", cls], cwd=SCENES, stdout=fh, stderr=subprocess.STDOUT)
    return f, r.returncode


def dur(path, stream="v:0"):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", stream, "-show_entries", "stream=duration",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def assemble(clips, out, hd):
    """Join the scene clips into one video.

    The audio is rebuilt from the full-quality .wav Manim leaves next to each scene, padded to exactly that
    scene's video length (so no drift accumulates over 12 scenes), and encoded once. The video is re-encoded
    with x264 (crf 26, tuned for animation): visually identical here, and keeps the file under GitHub's 100 MB."""
    tmp = SCENES / "assemble_tmp"
    tmp.mkdir(exist_ok=True)
    run = lambda *c: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, c)], check=True)
    vl, al = tmp / "video.txt", tmp / "audio.txt"
    vl.write_text("".join(f"file '{c.resolve()}'\n" for c in clips))
    has_audio = all(c.with_suffix(".wav").exists() for c in clips)
    if has_audio:
        for i, c in enumerate(clips):
            run("-i", c.with_suffix(".wav"), "-af", "apad", "-t", f"{dur(c):.3f}", "-ar", 48000, "-ac", 1,
                tmp / f"a{i:02d}.wav")
        al.write_text("".join(f"file 'a{i:02d}.wav'\n" for i in range(len(clips))))
    venc = ["-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", 26, "-pix_fmt", "yuv420p"] if hd \
        else ["-c:v", "copy"]
    ain = ["-f", "concat", "-safe", 0, "-i", al] if has_audio else []
    aenc = ["-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "112k"] if has_audio else ["-an"]
    run("-f", "concat", "-safe", 0, "-i", vl, *ain, *aenc, *venc, "-movflags", "+faststart", out)
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()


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
    out = HERE / f"PHYS320_Part3_Stellar_Evolution{'' if a.quality == 'hd' else '_draft'}.mp4"
    assemble([SCENES / f"media/videos/{f}/{folder}/{c}.mp4" for f, c in ORDER], out, a.quality == "hd")
    print("wrote", out)


if __name__ == "__main__":
    main()
