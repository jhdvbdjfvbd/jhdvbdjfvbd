"""Build the final audio mix: VO + synth music (ducked) + SFX + AI-insert SFX."""
import sys, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from audio_synth import SR, music, sfx_track, add, save

vo_dir, ai_audio, out = sys.argv[1], sys.argv[2], sys.argv[3]
TOTAL = 24.7
# section starts (must match render.py TIMELINE)
CUTS = [3.6, 4.9, 6.2, 7.5, 8.8, 10.8, 12.3, 13.6, 14.3, 15.6, 16.9, 17.5, 18.8, 19.7]
OUTRO = 19.7

USER = sys.argv[4] if len(sys.argv) > 4 else None
# phrase boundaries inside the user's recording (seconds)
USER_CUTS = {"vo1": (0.62, 4.25), "vo2": (4.62, 12.05), "vo3": (13.58, 21.9)}

def load_vo(name, tempo):
    tmp = f"{vo_dir}/{name}_p.wav"
    if USER:
        a, b = USER_CUTS[name]
        inp = ["-ss", str(a), "-to", str(b), "-i", USER]
        clean = "afftdn=nf=-25,highpass=f=90,lowpass=f=12000,"
    else:
        inp = ["-i", f"{vo_dir}/{name}.wav"]
        clean = "highpass=f=80,"
    af = ("silenceremove=start_periods=1:start_threshold=-40dB,areverse,"
          "silenceremove=start_periods=1:start_threshold=-40dB,areverse,"
          f"atempo={tempo}," + clean +
          "acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,"
          "equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1:g=3,"
          "afade=t=in:d=0.03,areverse,afade=t=in:d=0.08,areverse")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-af", af,
                    "-ar", str(SR), "-ac", "1", tmp], check=True)
    sr, x = wavfile.read(tmp)
    return x.astype(np.float64) / 32768

vo = np.zeros(int(TOTAL * SR))
placements = ([("vo1", 1.0, 0.15), ("vo2", 1.04, 3.7), ("vo3", 1.0, 10.95)] if USER else
              [("vo1", 1.0, 0.2), ("vo2", 1.1, 3.75), ("vo3", 1.0, 10.35)])
for name, tempo, at in placements:
    x = load_vo(name, tempo)
    print(name, "at", at, "len", round(len(x) / SR, 2), "ends", round(at + len(x) / SR, 2))
    add(vo, x / np.abs(x).max() * 0.9, at)

mus = music(TOTAL)
# sidechain-style duck under VO
envv = np.convolve(np.abs(vo), np.ones(SR // 20) / (SR // 20), "same")
duck = 1 - 0.55 * np.clip(envv / 0.08, 0, 1)
duck = np.convolve(duck, np.ones(SR // 10) / (SR // 10), "same")
mus = mus * duck * 0.55

events = [("swoosh", c) for c in CUTS] + [("impact", 3.6), ("impact", 10.8), ("impact", OUTRO),
          ("pop", 4.5), ("pop", 6.6), ("pop", 7.4), ("portal", OUTRO + 2.6), ("impact", OUTRO + 2.7)]
sfx = sfx_track(TOTAL, events) * 0.18  # transitions kept quiet (user feedback)

# original AI-insert sound design (whoosh + shimmer) at intro and outro
sr, ai = wavfile.read(ai_audio)
ai = ai.astype(np.float64) / 32768
if ai.ndim > 1:
    ai = ai.mean(1)
ai = resample_poly(ai, SR, sr)
fade = np.ones(len(ai))
add(sfx, ai[:int(3.6 * SR)] * np.minimum(1, np.linspace(3.6, 0, int(3.6 * SR)) / 0.3) * 0.55, 0)
add(sfx, ai * 0.5, OUTRO)

mix = vo * 1.0 + mus + sfx
mix = np.tanh(mix * 1.1) * 0.92
end = np.ones(len(mix)); end[-int(0.5 * SR):] = np.linspace(1, 0, int(0.5 * SR))
save(out, mix * end)
print("ok")
