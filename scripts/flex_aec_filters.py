#!/usr/bin/env python3
"""Read the reSpeaker Flex's AEC filters after letting the canceller adapt to white noise.

Plays white noise through the speaker for the number of seconds given as the second argument
(default 60; 0 skips playback), then reads the time-domain AEC filter for far end 0 and each
of the four microphones through Seeed's xvf_host.py special commands. The XVF3800 user guide
(XM-014888-PC v3.2.1, "Tuning the application") asks for the coefficients to stay below 0 dB
on all four microphones, with the peak close to 0 dB. Reports, per microphone, the peak tap in
dB and its time, the filter's frequency response, and how the filter's energy is spread over
its length (energy near the end suggests echo longer than the filter). Writes the raw
coefficients and the summary to report.json in the directory given as the first argument.
Changes no setting other than the read pointer; needs xvf_host.py, flex_double_talk_test.py
and flex_delay_measure.py beside it.
"""
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flex_delay_measure import noise_track, quiet
from flex_double_talk_test import DEVICE, sha256, write_stereo, xvf_host

AEC_RATE = 16000
PER_READ = 15
SPANS_MS = [(0, 4), (4, 16), (16, 64), (64, 128), (128, 192)]
BANDS_HZ = [(100, 300), (300, 1000), (1000, 2000), (2000, 4000), (4000, 7000)]


def read_filter(dev, mic):
    quiet(dev.write, "SPECIAL_CMD_AEC_FAR_MIC_INDEX", [0, mic])
    length = quiet(dev.read, "SPECIAL_CMD_AEC_FILTER_LENGTH")[0]
    taps = []
    for offset in range(0, length, PER_READ):
        quiet(dev.write, "SPECIAL_CMD_AEC_FILTER_COEFF_START_OFFSET", [offset])
        taps.extend(quiet(dev.read, "SPECIAL_CMD_AEC_FILTER_COEFFS"))
    return taps[:length]


def db(value):
    return round(10 * math.log10(value), 2) if value > 0 else None


def response(taps):
    """Power response (|H|^2) of the filter at each FFT bin up to Nyquist, by direct DFT."""
    n = len(taps)
    powers = []
    for k in range(n // 2 + 1):
        re = im = 0.0
        w = -2 * math.pi * k / n
        for i, h in enumerate(taps):
            re += h * math.cos(w * i)
            im += h * math.sin(w * i)
        powers.append(re * re + im * im)
    return powers


def summarise(taps):
    energy = [h * h for h in taps]
    total = sum(energy)
    peak = max(range(len(taps)), key=lambda i: abs(taps[i]))
    spread = {}
    for lo, hi in SPANS_MS:
        a, b = lo * AEC_RATE // 1000, hi * AEC_RATE // 1000
        spread[f"{lo}-{hi} ms"] = round(100 * sum(energy[a:b]) / total, 2) if total else None
    powers = response(taps)
    hz_per_bin = AEC_RATE / len(taps)
    bands = {}
    for lo, hi in BANDS_HZ:
        sel = [p for k, p in enumerate(powers) if lo <= k * hz_per_bin < hi]
        bands[f"{lo}-{hi} Hz"] = db(sum(sel) / len(sel))
    useful = [p for k, p in enumerate(powers) if 100 <= k * hz_per_bin < 7000]
    return {
        "peak_tap_db": db(taps[peak] ** 2),
        "peak_tap_ms": round(1000 * peak / AEC_RATE, 3),
        "response_max_db": db(max(useful)),
        "response_mean_db": db(sum(useful) / len(useful)),
        "response_by_band_db": bands,
        "energy_percent_by_time": spread,
    }


def main():
    out = Path(sys.argv[1])
    noise_seconds = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0
    out.mkdir(parents=True, exist_ok=True)
    report = {"date": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "noise_seconds": noise_seconds}
    if noise_seconds > 0:
        playback = out / "noise-track.wav"
        write_stereo(playback, noise_track(noise_seconds))
        report["aplay_exit"] = subprocess.run(["aplay", "-q", "-D", DEVICE, str(playback)]).returncode
        report["noise_track_sha256"] = sha256(playback)

    dev = xvf_host.find()
    try:
        report["settings"] = {name: list(quiet(dev.read, name)) for name in (
            "AEC_AECCONVERGED", "AUDIO_MGR_SYS_DELAY", "AUDIO_MGR_REF_GAIN", "AUDIO_MGR_MIC_GAIN",
            "AEC_AECEMPHASISONOFF", "AEC_FAR_EXTGAIN")}
        filters = {f"mic{mic}": read_filter(dev, mic) for mic in range(4)}
    finally:
        quiet(dev.write, "AEC_FILTER_CMD_ABORT", [0])
        dev.close()

    report["microphones"] = {name: summarise(taps) for name, taps in filters.items()}
    report["filters"] = filters
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "filters"}, indent=1))


if __name__ == "__main__":
    main()
