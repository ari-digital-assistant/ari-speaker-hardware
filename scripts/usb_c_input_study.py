#!/usr/bin/env python3
"""Conditional USB-C input arithmetic, not a circuit or hardware validation."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    # TI SLVSFC9C table 6.5: 45mOhm max, specified operating/test conditions.
    efuse_r = .045
    # Chosen sensitivity value INCLUDING cable and mated contacts; not a rating.
    external_r = .150
    r = efuse_r + external_r
    scenarios = []
    for v in (19., 20.):  # 19V is an assumed low-voltage stress, not sourced tolerance.
        for contract_a in (3., 3.25):
            max_load_w = v * contract_a - contract_a ** 2 * r
            for audio_w in (20., 25., 30.):
                load_w = (12.5 + 3 + 4.32 + 2) / .90 + audio_w / .88 + .5
                # Lower root of Pload=Vin*I-I^2*R, constant-power approximation.
                current_a = 2 * load_w / (v + math.sqrt(v*v - 4*r*load_w))
                loss_w = current_a**2*r
                scenarios.append(dict(source_v=v,contract_a=contract_a,
                    continuous_audio_electrical_w=audio_w,downstream_allocation_w=load_w,
                    calculated_current_a=current_a,extra_resistive_loss_w=loss_w,
                    source_power_w=v*current_a,source_power_with_chosen20pct_margin_w=v*current_a*1.2,
                    fits_contract_before_margin=current_a<=contract_a,
                    fits_contract_with_chosen_margin=current_a*1.2<=contract_a,
                    maximum_downstream_w_at_contract_current=max_load_w))
    result=dict(date='2026-11-26',status='conditional_research_no_rating_approved',
        assumptions=dict(efuse_max_r_ohm=efuse_r,external_loop_sensitivity_ohm=external_r,
            external_loop_includes='cable and mated power/return contacts; no separate double count',
            low_source_stress_v=19,low_source_stress_is_verified_tolerance=False,
            load_model='CM5 12.5W, Flex3W, LED4.32W working-current only, carrier2W, buck90pct, amp88pct, fixed overhead0.5W',
            existing_fixed_overhead_w=.5,chosen_margin=.2),scenarios=scenarios,
        efuse_screen=dict(candidate='TPS259470ARPWR',
            conduction_loss_at3a_w=3**2*efuse_r,conduction_drop_at3a_v=3*efuse_r,
            nominal_ilim_ceiling_for3a_with10pct_error_a=3/1.10,
            notes='Illustrative threshold ceiling before resistor tolerance; blanking permits larger pulses. Not a PD-compliant input-current guarantee or selected RILM.'),
        limits=['No guaranteed LED maximum or measured simultaneous workload',
            'No dynamic cable/charger model, transient/SOA/TVS selection or physical measurements',
            'PD controller and any additional power-path FET losses not individually characterized',
            'Do not infer audio-quality reduction or approve lighting caps from these scenarios'])
    assert all(abs(s['source_power_w']-s['downstream_allocation_w']-s['extra_resistive_loss_w'])<1e-9 for s in scenarios)
    assert abs(result['efuse_screen']['conduction_loss_at3a_w']-.405)<1e-12
    assert all(s['calculated_current_a']>s['downstream_allocation_w']/s['source_v'] for s in scenarios)
    result['arithmetic_checks_passed']=3
    (ROOT/'reports/calculations/usb-c-input-study.json').write_text(json.dumps(result,indent=2)+'\n')
    for s in scenarios:
        print(f"{s['source_v']:g}V/{s['contract_a']:g}A, {s['continuous_audio_electrical_w']:g}W continuous audio: "
              f"{s['source_power_w']:.2f}W source / {s['calculated_current_a']:.3f}A; "
              f"with chosen margin {s['source_power_with_chosen20pct_margin_w']:.2f}W")
    print('PASS: 3 arithmetic checks; conditional estimates only')


if __name__ == '__main__':
    main()
