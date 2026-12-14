"""Synthesize a short, cheerful, original background track (royalty-free: made from scratch)."""
import numpy as np, wave, sys

SR = 44100
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 23.0
BPM = 112
beat = 60 / BPM
N = int(SR * DUR)
out = np.zeros(N)

def note_hz(n):  # midi
    return 440 * 2 ** ((n - 69) / 12)

def pluck(freq, dur, amp=0.3, bright=1.0):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-t * 6) * np.minimum(1, t * 400)
    s = (np.sin(2*np.pi*freq*t) + 0.35*bright*np.sin(4*np.pi*freq*t) + 0.12*bright*np.sin(6*np.pi*freq*t))
    return amp * env * s

def bass(freq, dur, amp=0.32):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-t * 3.5) * np.minimum(1, t * 200)
    return amp * env * (np.sin(2*np.pi*freq*t) + 0.2*np.sin(4*np.pi*freq*t))

def hat(amp=0.05):
    t = np.arange(int(SR * 0.05)) / SR
    rng = np.random.default_rng(1)
    n = rng.standard_normal(len(t))
    n = np.diff(n, prepend=0)  # high-passish
    return amp * n * np.exp(-t * 90)

def kick(amp=0.45):
    t = np.arange(int(SR * 0.25)) / SR
    f = 50 + 90 * np.exp(-t * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return amp * np.sin(ph) * np.exp(-t * 14)

def add(sig, at):
    i = int(at * SR)
    if i >= N: return
    j = min(N, i + len(sig))
    out[i:j] += sig[:j - i]

# C major, I - V - vi - IV  (C, G, Am, F), one chord per bar (4 beats)
chords = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]
melody_pat = [  # (beat offset, scale-degree midi offset from chord root top)
    0, 2, 1, 2, 0, 2, 1, 2,
]
lead = [72, 76, 79, 76, 74, 76, 72, 74,   71, 74, 79, 74, 71, 74, 76, 74,
        72, 76, 81, 76, 72, 76, 79, 76,   72, 77, 81, 77, 76, 74, 72, 74]
bar = 0
tpos = 0.0
step = 0
while tpos < DUR:
    root, tri = chords[bar % 4]
    for b in range(4):
        tb = tpos + b * beat
        add(kick(0.38 if b in (0, 2) else 0.0), tb) if b in (0, 2) else None
        add(bass(note_hz(root), beat * 0.95), tb)
        add(hat(0.04), tb + beat / 2)
        # chord stabs on off-beats
        for n in tri:
            add(pluck(note_hz(n), beat * 0.6, 0.06, 0.5), tb + beat / 2)
    # lead eighth notes
    for k in range(8):
        n = lead[(bar % 4) * 8 + k]
        add(pluck(note_hz(n), beat * 0.9, 0.11, 1.0), tpos + k * beat / 2)
    tpos += 4 * beat
    bar += 1

# fade in/out
fi = int(0.3 * SR); fo = int(1.5 * SR)
out[:fi] *= np.linspace(0, 1, fi)
out[-fo:] *= np.linspace(1, 0, fo)
out = out / np.max(np.abs(out)) * 0.5  # leave headroom; music sits under nothing (no voice)

st = np.stack([out, out], axis=1)
pcm = (st * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes())
