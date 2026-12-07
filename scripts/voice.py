# Professional voice chain ("radio / podcast voice") for Hassan's phone recordings.
# usage: python3 scripts/voice.py <raw.mp4> <work_dir> [--preset warm|bright]
# reads:  <work>/segments.json (from cut.py)
# writes: <work>/voice_pro_full.wav (whole raw take, processed) and <work>/voice_pro.wav (edited timeline)
# mix.sh uses voice_pro.wav instead of the edited_HD.mp4 audio when it exists.
#
# Measured on his phone takes: low noise floor (-55 dB) but boxy 250-500 Hz, weak 2-4 kHz presence,
# no air above 10 kHz. So: clean -> remove mud -> add warmth, presence, air -> de-ess -> two-stage
# compression (even, "close to the mic") -> limiter -> -14 LUFS.
import sys, os, json, subprocess, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("work")
ap.add_argument("--preset", default="natural", choices=["natural", "warm", "bright"])
a = ap.parse_args()
W = a.work

if a.preset == "natural":
    # Hassan's choice: NO noise reduction (RNNoise/FFT denoise made the voice cut out and sound watery).
    # Keep the original take and only enhance it: EQ, harmonic exciter, gentle compression, loudness.
    chain = ",".join([
        "highpass=f=70:poles=2",
        "equalizer=f=120:t=q:w=1.0:g=2",              # body
        "equalizer=f=320:t=q:w=1.0:g=-4",             # mud
        "equalizer=f=3000:t=q:w=1.0:g=3.5",           # presence
        "highshelf=f=8000:g=2.5",                     # air
        "aexciter=amount=1.5:drive=6:blend=0:freq=3000:ceil=16000",  # harmonics = "life"
        "deesser=i=0.2:m=0.5:f=0.5",
        "acompressor=threshold=-22dB:ratio=2.5:attack=15:release=200:makeup=2dB:knee=6",
        "alimiter=limit=0.9:attack=3:release=60",
        "loudnorm=I=-14:TP=-1.5:LRA=9",
    ])
else:
    # older "cleaned" presets (denoise + strong EQ) - Hassan found them garbled; keep only for very noisy rooms
    presence, air = (7.0, 6.0) if a.preset == "warm" else (8.5, 8.0)
    chain = ",".join([
        "highpass=f=75:poles=2",
        f"arnndn=m={ROOT}/models/rnnoise.rnnn:mix=0.85",
        "afftdn=nr=8:nf=-45",
        "equalizer=f=140:t=q:w=1.0:g=1.5",
        "equalizer=f=330:t=q:w=0.9:g=-8",
        f"equalizer=f=2800:t=q:w=0.9:g={presence}",
        f"highshelf=f=5000:g={air}",
        "equalizer=f=11000:t=q:w=1.0:g=3",
        "deesser=i=0.3:m=0.5:f=0.5",
        "acompressor=threshold=-26dB:ratio=3.5:attack=8:release=140:makeup=4dB:knee=4",
        "acompressor=threshold=-14dB:ratio=2:attack=3:release=60:knee=2",
        "alimiter=limit=0.9:attack=2:release=40",
        "loudnorm=I=-14:TP=-1.5:LRA=7",
    ])
full = os.path.join(W, "voice_pro_full.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-vn", "-ac", "1", "-ar", "48000", "-af", chain, full], check=True)

# cut it exactly like cut.py did (same segments, same 15/20 ms fades)
segs = json.load(open(os.path.join(W, "segments.json")))
parts, cat = [], ""
for i, (s, e) in enumerate(segs):
    d = e - s
    parts.append(f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={d - 0.02:.3f}:d=0.02[a{i}];")
    cat += f"[a{i}]"
fc = "".join(parts) + cat + f"concat=n={len(segs)}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=9[out]"
out = os.path.join(W, "voice_pro.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", full, "-filter_complex", fc, "-map", "[out]", "-ar", "48000", out], check=True)
print("->", out)
