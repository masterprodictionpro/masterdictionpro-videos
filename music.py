"""Original background music, made from code (no samples, no license issues).

make_track(seconds, variant, path) writes a WAV of exactly `seconds` length.

Changed 2026-12-19 (Wagner): more natural sound and NO fade-out.
- Acoustic-style band: strummed guitar (plucked-string model), warm bass, a little
  glockenspiel melody, shaker, soft kick and finger snaps, with small human timing and
  volume changes and a light room reverb.
- The tempo is picked so the video length is a whole number of bars, and the sound that
  rings past the end is wrapped back onto the start. So the music loops seamlessly when the
  video replays: no fade-out, no fade-in, no cut.
"""
import numpy as np, wave
from scipy.signal import fftconvolve, butter, sosfilt

SR = 44100

# Chord progressions as semitones from A3 (220 Hz); each chord = root + chord tones.
# 2 chords per bar.
PROGS = [
    [[3, 7, 10], [-2, 2, 5], [0, 3, 7], [-4, 0, 3]],     # C  G  Am F
    [[-2, 2, 5], [3, 7, 10], [-4, 0, 3], [-2, 2, 5]],    # G  C  F  G
    [[5, 9, 12], [0, 4, 7], [2, 5, 9], [-2, 2, 5]],      # D  A  Bm G
    [[-4, 0, 3], [3, 7, 10], [-2, 2, 5], [0, 3, 7]],     # F  C  G  Am
]
# strum patterns over 8 eighth-notes of a bar: D = down, U = up, . = rest
STRUMS = ["D.DU.UDU", "D.D.DUDU", "D..UDUDU", "D.DUDUDU"]

def f(semi):
    return 220.0 * 2 ** (semi / 12)

def _lp(x, hz):
    return sosfilt(butter(2, hz, "low", fs=SR, output="sos"), x)

def _bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)

