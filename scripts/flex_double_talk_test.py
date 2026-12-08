#!/usr/bin/env python3
"""Timed double-talk capture through the reSpeaker Flex USB interface.

Plays ALSA's test voice as the far end while recording both USB capture channels. The
creator repeats a phrase from when the voice starts until a beep, six seconds after the
voice ends. Reports levels per timeline window and writes linearly scaled listening copies
of each channel's double-talk window. Runs on the bench host with Seeed's xvf_host.py
beside it (see flex_settings_snapshot.py); writes into the output directory given as the
only argument. Reads the capture routing into the report; changes no Flex or mixer setting.
"""
import array
import contextlib
import hashlib
import io
import json
import math
import os
import subprocess
import sys
import time
import wave
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xvf_host

DEVICE = "hw:C48K2Ch,0"
RATE = 48000
VOICE_DIR = Path("/usr/share/sounds/alsa")
VOICES = ["Front_Center", "Front_Left", "Front_Right", "Rear_Center",
          "Rear_Left", "Rear_Right", "Side_Left", "Side_Right"]
TRACK_SECONDS = 23.0
RECORD_SECONDS = 25
PLAYBACK_DELAY = 1.0
VOICE_START = 3.0
VOICE_SECONDS = 12.0
STOP_BEEP = 21.0
# Analysis trims each window edge so cue timing and start-up jitter stay out of the levels.
# double_talk starts a second after the voice to allow for the creator's reaction time.
EDGE = 0.25
WINDOWS = [
    ("silence", 0.0, VOICE_START),
    ("double_talk", VOICE_START + 1.0, VOICE_START + VOICE_SECONDS),
    ("near_end_only", VOICE_START + VOICE_SECONDS, STOP_BEEP),
]
LISTEN_PEAK_DBFS = -3.0
FULL_SCALE = 32768
NEAR_FULL_SCALE = 32000


def voice_segment(order, seconds):
    out = array.array("h")
    gap = array.array("h", bytes(2 * int(0.1 * RATE)))
    for name in order:
        with wave.open(str(VOICE_DIR / f"{name}.wav")) as w:
            assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (RATE, 1, 2)
            out.frombytes(w.readframes(w.getnframes()))
        out.extend(gap)
    length = int(seconds * RATE)
    out.extend(array.array("h", bytes(2 * max(0, length - len(out)))))
    return out[:length]


def beep(seconds=0.15, freq=1000.0, amplitude=0.25):
    return array.array("h", (int(amplitude * 32767 * math.sin(2 * math.pi * freq * i / RATE))
                             for i in range(int(seconds * RATE))))


def build_track():
    track = array.array("h", bytes(2 * int(TRACK_SECONDS * RATE)))

    def place(at, samples):
        start = int(at * RATE)
        track[start:start + len(samples)] = samples

    place(VOICE_START, voice_segment(VOICES, VOICE_SECONDS))
    place(STOP_BEEP, beep())
    return track


def write_stereo(path, mono):
    stereo = array.array("h", bytes(4 * len(mono)))
    stereo[0::2] = mono
    stereo[1::2] = mono
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(stereo.tobytes())


def read_channels(path):
    with wave.open(str(path)) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (RATE, 2, 2)
        frames = array.array("h", w.readframes(w.getnframes()))
    return [frames[0::2], frames[1::2]]


def dbfs(value):
    return round(20 * math.log10(value / FULL_SCALE), 2) if value > 0 else None


def levels(samples):
    rms = math.sqrt(sum(s * s for s in samples) / len(samples))
    peak = max(abs(s) for s in samples)
    return {"rms_dbfs": dbfs(rms), "peak_dbfs": dbfs(peak),
            "near_full_scale_samples": sum(1 for s in samples if abs(s) >= NEAR_FULL_SCALE)}


def read_routing():
    dev = xvf_host.find()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return {name: list(dev.read(name))
                    for name in ("AUDIO_MGR_OP_L", "AUDIO_MGR_OP_R", "AEC_ASROUTONOFF")}
    finally:
        dev.close()


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def play_and_record(playback, capture, record_seconds):
    """Returns (seconds from capture start to playback start, aplay status, arecord status)."""
    rec_start = time.monotonic()
    recorder = subprocess.Popen(["arecord", "-q", "-D", DEVICE, "-f", "S16_LE", "-r", str(RATE),
                                 "-c", "2", "-d", str(record_seconds), str(capture)])
    time.sleep(PLAYBACK_DELAY)
    play_start = time.monotonic()
    play_status = subprocess.run(["aplay", "-q", "-D", DEVICE, str(playback)]).returncode
    return play_start - rec_start, play_status, recorder.wait()


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    playback = out / "far-end-track.wav"
    capture = out / "capture.wav"
    write_stereo(playback, build_track())
    routing = read_routing()
    offset, play_status, rec_status = play_and_record(playback, capture, RECORD_SECONDS)

    channels = read_channels(capture)
    results = {}
    for name, start, end in WINDOWS:
        a = int((start + offset + EDGE) * RATE)
        b = int((end + offset - EDGE) * RATE)
        results[name] = {"track_seconds": [start, end],
                         "channel_1_left": levels(channels[0][a:b]),
                         "channel_2_right": levels(channels[1][a:b])}

    listening = {}
    _, start, end = WINDOWS[1]
    a, b = int((start + offset) * RATE), int((end + offset) * RATE)
    for index, label in enumerate(("channel1", "channel2")):
        excerpt = channels[index][a:b]
        peak = max(abs(s) for s in excerpt) or 1
        gain = FULL_SCALE * 10 ** (LISTEN_PEAK_DBFS / 20) / peak
        path = out / f"listen-double-talk-{label}.wav"
        write_stereo(path, array.array("h", (int(s * gain) for s in excerpt)))
        listening[label] = {"file": path.name, "linear_gain_db": round(20 * math.log10(gain), 2)}

    report = {
        "date": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "device": DEVICE,
        "flex_routing": routing,
        "far_end": f"ALSA test voices from {VOICE_DIR}, {VOICE_SECONDS:g} s from {VOICE_START:g} s, "
                   f"1 kHz stop beep at {STOP_BEEP:g} s",
        "creator_instruction": "repeat the phrase from when the voice starts until the beep",
        "playback_started_after_capture_seconds": round(offset, 3),
        "exit_status": {"aplay": play_status, "arecord": rec_status},
        "windows": results,
        "listening_copies": listening,
        "sha256": {p.name: sha256(p) for p in (playback, capture)},
    }
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
