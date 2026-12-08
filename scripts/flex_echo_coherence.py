"""Coherence between the reference (right) and one microphone (left) in a System Delay capture.

Magnitude-squared coherence bounds what any linear echo canceller can remove: the part of the
mic signal not coherent with the reference cannot be predicted from it. Prints, per band, the
coherence and the best linear echo reduction it allows, plus a broadband figure weighted by
the mic's power. Usage: flex_echo_coherence.py capture.wav [nperseg], on a flex_delay_measure.py capture.
Needs numpy.
"""
import sys
import wave

import numpy as np

path = sys.argv[1]
nperseg = int(sys.argv[2]) if len(sys.argv) > 2 else 2048
with wave.open(path) as w:
    frames = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
mic, ref = frames[0::2][::3], frames[1::2][::3]  # 48 kHz capture of 16 kHz data
rate = 16000

# Noise span: 100 ms blocks of the reference more than 20 dB above its quietest block.
block = rate // 10
energy = np.array([np.mean(ref[i:i + block] ** 2) for i in range(0, len(ref) - block, block)])
active = np.nonzero(energy > energy.min() * 100 + 1e-9)[0]
start, end = (active[0] + 5) * block, (active[-1] - 4) * block  # trim 0.5 s each side
mic, ref = mic[start:end], ref[start:end]

window = np.hanning(nperseg)
step = nperseg // 2
pxx = pyy = pxy = 0
count = 0
for i in range(0, len(mic) - nperseg + 1, step):
    x = np.fft.rfft(ref[i:i + nperseg] * window)
    y = np.fft.rfft(mic[i:i + nperseg] * window)
    pxx = pxx + np.abs(x) ** 2
    pyy = pyy + np.abs(y) ** 2
    pxy = pxy + x * np.conj(y)
    count += 1
coh = np.abs(pxy) ** 2 / (pxx * pyy)
freqs = np.fft.rfftfreq(nperseg, 1 / rate)

print(f"{path.split('/')[-2]}/{path.split('/')[-1]}: {(end - start) / rate:.1f} s, {count} segments of {nperseg}")
for lo, hi in ((100, 300), (300, 1000), (1000, 2000), (2000, 4000), (4000, 7000)):
    band = (freqs >= lo) & (freqs < hi)
    c = np.sum(coh[band] * pyy[band]) / np.sum(pyy[band])
    print(f"  {lo:>5}-{hi:<5} Hz  coherence {c:.3f}  linear limit {-10 * np.log10(max(1 - c, 1e-6)):5.1f} dB"
          f"  mic share {100 * np.sum(pyy[band]) / np.sum(pyy[(freqs >= 100) & (freqs < 7000)]):4.1f}%")
band = (freqs >= 100) & (freqs < 7000)
limit = 10 * np.log10(np.sum(pyy[band]) / np.sum((1 - coh[band]) * pyy[band]))
print(f"  broadband linear limit {limit:.1f} dB")