def string(freq, dur, rng, bright=1.0, body=1.0):
    """Plucked string: harmonics that fade faster the higher they are, plus a pick noise."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    out = np.zeros(n)
    pos = 0.13 + 0.04 * rng.random()          # where the string is plucked
    for h in range(1, 16):
        fh = freq * h * (1 + 0.0004 * h * h)   # tiny inharmonicity, like real strings
        if fh > 9000: break
        amp = abs(np.sin(np.pi * h * pos)) / h ** (1.15 / bright)
        dec = (1.2 + 0.9 * h ** 1.3) / body
        out += amp * np.sin(2 * np.pi * fh * t + rng.random() * 6.28) * np.exp(-dec * t)
    out *= np.minimum(1, t / 0.002)
    k = int(SR * 0.012)
    out[:k] += _bp(rng.standard_normal(k), 1500, 6000) * np.linspace(0.25, 0, k)
    return out

def glock(freq, dur):
    n = int(SR * dur); t = np.arange(n) / SR
    w = (np.sin(2 * np.pi * freq * t) * np.exp(-3 * t) + 0.35 * np.sin(2 * np.pi * freq * 2.76 * t) * np.exp(-9 * t)
         + 0.15 * np.sin(2 * np.pi * freq * 5.4 * t) * np.exp(-16 * t))
    return w * np.minimum(1, t / 0.001)

def kick(rng):
    n = int(SR * 0.35); t = np.arange(n) / SR
    fr = 48 + 70 * np.exp(-t * 35)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 11)

def snap(rng):
    n = int(SR * 0.12); t = np.arange(n) / SR
    return _bp(rng.standard_normal(n), 1200, 3800) * np.exp(-t * 45)

def shaker(rng, accent):
    n = int(SR * 0.09); t = np.arange(n) / SR
    e = np.minimum(1, t / (0.012 if accent else 0.006)) * np.exp(-t * 40)
    return _bp(rng.standard_normal(n), 4500, 11000) * e

def room_ir(rng, secs=1.2):
    n = int(SR * secs); t = np.arange(n) / SR
    ir = np.zeros((n, 2))
    for c in range(2):
        x = rng.standard_normal(n) * np.exp(-t * 5.0)
        ir[:, c] = _lp(x, 5000)
    ir[: int(SR * 0.012)] = 0                  # small pre-delay
    return ir / np.abs(ir).sum(axis=0).max() * 6

def bpm_for(seconds):
    """Tempo that makes the video a whole number of bars (4 beats), close to 108 bpm."""
    best = None
    for bars in range(1, 8):
        bpm = bars * 4 * 60 / seconds
        if 84 <= bpm <= 128 and (best is None or abs(bpm - 108) < abs(best - 108)):
            best = bpm
    return best or 108

def make_track(seconds, variant, path):
    rng = np.random.default_rng(1000 + variant)
    prog, strum = PROGS[variant % 4], STRUMS[variant % 4]
    bpm = bpm_for(seconds)
    beat = 60 / bpm
    L = int(SR * seconds)
    TAIL = int(SR * 2.5)
    dry = np.zeros((L + TAIL, 2))
    rev_send = np.zeros((L + TAIL, 2))

    def add(sig, start, gain, pan=0.0, send=0.25):
        start += rng.normal(0, 0.006)          # human timing
        s = max(0, int(start * SR))
        sig = sig[: L + TAIL - s]
        g = gain * rng.uniform(0.85, 1.0)      # human volume
        l, r = g * (1 - pan) ** 0.5, g * (1 + pan) ** 0.5
        dry[s:s + len(sig), 0] += sig * l; dry[s:s + len(sig), 1] += sig * r
        rev_send[s:s + len(sig), 0] += sig * l * send; rev_send[s:s + len(sig), 1] += sig * r * send

    nbeats = int(round(seconds / beat))
    melody_steps = [2, 1, 0, 1, 2, 2, 1, 0]
    for b in range(nbeats):
        bar, pos = divmod(b, 4)
        chord = prog[(bar * 2 + pos // 2) % 4]
        t0 = b * beat
        # strummed guitar: 6 "strings" from chord tones over two octaves
        voicing = sorted([chord[0] - 12, chord[1] - 12, chord[2] - 12, chord[0], chord[1], chord[2]])
        for k in range(2):
            ch = strum[(pos * 2 + k) % 8]
            if ch == ".": continue
            notes = voicing if ch == "D" else voicing[::-1][:4]
            gap = 0.011 if ch == "D" else 0.008
            vel = (0.17 if ch == "D" else 0.11) * (1.15 if (k == 0 and pos in (0, 2)) else 1)
            for j, nt in enumerate(notes):
                add(string(f(nt), 1.6, rng, bright=0.9 if ch == "D" else 1.2), t0 + k * beat / 2 + j * gap,
                    vel, pan=-0.25 + 0.1 * j)
        # bass on 1 and 3, walk note on the "and" of 4
        if pos in (0, 2):
            add(_lp(string(f(chord[0] - 24), 1.4, rng, bright=0.7, body=1.6), 900), t0, 0.55, 0, send=0.08)
        if pos == 3:
            add(_lp(string(f(chord[2] - 24), 0.6, rng, bright=0.7, body=1.6), 900), t0 + beat / 2, 0.32, 0, send=0.08)
        # little glockenspiel melody, sparse
        if pos in (0, 1, 2) and rng.random() < 0.8:
            nt = chord[melody_steps[(b + variant) % 8]] + 24
            add(glock(f(nt), 1.2), t0 + (beat / 2 if pos == 1 else 0), 0.07, 0.35, send=0.5)
        # percussion
        if pos in (0, 2): add(kick(rng), t0, 0.55, 0, send=0.02)
        if pos in (1, 3): add(snap(rng), t0, 0.22, 0.15, send=0.35)
        for s16 in range(4):
            add(shaker(rng, s16 % 2 == 1), t0 + s16 * beat / 4, 0.05 if s16 % 2 else 0.03, 0.4, send=0.1)

    ir = room_ir(rng)
    wet = np.stack([fftconvolve(rev_send[:, c], ir[:, c])[: L + TAIL] for c in range(2)], axis=1)
    mix = dry + wet
    # wrap what rings past the end back onto the start, so the loop is seamless (no fade)
    out = mix[:L].copy()
    out[:TAIL] += mix[L:L + TAIL]
    out = np.tanh(out * 1.1)
    out *= 0.30 / max(1e-9, np.abs(out).max())  # keep it in the background (about -10 dBFS peak)
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path

if __name__ == "__main__":
    import os
    os.makedirs("/home/claude/out", exist_ok=True)
    for v in range(4):
        make_track(7, v, f"/home/claude/out/music_test_{v}.wav")
    print("ok")
