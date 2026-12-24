"""Every sound of the kit was made by this code, so it is free to use. No downloads.
The finished files are in kit/sounds/, so you only need this to make new ones (it runs in Blender's Python, which brings numpy):
    blender -b --factory-startup -P kit/sound.py -- all                 make kit/sounds/ again
    blender -b --factory-startup -P kit/sound.py -- one whoosh 3 a.wav   one sound; another number is another take
    blender -b --factory-startup -P kit/sound.py -- music warm 12 a.wav  another tune: sneaky, warm or lofi
"""
import subprocess, sys, wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RATE = 48000


def secs(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def tone(freq, seconds):
    """Sine whose pitch may change over time (freq: number or array of the same length)."""
    n = int(seconds * RATE)
    return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(freq, n)) / RATE)


def fall(seconds, speed):
    t = secs(seconds)
    return np.exp(-t * speed) * np.minimum(1, t / 0.002)


def noise(r, seconds, low=20.0, high=20000.0):
    """Noise limited to a band."""
    n = int(seconds * RATE)
    spec = np.fft.rfft(r.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / RATE)
    spec *= 1 / (1 + (low / np.maximum(f, 1e-3)) ** 4) / (1 + (f / high) ** 4)
    x = np.fft.irfft(spec, n)
    return x / (np.abs(x).max() + 1e-9)


def room(x, r, wet=0.18, seconds=0.5):
    """A small room around a sound."""
    tail = noise(r, seconds, 300, 6000) * fall(seconds, 9)
    size = 1 << int(np.ceil(np.log2(len(x) + len(tail))))
    y = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(tail, size), size)[: len(x) + len(tail)]
    y *= wet * np.abs(x).max() / (np.abs(y).max() + 1e-9)
    y[: len(x)] += x
    return y


def whoosh(r, s=0.55):
    s *= r.uniform(0.85, 1.2)
    t = secs(s)
    mid = t / s
    body = noise(r, s, 150, 600) * (1 - mid) + noise(r, s, 500, 2400) * mid
    return body * np.sin(np.pi * mid ** r.uniform(0.7, 1.1)) ** 2


def hit(r):
    """A round comic bump: low drop, soft knock and a little debris."""
    s = 0.6
    low = tone(np.geomspace(r.uniform(150, 190), 60, int(s * RATE)), s) * fall(s, 9)
    knock = noise(r, s, 300, 2000) * fall(s, 35)
    debris = noise(r, s, 800, 2500) * fall(s, 7) * (r.random(int(s * RATE)) > 0.99) * 2
    return room(low + 0.3 * knock + 0.1 * debris, r)


def thud(r):
    s = 0.5
    return room(tone(np.geomspace(r.uniform(95, 120), 55, int(s * RATE)), s) * fall(s, 12) + 0.15 * noise(r, s, 60, 400) * fall(s, 30), r, 0.12)


def pop(r):
    s = 0.12
    return tone(np.geomspace(r.uniform(300, 420), r.uniform(900, 1300), int(s * RATE)), s) * fall(s, 30)


def tick(r):
    s = 0.07
    return tone(r.uniform(900, 1400), s) * fall(s, 60) + 0.15 * noise(r, s, 1000, 3000) * fall(s, 120)


def riser(r):
    s = r.uniform(1.0, 1.4)
    t = secs(s)
    pitch = np.geomspace(180, r.uniform(600, 850), len(t)) * (1 + 0.012 * np.sin(2 * np.pi * 6 * t))
    return (tone(pitch, s) + 0.25 * noise(r, s, 500, 2500)) * (t / s) ** 1.5 * np.minimum(1, (s - t) / 0.15)


def sparkle(r):
    s = 1.0
    out = np.zeros(int(s * RATE))
    for i, semi in enumerate(r.permutation([0, 4, 7, 12, 16, 19])):
        at = int((0.06 * i + r.uniform(0, 0.02)) * RATE)
        note = tone(1047 * 2 ** (semi / 12), 0.45) * fall(0.45, 11)
        out[at : at + len(note)] += note[: len(out) - at]
    return room(out, r, 0.25)


