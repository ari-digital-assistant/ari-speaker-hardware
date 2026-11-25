#!/usr/bin/env python3
"""Stage 1 estimates, SI internally. Standard library only; no circuit validation.

Driver/PR parameters: downloaded Dayton DMA105-4 and DMA105-PR datasheets.
Model: lumped linear electromechanical driver, compliant box with leakage,
identical passive radiators; no radiation impedance, baffle step or compression.
Only use the bass model between 20 and 500 Hz. See the calculations document.
"""
import cmath
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports/calculations'
RHO, C = 1.20, 343.0
DRIVER = dict(re=3.4, le=0.0003, fs=72.7, qms=2.6, mms=0.0045,
              cms=0.00106, sd=0.00541, bl=3.4, xmax=0.0025)
PR = dict(mms=0.0293, cms=0.00060, sd=0.00541, rms=0.90, xmax=0.009)

def pr_mass(volume_l, count, fb):
    cab = (volume_l / 1000) / (RHO * C * C)
    return (1 / PR['cms'] + count * PR['sd'] ** 2 / cab) / (2 * math.pi * fb) ** 2

def bass(f, voltage, volume_l, count, mass, hpf=0.0, driver=None):
    w = 2 * math.pi * f
    d = DRIVER if driver is None else driver
    cab = (volume_l / 1000) / (RHO * C * C)
    # Leakage Q=10 referenced to 60 Hz, constant resistance; assumed, unmeasured.
    rab = 10 / (2 * math.pi * 60 * cab)
    zpr = complex(PR['rms'], w * mass - 1 / (w * PR['cms'])) if count else 1
    ypr = count * PR['sd'] ** 2 / zpr
    zb = 1 / (1j * w * cab + 1 / rab + ypr)
    ze = complex(d['re'], w * d['le'])
    rms_d = 2 * math.pi * d['fs'] * d['mms'] / d['qms']
    zm = complex(rms_d, w * d['mms'] - 1 / (w * d['cms']))
    hp = 1 / math.sqrt(1 + (hpf / f) ** 8) if hpf else 1.0
    applied_v = voltage * hp
    velocity = (d['bl'] * applied_v / ze) / (zm + d['bl'] ** 2 / ze + d['sd'] ** 2 * zb)
    current = (applied_v - d['bl'] * velocity) / ze
    qdriver = d['sd'] * velocity
    qpr = -qdriver * zb * ypr
    # Half-space, all radiators acoustically collocated, 1 m. RMS phasors.
    p = 1j * w * RHO * (qdriver + qpr) / (2 * math.pi)
    pr_velocity = qpr / (count * PR['sd']) if count else 0
    return dict(f_hz=f, driver_peak_mm=abs(velocity) / w * math.sqrt(2) * 1000,
                pr_peak_mm=abs(pr_velocity) / w * math.sqrt(2) * 1000,
                spl_halfspace_db=20 * math.log10(max(abs(p), 1e-20) / 20e-6),
                copper_w=abs(current) ** 2 * d['re'])

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # The 5 V budget is downstream power, not assumed CM datasheet maxima.
    loads = {'cm4_reservation': 15.0, 'microphone_system_reservation': 3.0,
             'usb_host_5v_0.9a': 4.5, 'led_ring_24x60ma': 7.2,
             'carrier_controls_and_3v3_conversion': 2.0}
    five_w = sum(loads.values())
    buck_eff, amp_eff = 0.90, 0.88
    p = {'assumed_5v_loads_w': loads, 'five_v_current_a': five_w / 5,
         'buck_efficiency_assumed': buck_eff, 'amp_efficiency_assumed': amp_eff}
    for audio in [20, 25, 30]:
        total = five_w / buck_eff + audio / amp_eff + 0.5
        p[f'audio_{audio}w'] = dict(input_w=total, input_a_at_19v=total / 19,
                                   adapter_w_with_20pct_margin=total * 1.2,
                                   amp_heat_w=audio * (1 / amp_eff - 1))
    p['buck_heat_w'] = five_w * (1 / buck_eff - 1)
    p['minimum_5v_allowance_a_with_20pct_margin'] = five_w / 5 * 1.2
    p['five_v_step_cap_f_2a_100us_0p1v'] = 2 * 100e-6 / 0.1
    p['amp_step_cap_f_1p8a_1ms_1v'] = 1.8 * 0.001 / 1
    p['shutdown_cap_f_15w_20s_19to12v_90pct'] = 2 * (15 * 20 / 0.9) / (19**2 - 12**2)
    p['supply_tolerance_19v_4pct_v'] = [19 * 0.96, 19 * 1.04]
    p['inductor_ripple_a_19v_5v_500khz_4p7uh'] = (19 - 5) * (5 / 19) / (500000 * 4.7e-6)
    p['feedback_upper_ohm_for_10k_lower_5p05v_0p6ref'] = 10000 * (5.05 / 0.6 - 1)
    p['amp_ideal_19v_4ohm_w'] = 19**2 / (2 * 4)
    p['amp_25w_4ohm'] = dict(vrms=math.sqrt(25 * 4), vpeak=math.sqrt(2 * 25 * 4),
                              irms=math.sqrt(25 / 4), ipeak=math.sqrt(2 * 25 / 4))
    # Select -6.5 dB analogue gain example from TI's 0.5 dB steps.
    peak_fs = 29.5 * 10 ** (-6.5 / 20)
    p['amp_gain_example'] = dict(analog_gain_db=-6.5, peak_volts_at_full_scale=peak_fs,
                                nominal_4ohm_sine_w=peak_fs**2 / 8)
    p['dma105_vas_l_from_cuft'] = 0.15 * 28.316846592
    p['driver_vd_cm3'] = DRIVER['sd'] * DRIVER['xmax'] * 1e6
    p['pr_vd_cm3_each'] = PR['sd'] * PR['xmax'] * 1e6
    p['pr_displacement_ratio_one'] = p['pr_vd_cm3_each'] / p['driver_vd_cm3']
    p['sensitivity_db_1w_1m_approx'] = 89.8 - 10 * math.log10(2.83**2 / 4)
    p['sealed_3l'] = dict(qtc=0.51 * math.sqrt(1 + p['dma105_vas_l_from_cuft'] / 3),
                          fc_hz=72.7 * math.sqrt(1 + p['dma105_vas_l_from_cuft'] / 3))
    p['pr_tuning_sweep'] = []
    curves = []
    for volume_l, count, fb in [(2, 1, 55), (3, 1, 50), (3, 2, 55), (4, 2, 50)]:
        mass = pr_mass(volume_l, count, fb)
        row = dict(volume_net_l=volume_l, pr_count=count, target_fb_hz=fb,
                   total_mass_each_g=mass * 1000, added_mass_each_g=(mass - PR['mms']) * 1000)
        for hp in [0, 60, 75, 90]:
            points = [bass(20 * 25 ** (i / 400), 10.0, volume_l, count, mass, hp) for i in range(401)]
            maximum_d = max(points, key=lambda x: x['driver_peak_mm'])
            maximum_p = max(points, key=lambda x: x['pr_peak_mm'])
            row[f'hp_{hp}hz'] = dict(max_driver_peak_mm=maximum_d['driver_peak_mm'],
                                     at_hz=maximum_d['f_hz'], max_pr_peak_mm=maximum_p['pr_peak_mm'],
                                     driver_limit_voltage_vrms=10 * DRIVER['xmax'] * 1000 / maximum_d['driver_peak_mm'])
            for point in points:
                curves.append(dict(volume_l=volume_l, pr_count=count, fb_hz=fb, hp_hz=hp, voltage_vrms=10, **point))
        p['pr_tuning_sweep'].append(row)
    # Physical sanity checks: units and consistency with manufacturer Fs/Vd.
    assert abs(1 / (2 * math.pi * math.sqrt(DRIVER['mms'] * DRIVER['cms'])) - DRIVER['fs']) < 1
    assert abs(1 / (2 * math.pi * math.sqrt(PR['mms'] * PR['cms'])) - 37.9) < 1
    assert 13 < p['driver_vd_cm3'] < 14
    assert p['audio_30w']['input_w'] > 65
    with (OUT / 'bass-model.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(curves[0]), lineterminator='\n'); writer.writeheader(); writer.writerows(curves)
    (OUT / 'engineering-results.json').write_text(json.dumps(p, indent=2) + '\n')
    print(json.dumps(p, indent=2))

if __name__ == '__main__':
    main()
