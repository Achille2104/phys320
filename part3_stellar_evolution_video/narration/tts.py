"""Generate the narration audio: one processed clip per caption, plus durations.json.

Runs in its own venv (Kokoro needs Python <= 3.12):
    HF_HUB_DISABLE_XET=1 /opt/ttsenv/bin/python tts.py [--voice af_heart] [--speed 1.0]
"""
import argparse, hashlib, json, os, subprocess
import numpy as np, soundfile as sf
from kokoro import KPipeline

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "audio")
RAW = os.path.join(HERE, ".raw")
# "futuristic, light echo": presence + air, gentle chorus shimmer, two short quiet reflections, then level
FX = ("highpass=f=90,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3800:t=q:w=1.2:g=2.5,treble=g=3:f=9000,"
      "chorus=0.7:0.9:22:0.22:0.25:1.6,aecho=0.85:0.6:40|75:0.16|0.09,"
      "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5:LRA=7")

ap = argparse.ArgumentParser()
ap.add_argument("--voice", default="af_heart")
ap.add_argument("--speed", type=float, default=1.0)
a = ap.parse_args()
os.makedirs(OUT, exist_ok=True); os.makedirs(RAW, exist_ok=True)
script = json.load(open(os.path.join(HERE, "script.json")))
pipe = KPipeline(lang_code="a" if a.voice.startswith("a") else "b", repo_id="hexgrad/Kokoro-82M")
durs = {}
for i, (cid, text) in enumerate(script.items()):
    h = hashlib.sha1(f"{a.voice}|{a.speed}|{text}".encode()).hexdigest()[:16]
    raw, fin = os.path.join(RAW, h + ".wav"), os.path.join(OUT, cid + ".wav")
    if not os.path.exists(raw):
        audio = np.concatenate([r.audio.numpy() for r in pipe(text, voice=a.voice, speed=a.speed, split_pattern=None)])
        # 0.25 s of silence at the end so the echo tail isn't cut
        sf.write(raw, np.concatenate([audio, np.zeros(6000, dtype=audio.dtype)]), 24000)
    tag = fin + ".src"
    if not (os.path.exists(fin) and os.path.exists(tag) and open(tag).read() == h):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", FX, "-ar", "48000", "-ac", "1", fin], check=True)
        open(tag, "w").write(h)
    durs[cid] = round(sf.info(fin).duration, 3)
    print(f"{i+1:3d}/{len(script)} {cid} {durs[cid]:5.1f}s", flush=True)
json.dump(durs, open(os.path.join(OUT, "durations.json"), "w"), indent=1)
print("total narration: %.1f min" % (sum(durs.values()) / 60))
