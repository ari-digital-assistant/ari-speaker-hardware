#!/usr/bin/env python3
"""Stage 1 DC/ripple corner calculations; not simulation or hardware validation."""
import itertools
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def divider_corners(top, bottom, reference_limits, tolerance, leakage_a=0):
    # Positive current is drawn out of the divider junction. Exact independent
    # resistor/reference/leakage corners; excludes PCB leakage and temperature TCR.
    values = []
    for ts, bs, reference, leakage in itertools.product(
            [-1, 1], [-1, 1], reference_limits, [-leakage_a, leakage_a]):
        rt = top * (1 + ts * tolerance)
        rb = bottom * (1 + bs * tolerance)
        values.append(reference * (1 + rt / rb) + leakage * rt)
    return dict(nominal_v=sum(reference_limits) / 2 * (1 + top / bottom),
                minimum_v=min(values), maximum_v=max(values))


def main():
    buck = divider_corners(74200, 10000, [.591, .609], .001)
    current = 24.7 / 5 * 1.2
    # 400kHz is a chosen -20% stress case, NOT a manufacturer frequency limit.
    # Additional 30% L reduction is a screening stress, NOT guaranteed at load.
    cases = []
    for vin, vout, inductance, frequency in itertools.product(
            [18.24, 19.76], [buck['minimum_v'], buck['maximum_v']],
            [4.7e-6, 4.7e-6 * .8 * .7], [500e3, 400e3]):
        ripple = vout * (1 - vout / vin) / (inductance * frequency)
        rms = math.sqrt(current ** 2 + ripple ** 2 / 12)
        cases.append(dict(vin_v=vin, vout_v=vout, inductance_h=inductance,
                          frequency_hz=frequency, ripple_peak_to_peak_a=ripple,
                          peak_a=current + ripple / 2, valley_a=current - ripple / 2,
                          rms_a=rms, copper_loss_at_25c_max_dcr_w=rms ** 2 * .0155))
    # Two independent input-referenced divider candidates, not the shared
    # three-resistor divider of the industrial reference example.
    uv = divider_corners(133000, 10000, [1.176, 1.224], .001, 150e-9)
    ov = divider_corners(174000, 10000, [1.176, 1.224], .001, 150e-9)
    connector_loop_ohm = .090 / 6 * 2  # Ideal equal sharing only.
    drop = 2.5 * connector_loop_ohm
    low_supply_input_a = 62.04 / 18.24
    result = dict(date='2026-11-26', status='proposal_arithmetic_not_validated',
        sources=dict(buck='SLVSGM3B January2024 sections5.5,7.2/Table7-2',
                     efuse='SLVSE94G June2024 sections6.5,9.2.2',
                     inductor='Bourns SRP1038A Rev08/21;4R7M replacement working candidate',
                     adapter='MEAN WELL GST90A; 19V +/-4%'),
        assumptions=dict(resistor_tolerance_fraction=.001,
                         resistor_tcr_and_pcb_leakage='not yet included',
                         buck_fb_current_error='not bounded in retrieved table; excluded',
                         dc_bias_capacitance='TI example 35uF at5V; not guaranteed at5.052V',
                         extra_inductance_reduction_fraction=.30,
                         frequency_stress_fraction=.20),
        buck_feedback=buck, five_v_current_with_margin_a=current,
        ripple_cases=cases,
        maximum_peak_a=max(c['peak_a'] for c in cases),
        maximum_rms_a=max(c['rms_a'] for c in cases),
        maximum_valley_a=max(c['valley_a'] for c in cases),
        ilim1_minimum_valley_threshold_a=6,
        inductor_candidate=dict(mpn='SRP1038A-4R7M',nominal_l_h=4.7e-6,
            maximum_dcr25c_ohm=.0155,current_at20pct_l_drop25c_a=17,
            reference_rms_for40c_rise_a=10,
            limits='Initial tolerance,hot bias/core losses,layout and17.25A fault-current corner remain to qualify'),
        uvlo_rising=uv, ovp_rising=ov,
        efuse_current_limit=dict(rilim_ohm=4020,
            manufacturer_table_minimum_a=4.185,manufacturer_table_typical_a=4.5,
            manufacturer_table_maximum_a=4.815,
            resistor_tolerance_screen_minimum_a=4.185/1.001,
            resistor_tolerance_screen_maximum_a=4.815/.999,
            note='Inverse-resistor tolerance adjustment is a calculated screen, not an additional TI guarantee; TPS26631 permits temporary pulse current above this limit'),
        input_load_screen=dict(input_at_adapter_minimum_a=low_supply_input_a,
            with_chosen_20pct_margin_a=low_supply_input_a*1.2,
            note='Uses previous rounded62.04W allocation; excludes new actual loss/inrush characterization'),
        illustrative_connector=dict(equal_share_loop_ohm=connector_loop_ohm,
            drop_at_2p5a_v=drop,
            low_voltage_after_connector_v=buck['minimum_v']-drop,
            remaining_drop_to_4p75_v=buck['minimum_v']-drop-4.75,
            note='Illustrative90mOhm/contact only; not mated-pair current/imbalance/temperature qualification'),
        protection_gate=dict(ovp_switch_turnoff_delay_maximum_us=14,
            delay_test_condition='OVP pin20mV above threshold; does not bound every surge',
            amplifier_operating_maximum_v=26.4,buck_operating_maximum_v=28,
            outcome='DC thresholds can be below downstream limits; fast-transient protection NOT established'),
        limitations=['No schematic, switching simulation, stability proof or bench test',
                     'Bourns17A/20pct-drop and10Arms reference conditions do not establish hot board limits',
                     '17.25A maximum high-side current-limit corner exceeds17A20pct-drop reference and still requires short-circuit/inductor review',
                     'Capacitance bias/aging, resistor TCR, losses, rail transients and thermal derating remain open',
                     'Final input TVS, damping, connector and auxiliary rail gating remain unselected'])
    # Arithmetic sanity checks with independent relations, not circuit validation.
    checks = dict(
        divider_nominal=math.isclose(buck['nominal_v'],5.052,abs_tol=1e-12),
        buck_dc_range_inside_cm5=buck['minimum_v']>4.75 and buck['maximum_v']<5.25,
        high_threshold_below_amp_dc_limit=ov['maximum_v']<26.4,
        adapter_high_below_low_ovp=19.76<ov['minimum_v'],
        adapter_low_above_high_uvlo=18.24>uv['maximum_v'],
        allocated_valley_below_min_limit=result['maximum_valley_a']<6,
        rms_at_least_dc=all(c['rms_a']>=current for c in cases),
        ripple_identity=all(math.isclose(c['peak_a']-c['valley_a'],c['ripple_peak_to_peak_a']) for c in cases))
    result['arithmetic_checks']=checks
    (ROOT/'reports/calculations/power-component-study.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['buck_feedback','maximum_peak_a','maximum_rms_a','maximum_valley_a','uvlo_rising','ovp_rising','illustrative_connector','arithmetic_checks']},indent=2))
    if not all(checks.values()): raise SystemExit('Arithmetic/range check failed')


if __name__=='__main__':
    main()