def boing(r):
    s = 0.8
    t = secs(s)
    pitch = r.uniform(140, 200) * (1 + 0.7 * np.exp(-t * 3) * np.sin(2 * np.pi * r.uniform(13, 17) * t))
    return (tone(pitch, s) + 0.4 * tone(pitch * 2, s)) * fall(s, 5)


def swipe(r):
    """Paper or cloth going past."""
    s = r.uniform(0.25, 0.35)
    t = secs(s)
    return noise(r, s, 700, 2600) * np.sin(np.pi * t / s) ** 2


def drop(r):
    """Slide whistle going down."""
    s = r.uniform(0.9, 1.2)
    t = secs(s)
    pitch = np.geomspace(r.uniform(900, 1100), 300, len(t)) * (1 + 0.015 * np.sin(2 * np.pi * 6 * t))
    return (tone(pitch, s) + 0.04 * noise(r, s, 800, 2500)) * np.minimum(1, t / 0.08) * np.minimum(1, (s - t) / 0.2)


def ding(r):
    s = 1.3
    f = r.uniform(750, 950)
    return room(sum(a * tone(f * k, s) * fall(s, 3 + 2 * i) for i, (k, a) in enumerate([(1, 1), (2.76, 0.2), (5.4, 0.05)])), r, 0.12)


def place(out, at, sound, level=1.0):
    i = int(at * RATE)
    if i < len(out):
        out[i : i + len(sound)] += level * sound[: len(out) - i]


def shape(s, attack=0.02, release=0.08):
    t = secs(s)
    return np.minimum(1, t / attack) * np.minimum(1, (s - t) / release)


def wahwah(r):
    out = np.zeros(int(1.8 * RATE))
    root = r.uniform(290, 320)
    for i, (at, s) in enumerate(((0, 0.3), (0.32, 0.3), (0.64, 0.3), (0.96, 0.75))):
        f = root * 2 ** (-i / 12) * (1 + 0.02 * np.sin(2 * np.pi * 6 * secs(s)) * (i == 3))
        t = secs(s)
        note = tone(f, s) + 0.5 * tone(f * 2, s) * np.sin(np.pi * t / s) + 0.25 * tone(f * 3, s) * np.sin(np.pi * t / s) ** 2
        place(out, at, note * shape(s, 0.04, 0.09))
    return room(out, r, 0.15)


def pluck(r, freq, seconds, bright):
    """Karplus-Strong string: a short burst of noise that keeps averaging itself."""
    n, period = int(seconds * RATE), max(2, int(round(RATE / freq)))
    ring = noise(r, max((period + 2) / RATE, 0.01), 60, bright)[:period]
    out = np.empty(n + period)
    for start in range(0, n, period):
        out[start : start + period] = ring
        ring = 0.4975 * (ring + np.roll(ring, 1))
    t = secs(seconds)
    return out[:n] * np.minimum(1, (seconds - t) / 0.02)


# beats per minute, root (MIDI), chords as (offset from root, minor), swing, brightness, drum level
MOODS = dict(
    sneaky=(92, 57, [(0, True), (5, True), (7, False), (0, True)], 0.16, 1600, 0.1),
    warm=(76, 60, [(0, False), (-3, True), (5, False), (7, False)], 0.0, 2000, 0.04),
    lofi=(72, 58, [(0, False), (-3, True), (2, True), (-5, False)], 0.2, 1500, 0.08),
)


