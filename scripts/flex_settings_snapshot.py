#!/usr/bin/env python3
"""Read-only dump of every readable reSpeaker Flex setting as JSON on stdout.

Runs on the host the Flex is plugged into, with Seeed's xvf_host.py beside it:
https://github.com/respeaker/reSpeaker_Flex/blob/99a5047129c158beb655daf5f38b325ebef0974a/python_control/xvf_host.py
(Git blob a38ba4efd2e71df08b231fa277b03c389c818f14). Needs PyUSB and write access to the
device node. Issues no write commands.
"""
import contextlib
import io
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xvf_host

# TEST_* commands reboot or disable the chip; SPECIAL_CMD_* reads need a write to arm them first.
SKIP_PREFIXES = ("TEST_", "SPECIAL_CMD_")

dev = xvf_host.find()
if dev is None:
    sys.exit("reSpeaker Flex not found")
settings = {}
errors = {}
try:
    for name, (_, _, _, access, _, _) in xvf_host.PARAMETERS.items():
        if access == "wo" or name.startswith(SKIP_PREFIXES):
            continue
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                value = dev.read(name)
        except Exception as e:
            errors[name] = str(e)
            continue
        settings[name] = value if isinstance(value, str) else list(value)
finally:
    dev.close()
json.dump({"read_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "usb_pid": f"0x{dev.pid:04x}",
           "settings": settings, "errors": errors}, sys.stdout, indent=1)
print()
