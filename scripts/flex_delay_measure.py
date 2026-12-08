#!/usr/bin/env python3
"""Measure the reSpeaker Flex echo-path delay of each microphone against the AEC reference.

Follows the XVF3800 user guide's System Delay procedure (XM-014888-PC v3.2.1, "Tuning the
application"): capture left = microphone with gain and delay (category 3), right = reference
with delay (category 5), white noise played through the speaker. Cross-correlation gives the
lag of each microphone behind the reference, in 16 kHz samples. The guide asks for a positive
lag (causal) of at most 40 samples, and for the microphone to stay at least 6 dB below the
reference. Routing is changed temporarily and restored to the values read at the start.
Needs xvf_host.py and flex_double_talk_test.py beside it; writes into the directory given
as the only argument.
"""
import array
import contextlib
import io
import json
import operator
import os
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flex_double_talk_test import (RATE, levels, play_and_record, read_channels, sha256,
                                   write_stereo, xvf_host)

NOISE_START = 1.0
NOISE_SECONDS = 5.0
RECORD_SECONDS = 9
NOISE_RMS_DBFS = -20.0
# The XVF3800 processes at 16 kHz; the 48 kHz capture is upsampled, so every third sample is
# a 16 kHz sample.
DECIMATE = 3
# AUDIO_MGR_SYS_DELAY's valid range, so any correctable lag is inside the search.
LAGS = range(-64, 257)
ANALYSIS_SECONDS = 2.0


def noise_track(noise_seconds=NOISE_SECONDS):
    """White noise from NOISE_START for noise_seconds, then one second of silence."""
    rms = 32768 * 10 ** (NOISE_RMS_DBFS / 20)
    rng = random.Random(0)
    track = array.array("h", bytes(2 * int((NOISE_START + noise_seconds + 1.0) * RATE)))
    start = int(NOISE_START * RATE)
    for i in range(int(noise_seconds * RATE)):
        track[start + i] = max(-32767, min(32767, int(rng.gauss(0.0, rms))))
    return track


def best_lag(mic, ref):
    """Lag in samples by which mic trails ref, and the normalised correlation at that lag."""
    n = len(mic) - LAGS.stop + LAGS.start
    best = None
    for lag in LAGS:
        start = LAGS.stop
        value = sum(map(operator.mul, mic[start:start + n], ref[start - lag:start - lag + n]))
        if best is None or value > best[1]:
            best = (lag, value)
    energy = (sum(s * s for s in mic[LAGS.stop:LAGS.stop + n])
              * sum(s * s for s in ref[LAGS.stop - best[0]:LAGS.stop - best[0] + n])) ** 0.5
    return best[0], round(best[1] / energy, 3) if energy else None


def quiet(call, *args):
    with contextlib.redirect_stdout(io.StringIO()):
        return call(*args)


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    playback = out / "noise-track.wav"
    write_stereo(playback, noise_track())

    dev = xvf_host.find()
    original = {name: list(quiet(dev.read, name)) for name in ("AUDIO_MGR_OP_L", "AUDIO_MGR_OP_R")}
    sys_delay = list(quiet(dev.read, "AUDIO_MGR_SYS_DELAY"))
    results = {}
    try:
        for mic in range(4):
            quiet(dev.write, "AUDIO_MGR_OP_L", [3, mic])
            quiet(dev.write, "AUDIO_MGR_OP_R", [5, 0])
            capture = out / f"capture-mic{mic}.wav"
            offset, play_status, rec_status = play_and_record(playback, capture, RECORD_SECONDS)
            left, right = read_channels(capture)
            a = int((NOISE_START + offset + 0.5) * RATE)
            b = int((NOISE_START + offset + NOISE_SECONDS - 0.5) * RATE)
            mic_levels, ref_levels = levels(left[a:b]), levels(right[a:b])
            span = int((ANALYSIS_SECONDS * RATE) // DECIMATE) + LAGS.stop - LAGS.start
            lag, correlation = best_lag(left[a:b:DECIMATE][:span], right[a:b:DECIMATE][:span])
            results[f"mic{mic}"] = {
                "lag_samples_16k": lag,
                "normalised_correlation": correlation,
                "mic": mic_levels,
                "reference": ref_levels,
                "mic_minus_reference_db": round(mic_levels["rms_dbfs"] - ref_levels["rms_dbfs"], 2),
                "exit_status": {"aplay": play_status, "arecord": rec_status},
                "capture_sha256": sha256(capture),
            }
    finally:
        for name, value in original.items():
            quiet(dev.write, name, value)
        restored = {name: list(quiet(dev.read, name)) for name in original}
        dev.close()

    report = {
        "date": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "procedure": "XVF3800 user guide v3.2.1 System Delay: left (3, mic), right (5, 0), white noise",
        "noise": f"{NOISE_SECONDS:g} s white noise at {NOISE_RMS_DBFS:g} dBFS RMS from {NOISE_START:g} s",
        "audio_mgr_sys_delay": sys_delay,
        "routing_before": original,
        "routing_restored": restored,
        "microphones": results,
        "noise_track_sha256": sha256(playback),
    }
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