def music(r, mood, seconds):
    bpm, root, chords, swing, bright, drums = MOODS[mood]
    root += int(r.integers(-2, 3))
    beat = 60 / bpm
    out = np.zeros(int(seconds * RATE) + 2 * RATE)

    def add(at, sound, level):
        i = int(at * RATE)
        if i < len(out):
            out[i : i + len(sound)] += level * sound[: len(out) - i]

    def note(midi):
        return 440 * 2 ** ((midi - 69) / 12)

    step, degree = 0, 2
    while step * beat / 2 < seconds:
        at = step * beat / 2 + (swing * beat if step % 2 else 0)
        offset, minor = chords[(step // 8) % len(chords)]
        triad = [offset, offset + (3 if minor else 4), offset + 7, offset + 12]
        if step % 2 == 0:  # bass walks root and fifth
            add(at, pluck(r, note(root + offset - 24 + (7 if step % 4 else 0)), beat * 0.9, 900), 0.9)
        if step % 4 == 2:  # chord stabs on the off beat
            for semi in triad[:3]:
                add(at + r.uniform(0, 0.012), pluck(r, note(root + semi - 12), beat * 0.6, bright), 0.25)
        degree = int(np.clip(degree + r.integers(-2, 3), 0, 3))  # the tune moves by small steps
        if r.random() < 0.62 or step % 8 == 0:
            add(at, pluck(r, note(root + triad[degree] + 12), beat * 0.8, bright), 0.55)
        if step % 2:
            add(at, noise(r, 0.06, 1500, 3000) * fall(0.06, 70), drums)
        if step % 8 == 4:
            add(at, tone(np.geomspace(120, 60, int(0.18 * RATE)), 0.18) * fall(0.18, 18), drums * 1.6)
        step += 1
    out = room(out, r, 0.14, 0.7)[: int(seconds * RATE)]
    t = secs(seconds)[: len(out)]
    return out * np.minimum(1, (seconds - t) / min(1.2, seconds / 3))


def soften(x, cutoff):
    """Take the sharp highs away without moving the sound in time."""
    pad = RATE // 20
    spec = np.fft.rfft(np.r_[np.zeros(pad), x, np.zeros(pad)])
    f = np.fft.rfftfreq(len(x) + 2 * pad, 1 / RATE)
    return np.fft.irfft(spec / (1 + (f / cutoff) ** 6), len(x) + 2 * pad)[pad : pad + len(x)]


def step(r):
    return tone(np.geomspace(r.uniform(130, 170), 70, int(0.12 * RATE)), 0.12) * fall(0.12, 30) + 0.35 * noise(r, 0.12, 300, 1800) * fall(0.12, 45)


def gulp(r):
    s = 0.22
    return tone(np.geomspace(r.uniform(330, 380), 120, int(s * RATE)), s) * shape(s, 0.02, 0.05) + 0.25 * tone(np.geomspace(700, 200, int(s * RATE)), s) * fall(s, 22)


def crunch(r):
    out = np.zeros(int(0.5 * RATE))
    for at in np.sort(r.uniform(0, 0.32, 9)):
        place(out, at, noise(r, 0.06, 400, 3200) * fall(0.06, 60), r.uniform(0.4, 1))
    return out


EFFECTS = dict(gulp=gulp, crunch=crunch, whoosh=whoosh, hit=hit, thud=thud, pop=pop, tick=tick, riser=riser, sparkle=sparkle, boing=boing, swipe=swipe, drop=drop, ding=ding, wahwah=wahwah, step=step)


def effect(name, seed=1):
    if name not in EFFECTS:
        raise SystemExit(f'No sound "{name}". Sounds: ' + ", ".join(EFFECTS))
    x = soften(EFFECTS[name](np.random.default_rng(seed)), 5000)
    return 0.45 * x / (np.abs(x).max() + 1e-9)


def tune(mood, seed, seconds=90):
    x = soften(music(np.random.default_rng(seed), mood, seconds), 4000)
    return 0.6 * x / np.abs(x).max()


def write(path, x):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1 :]
    if a[0] == "one":
        write(a[3], effect(a[1], int(a[2])))
    elif a[0] == "music":
        write(a[3], tune(a[1], int(a[2])))
    else:  # three takes of every effect and one minute and a half of every tune, packed small by FFmpeg
        d = ROOT / "kit/sounds"
        d.mkdir(exist_ok=True)
        jobs = [(f"{n}_{k}", lambda n=n, k=k: effect(n, k), ["-c:a", "flac"], "flac") for n in EFFECTS for k in (1, 2, 3)]
        jobs += [(f"music_{m}", lambda m=m: tune(m, 7), ["-c:a", "aac", "-b:a", "80k"], "m4a") for m in MOODS]
        for name, make, codec, ext in jobs:
            write(d / "tmp.wav", make())
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(d / "tmp.wav"), *codec, str(d / f"{name}.{ext}")], check=True)
        (d / "tmp.wav").unlink()
