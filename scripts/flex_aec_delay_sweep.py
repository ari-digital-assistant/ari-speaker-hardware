#!/usr/bin/env python3
"""Measure the reSpeaker Flex's echo reduction at several AUDIO_MGR_SYS_DELAY values.

For each delay: capture left = mic 0 with gain and delay (category 3), right = mic 0's AEC
residual (category 7 with AEC_ASROUTONOFF 0), and white noise through the speaker. The first
part of the noise lets the AEC adapt to the new delay; the last seconds are measured. Echo
reduction is left minus right in dB; the silence before the noise gives the residual path's
own offset. Every setting touched is restored to the value read at the start; nothing is
saved to flash. Needs xvf_host.py, flex_double_talk_test.py and flex_delay_measure.py beside
it; writes into the directory given as the only argument.
"""
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flex_delay_measure import NOISE_START, noise_track, quiet
from flex_double_talk_test import (RATE, levels, play_and_record, read_channels, sha256,
                                   write_stereo, xvf_host)

DELAYS = [12, 0, -16, -32, -48]
NOISE_SECONDS = 20.0
MEASURED_SECONDS = 5.0
SETTINGS = ("AUDIO_MGR_SYS_DELAY", "AEC_ASROUTONOFF", "AUDIO_MGR_OP_L", "AUDIO_MGR_OP_R")


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    playback = out / "noise-track.wav"
    write_stereo(playback, noise_track(NOISE_SECONDS))
    record_seconds = int(NOISE_START + NOISE_SECONDS + 3)

    dev = xvf_host.find()
    original = {name: list(quiet(dev.read, name)) for name in SETTINGS}
    results = {}
    try:
        quiet(dev.write, "AEC_ASROUTONOFF", [0])
        quiet(dev.write, "AUDIO_MGR_OP_L", [3, 0])
        quiet(dev.write, "AUDIO_MGR_OP_R", [7, 0])
        for delay in DELAYS:
            quiet(dev.write, "AUDIO_MGR_SYS_DELAY", [delay])
            capture = out / f"capture-delay{delay}.wav"
            offset, play_status, rec_status = play_and_record(playback, capture, record_seconds)
            mic, residual = read_channels(capture)
            end = int((NOISE_START + offset + NOISE_SECONDS - 0.25) * RATE)
            start = end - int(MEASURED_SECONDS * RATE)
            silent = slice(int((offset + 0.1) * RATE), int((offset + NOISE_START - 0.1) * RATE))
            before, after = levels(mic[start:end]), levels(residual[start:end])
            per_second = []
            for s in range(int(NOISE_SECONDS)):
                a = int((NOISE_START + offset + s) * RATE)
                b = a + RATE
                per_second.append(round(levels(mic[a:b])["rms_dbfs"] - levels(residual[a:b])["rms_dbfs"], 1))
            results[str(delay)] = {
                "echo_reduction_db": round(before["rms_dbfs"] - after["rms_dbfs"], 2),
                "silence_offset_db": round(levels(mic[silent])["rms_dbfs"]
                                           - levels(residual[silent])["rms_dbfs"], 2),
                "mic_input": before,
                "aec_residual": after,
                "reduction_per_second_db": per_second,
                "exit_status": {"aplay": play_status, "arecord": rec_status},
                "capture_sha256": sha256(capture),
            }
    finally:
        for name, value in original.items():
            quiet(dev.write, name, value)
        restored = {name: list(quiet(dev.read, name)) for name in SETTINGS}
        dev.close()

    report = {
        "date": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "noise": f"{NOISE_SECONDS:g} s white noise from {NOISE_START:g} s; last {MEASURED_SECONDS:g} s measured",
        "routing_during_sweep": {"AEC_ASROUTONOFF": [0], "AUDIO_MGR_OP_L": [3, 0], "AUDIO_MGR_OP_R": [7, 0]},
        "settings_before": original,
        "settings_restored": restored,
        "delays": results,
        "noise_track_sha256": sha256(playback),
    }
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
