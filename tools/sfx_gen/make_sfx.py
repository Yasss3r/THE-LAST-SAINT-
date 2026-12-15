"""
THE LAST SAINT - first-pass sound effects, synthesized from scratch.

No samples: every sound is built from noise, sine waves and simple filters,
so they are 100% original and can be regenerated or tweaked at any time.
They are PLACEHOLDER-QUALITY but tuned to the game's mood (metal, bells, stone).

Run from the project root:
    python tools/sfx_gen/make_sfx.py
Outputs WAV files (22 kHz, mono, 16-bit) to assets/audio/sfx/.
"""
import wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/audio/sfx"
SR = 22050
rng = np.random.default_rng(7)


def t(dur):
    return np.arange(int(SR * dur)) / SR


def noise(dur):
    return rng.uniform(-1, 1, int(SR * dur))


def band(sig, lo, hi):
    """Band-pass by zeroing FFT bins outside [lo, hi] Hz (with soft edges)."""
    spec = np.fft.rfft(sig)
    f = np.fft.rfftfreq(len(sig), 1 / SR)
    mask = np.clip((f - lo * 0.7) / (lo * 0.3 + 1e-9), 0, 1) * np.clip((hi * 1.3 - f) / (hi * 0.3), 0, 1)
    return np.fft.irfft(spec * mask, len(sig))


