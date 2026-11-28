#!/usr/bin/env python3
"""Synthesize the Klivox a cappella choir ("aah") as a MIDI.js soundfont file.

Original work, no third-party audio. Each note is a small section of five singers:
additive glottal source (harmonics with a spectral tilt), per-singer detune, vibrato that
grows in after the attack, slow pitch drift, an "ah" vowel shaped by formant peaks that move
with the register, and a touch of breath noise through the same vowel.

Usage: python3 tools/make-choir.py sounds/voice_aah-mp3.js
"""
import base64, subprocess, sys, tempfile, os
import numpy as np

SR = 44100
DUR = 6.0
NAMES = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B']
rng = np.random.default_rng(7)


def key_name(m):
    return NAMES[m % 12] + str(m // 12 - 1)


def formants(f0):
    # "ah" for a low (male) and a high (female) section; blend by pitch
    lo = [(650, 80, 0), (1080, 90, -7), (2650, 120, -18), (2900, 130, -24), (3250, 140, -30)]
    hi = [(800, 80, 0), (1150, 90, -6), (2900, 120, -24), (3900, 130, -30), (4950, 140, -40)]
    x = np.clip((np.log2(f0) - np.log2(130)) / (np.log2(520) - np.log2(130)), 0, 1)
    return [(a[0] + (b[0] - a[0]) * x, a[1] + (b[1] - a[1]) * x, a[2] + (b[2] - a[2]) * x) for a, b in zip(lo, hi)]


def vowel_gain(freqs, fm, f0):
    g = np.zeros_like(freqs) + 10 ** (-42 / 20)
    for fc, bw, db in fm:
        bw = max(bw, f0 * 0.6)  # high voices: formants can't be narrower than the harmonic spacing
        g += 10 ** (db / 20) / (1 + ((freqs - fc) / (bw / 2)) ** 2)
    return g


def singer(f0, n):
    t = np.arange(n) / SR
    det = 2 ** (rng.uniform(-9, 9) / 1200)
    vib_rate = rng.uniform(4.9, 5.8)
    vib_depth = rng.uniform(14, 24) / 1200  # in octaves
    vib_env = np.clip((t - 0.35) / 0.9, 0, 1)
    vib = vib_depth * vib_env * np.sin(2 * np.pi * vib_rate * t + rng.uniform(0, 6.28))
    drift = np.cumsum(rng.normal(0, 1, n))
    drift = np.convolve(drift, np.ones(4410) / 4410, mode='same')
    drift = drift / (np.abs(drift).max() + 1e-9) * (5 / 1200)
    scoop = -(25 / 1200) * np.exp(-t / 0.08)  # a tiny scoop into the note
    f = f0 * det * 2 ** (vib + drift + scoop)
    phase = 2 * np.pi * np.cumsum(f) / SR
    fm = formants(f0)
    kmax = int(min(9000, SR / 2 - 500) / (f0 * 1.03))
    ks = np.arange(1, kmax + 1)
    amps = ks ** -1.15 * vowel_gain(ks * f0, fm, f0)
    out = np.zeros(n)
    for k, a in zip(ks, amps):
        out += a * np.sin(k * phase + rng.uniform(0, 6.28))
    # breath: white noise through the same vowel, quieter on the high notes
    spec = np.fft.rfft(rng.normal(0, 1, n))
    fr = np.fft.rfftfreq(n, 1 / SR)
    spec *= vowel_gain(fr, fm, f0) * (fr > 300)
    out += np.fft.irfft(spec, n) * 0.012
    # each singer breathes in a little differently
    onset = rng.uniform(0, 0.05)
    out *= np.clip((t - onset) / rng.uniform(0.18, 0.3), 0, 1) ** 1.5
    return out


def note(m):
    f0 = 440 * 2 ** ((m - 69) / 12)
    n = int(SR * DUR)
    t = np.arange(n) / SR
    x = sum(singer(f0, n) for _ in range(5))
    swell = 1 + 0.08 * np.sin(np.pi * np.clip(t / DUR, 0, 1))
    tail = np.clip((DUR - t) / 0.6, 0, 1)
    x = x * swell * tail
    return x / (np.abs(x).max() + 1e-9) * 0.7


def mp3(x):
    with tempfile.TemporaryDirectory() as d:
        w = os.path.join(d, 'a.f32'); o = os.path.join(d, 'a.mp3')
        x.astype('<f4').tofile(w)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', w,
                        '-codec:a', 'libmp3lame', '-b:a', '64k', o], check=True)
        return base64.b64encode(open(o, 'rb').read()).decode()


def main(path):
    keys = list(range(33, 97, 3))  # A1 .. C7 every minor third, like the organ
    parts = []
    for m in keys:
        parts.append('"%s": "data:audio/mp3;base64,%s"' % (key_name(m), mp3(note(m))))
        print(key_name(m), file=sys.stderr)
    js = ('if (typeof MIDI === "undefined") var MIDI = {};\n'
          'if (typeof MIDI.Soundfont === "undefined") MIDI.Soundfont = {};\n'
          '/* A cappella choir "aah" synthesized for Klivox (additive voices with formants, tools/make-choir.py). '
          'Original work, no third-party audio. */\n'
          'MIDI.Soundfont.voice_aah = {' + ', '.join(parts) + '};\n')
    open(path, 'w').write(js)


if __name__ == '__main__':
    main(sys.argv[1])
