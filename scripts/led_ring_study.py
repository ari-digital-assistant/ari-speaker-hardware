#!/usr/bin/env python3
"""LED interface/current/outline screens from the inspected V1.4 manufacturer sheet."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    count = 24
    clock = 3.1e6
    frequency_limits = [clock*.98, clock*1.02]  # Chosen host-clock screen.
    limits_ns = {'T0H': [220,380], 'T0L': [580,1000],
                 'T1H': [580,1000], 'T1L': [580,1000]}
    ticks = {'T0H': 1,'T0L': 3,'T1H': 2,'T1L': 2}
    edge_allowance_ns = 5  # Assumption to be replaced by actual waveform limits.
    pulse = {}
    for key,tick_count in ticks.items():
        low = tick_count/max(frequency_limits)*1e9-edge_allowance_ns
        high = tick_count/min(frequency_limits)*1e9+edge_allowance_ns
        pulse[key] = dict(screen_min_ns=low,screen_max_ns=high,
                          manufacturer_limits_ns=limits_ns[key],
                          inside_screen=low>=limits_ns[key][0] and high<=limits_ns[key][1])
    cycle_min = 4/max(frequency_limits)*1e9-2*edge_allowance_ns
    half_diagonal = math.hypot((2.2+.15)/2,(2.0+.15)/2)
    r = dict(date='2026-11-26',status='candidate_interface_calculation_not_hardware_validation',
        sources=dict(led='Worldsemi WS2812B-2020-V6 printedV1.4; downloaded URL suffix1.0 is not the printed revision',
                     buffer='TI TXU0101 SCES940A revisedMay2024'),
        parts=dict(led='WS2812B-2020-V6',count=count,buffer='TXU0101DCKR'),
        current=dict(manufacturer_working_current_per_colour_a=.012,
                     illustrative_full_white_ring_a=count*3*.012,
                     illustrative_full_white_w_at5v=count*3*.012*5,
                     retained_budget_a=count*.060,
                     retained_budget_w_at5v=count*.060*5,
                     note='12mA/colour is a published working value, not a guaranteed full-temperature maximum; retain existing60mA/LED allocation until measured'),
        protocol=dict(clock_target_hz=clock,clock_screen_hz=frequency_limits,
                      encoding_zero='1000',encoding_one='1100',
                      edge_allowance_assumed_ns=edge_allowance_ns,pulse_screens=pulse,
                      cycle_screen_minimum_ns=cycle_min,
                      manufacturer_cycle_minimum_ns=1250,
                      reset_low_proposal_us=350,manufacturer_reset_minimum_exclusive_us=280,
                      frame_bytes=count*24*4//8,
                      nominal_encoded_payload_us=count*24*4/clock*1e6,
                      note='One continuous SPI transfer is proposed; actual divider/kernel timing, glitches, OE behavior and LED acceptance untested. T1L580-1000ns is transcribed literally fromV1.4; do not silently substitute older WS2812 values.'),
        mechanical=dict(package_outline_mm=[2.2,2.0,.84],drawing_general_tolerance_mm=.15,
                        illustrative_ring_centres_diameter_mm=50,
                        conservative_package_corner_envelope_diameter_mm=50+2*half_diagonal,
                        centre_chord_pitch_mm=50*math.sin(math.pi/count),
                        note='Illustrative outline only; excludes pads/clearances,knob,diffuser,mounting,RF and microphone arrangement; no control PCB outline frozen'),
        limitations=['Manufacturer webpage says5.5V but retained PDF absolute-rating table says5.3V; use5.3V ceiling pending clarification',
                     'Separate hardware privacy indicator remains independent of the programmable ring',
                     'Powered-off protection has bounded leakage and does not prove every rail-transition fault',
                     'Requires live source/assembly qualification,variant inspection and bench timing/brightness/current/noise tests'])
    checks=dict(pulses_inside_transcribed_limits=all(p['inside_screen'] for p in pulse.values()),
                bit_cycle_above_transcribed_minimum=cycle_min>=1250,
                reset_above_minimum=350>280,
                byte_count_integral=count*24*4%8==0,
                published_working_current_below_retained_allocation=count*3*.012<count*.060)
    r['arithmetic_checks']=checks
    (ROOT/'reports/calculations/led-ring-study.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r,indent=2))
    if not all(checks.values()):raise SystemExit('LED timing/allocation screen failed')


if __name__=='__main__':
    main()