def sweep_band(sig, f0, f1, width=0.6, chunks=24):
    """Band-pass whose centre moves from f0 to f1 over the sound (a 'whoosh')."""
    out = np.zeros_like(sig)
    n = len(sig)
    win = np.hanning(2 * (n // chunks) + 1)
    hop = n // chunks
    for k in range(chunks):
        c = f0 + (f1 - f0) * k / max(chunks - 1, 1)
        a = max(0, k * hop - hop)
        b = min(n, a + len(win))
        seg = band(sig[a:b], c * (1 - width), c * (1 + width))
        out[a:b] += seg * win[: b - a]
    return out


def env(n, attack, decay_time, curve=4.0):
    x = np.arange(n) / SR
    a = np.clip(x / max(attack, 1e-4), 0, 1)
    d = np.exp(-np.maximum(x - attack, 0) * curve / max(decay_time, 1e-4))
    return a * d


def sine(freqs, dur, decays, amps, detune=0.0):
    x = t(dur)
    out = np.zeros_like(x)
    for f, d, a in zip(freqs, decays, amps):
        beat = 1 + detune * np.sin(2 * np.pi * 2.3 * x)
        out += a * np.sin(2 * np.pi * f * x * beat) * np.exp(-x / d)
    return out


def pitched_thump(dur, f0, f1, decay):
    x = t(dur)
    freq = f1 + (f0 - f1) * np.exp(-x * 30)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    return np.sin(phase) * np.exp(-x / decay)


def reverb(sig, room=0.35, tail=1.2):
    """Tiny cathedral: a few feedback delays (Schroeder-style combs)."""
    pad = np.concatenate([sig, np.zeros(int(SR * tail))])
    out = pad.copy()
    for ms, g in ((29.7, 0.77), (37.1, 0.74), (41.1, 0.72), (43.7, 0.7)):
        d = int(SR * ms / 1000)
        y = pad.copy()
        for i in range(d, len(y)):
            y[i] += g * y[i - d]
        out += room * 0.25 * y
    return out


def fade_tail(sig, ms=30):
    n = int(SR * ms / 1000)
    sig[-n:] *= np.linspace(1, 0, n)
    return sig


def save(name, sig, gain=0.8):
    sig = np.asarray(sig, dtype=float)
    sig = fade_tail(sig)
    peak = np.max(np.abs(sig)) or 1.0
    data = (sig / peak * gain * 32767).astype(np.int16)
    OUT.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    print(f"  {name}.wav  {len(sig) / SR:.2f}s")


# --- sword ------------------------------------------------------------------
def swing(dur, f0, f1, gain):
    n = noise(dur)
    s = sweep_band(n, f0, f1, 0.5) * env(len(n), dur * 0.35, dur * 0.5, 3)
    return s * gain


def make_all():
    save("swing_light", swing(0.17, 900, 2600, 1.0), 0.55)
    save("swing_heavy", swing(0.34, 350, 1500, 1.0) + 0.3 * pitched_thump(0.34, 90, 50, 0.1), 0.7)
    save("dodge", swing(0.16, 500, 1100, 1.0), 0.4)

    # flesh hit: a low thump + a wet, crunchy noise burst
    n = noise(0.2)
    hit = 0.9 * pitched_thump(0.2, 160, 55, 0.05) + 0.6 * band(n, 300, 1800) * env(len(n), 0.002, 0.06)
    crunch = (rng.random(len(n)) > 0.985) * rng.uniform(-1, 1, len(n)) * env(len(n), 0.001, 0.05)
    save("hit_flesh", hit + 0.5 * crunch, 0.8)

    n = noise(0.45)
    heavy = 1.0 * pitched_thump(0.45, 120, 38, 0.12) + 0.6 * band(n, 150, 1400) * env(len(n), 0.003, 0.12)
    save("hit_heavy", reverb(heavy, 0.2, 0.4), 0.9)

    # PARRY: the signature sound - a bright, ringing, inharmonic clang with a hall tail
    x = t(0.9)
    ring = sine([1180, 2738, 4580, 6600, 8380], 0.9, [0.35, 0.22, 0.12, 0.07, 0.05],
                [1.0, 0.6, 0.45, 0.3, 0.2], detune=0.002)
    click = band(noise(0.9), 2500, 9000) * env(len(x), 0.0005, 0.012)
    save("parry", reverb(ring + 1.5 * click, 0.45, 0.9), 0.85)

    # block: duller, lower metal, short
    x = t(0.35)
    clank = sine([420, 880, 1390], 0.35, [0.08, 0.05, 0.03], [1.0, 0.5, 0.3])
    thud = pitched_thump(0.35, 140, 70, 0.05)
    save("block", clank + 0.8 * thud + 0.4 * band(noise(0.35), 500, 3000) * env(len(x), 0.001, 0.03), 0.75)

    # guard broken: block + a cracking, falling tone
    x = t(0.6)
    crack = band(noise(0.6), 200, 2500) * env(len(x), 0.001, 0.15)
    save("guard_break", reverb(crack + sine([330, 495], 0.6, [0.15, 0.1], [1, 0.6]) +
                               pitched_thump(0.6, 110, 40, 0.15), 0.3, 0.5), 0.85)

    # player hurt: muffled thump through cloth
    n = noise(0.25)
    save("player_hurt", pitched_thump(0.25, 130, 50, 0.07) + 0.5 * band(n, 120, 700) * env(len(n), 0.002, 0.08), 0.8)

    # enemy death: a low, falling moan with breath
    x = t(1.0)
    freq = 95 - 35 * x + 3 * np.sin(2 * np.pi * 5 * x)
    moan = np.sin(2 * np.pi * np.cumsum(freq) / SR) * env(len(x), 0.08, 0.7, 2.5)
    breath = band(noise(1.0), 200, 900) * env(len(x), 0.05, 0.5, 3)
    save("enemy_death", reverb(moan + 0.5 * breath, 0.3, 0.6), 0.7)

    # player death: a single cathedral bell toll (hum, prime, minor third, fifth, octave...)
    f = 196.0
    bell = sine([f * 0.5, f, f * 1.19, f * 1.5, f * 2.0, f * 2.5, f * 2.98],
                3.2, [2.4, 1.9, 1.3, 1.0, 0.8, 0.5, 0.35], [0.6, 1.0, 0.5, 0.35, 0.4, 0.2, 0.15], detune=0.0015)
    strike = band(noise(3.2), 800, 5000) * env(int(SR * 3.2), 0.001, 0.02)
    save("player_death", reverb(bell + strike, 0.5, 1.5), 0.85)

    # enemy telegraph: the pilgrim's little handbell
    tell = sine([1560, 4210, 7950], 0.6, [0.25, 0.12, 0.05], [1, 0.4, 0.2], detune=0.003)
    save("telegraph", reverb(tell, 0.3, 0.4), 0.5)

    # faith gained: a soft shimmer of three chimes
    x = t(0.9)
    shimmer = np.zeros_like(x)
    for k, fr in enumerate((1318.5, 1760.0, 2637.0)):
        start = int(SR * 0.07 * k)
        seg = sine([fr, fr * 2.01], 0.9 - 0.07 * k, [0.3, 0.15], [1, 0.3])
        shimmer[start:start + len(seg)] += seg[: len(x) - start]
    save("faith", reverb(shimmer, 0.4, 0.6), 0.45)

    # charge ready: a rising tone ending in a chime
    x = t(0.45)
    rise = np.sin(2 * np.pi * np.cumsum(300 + 900 * x) / SR) * env(len(x), 0.3, 0.1, 6) * 0.5
    save("charge_ready", reverb(rise + sine([1760, 3520], 0.45, [0.2, 0.1], [0.6, 0.2]), 0.3, 0.4), 0.5)

    # ground slam (charged attack): deep boom + rubble
    n = noise(0.8)
    boom = pitched_thump(0.8, 90, 28, 0.25) + 0.7 * band(n, 60, 900) * env(len(n), 0.005, 0.3, 3)
    rubble = (rng.random(len(n)) > 0.993) * rng.uniform(-1, 1, len(n)) * env(len(n), 0.05, 0.4, 3)
    save("ground_slam", reverb(boom + 0.8 * band(rubble, 300, 4000), 0.3, 0.6), 0.95)

    # enemy notices the player: a dry, rattling breath
    n = noise(0.5)
    rattle = band(n, 250, 1200) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 22 * t(0.5)))) * env(len(n), 0.05, 0.3, 3)
    save("enemy_alert", rattle, 0.5)


if __name__ == "__main__":
    make_all()
