#!/usr/bin/env python3
"""Reproducible auxiliary-rail and ideal differential LC screens, not simulation."""
import itertools
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def filter_gain(frequency_hz, inductance_h, capacitance_f, resistance_ohm):
    # Two equal series L, two equal grounded C: differential equivalent 2L,C/2.
    s = complex(0, 2 * math.pi * frequency_hz)
    return 1 / (1 + 2 * inductance_h / resistance_ohm * s +
                inductance_h * capacitance_f * s * s)


def main():
    power = json.loads((ROOT/'reports/calculations/power-component-study.json').read_text())
    vmin = power['buck_feedback']['minimum_v']
    vmax = power['buck_feedback']['maximum_v']
    peripheral_a = 3 / 5 + 24 * .060
    margin_a = peripheral_a * 1.2
    # Switch RON bound is specified at VBIAS=5V; screening over nearby rail is
    # conditional, not a claim of characterized resistance at every voltage.
    ron = .025
    ldo_nominal = 3.3
    ldo_min = ldo_nominal * .985
    ldo_max = ldo_nominal * 1.015
    ldo_current_allocation = .100
    ldo_loss = (vmax - ldo_min) * ldo_current_allocation
    ldo_theta = 187.1  # TI DBV JEDEC reference, not actual enclosure theta.
    ct_pf = 2200
    # TI approximation gives us/V; 10%-90% interval is 80% of the full ramp.
    slew_us_per_v = .43 * ct_pf + 26
    ramp_10_90_us = .8 * 5.052 * slew_us_per_v
    # 470uF +/-20% is an explicit illustrative branch capacitance, NOT selected.
    illustrative_cap_max = 470e-6 * 1.2
    charging_current = illustrative_cap_max / (slew_us_per_v * 1e-6)
    cases=[]
    for l,c,r in itertools.product([6.4e-6,8e-6,10e-6,12e-6], [.612e-6,.68e-6,.748e-6], [4,6]):
        cases.append(dict(inductance_per_leg_h=l, capacitance_per_leg_f=c,
            resistive_load_ohm=r, resonance_hz=1/(2*math.pi*math.sqrt(l*c)),
            q=r/2*math.sqrt(c/l),
            gain_at_20khz_db=20*math.log10(abs(filter_gain(20000,l,c,r))),
            gain_at_768khz_db=20*math.log10(abs(filter_gain(768000,l,c,r)))))
    nominal={str(r):dict(resonance_hz=1/(2*math.pi*math.sqrt(10e-6*.68e-6)),
                       gain_at_20khz_db=20*math.log10(abs(filter_gain(20000,10e-6,.68e-6,r)))) for r in [4,6]}
    audio=[]
    for watts in [15,20,25,30]:
        rms=math.sqrt(watts/4)
        audio.append(dict(nominal_4ohm_electrical_w=watts,rms_a=rms,
            sine_peak_a=rms*math.sqrt(2),
            two_inductor_copper_loss_at_25c_max_dcr_w=2*rms*rms*.030))
    # Table8-2 BD >12V:10uH at384kHz, frequency scaling to768kHz gives5uH.
    # TI's80% effective-L condition is therefore4uH for this operating case.
    required_effective_l = .8 * 10e-6 * 384e3 / 768e3
    screening_l = 10e-6 * .8 * .8
    startup = []
    for cap in [.612e-6,.748e-6]:
        startup.append(19.76*math.sqrt(cap/screening_l)*
                       math.sin(.5/(768e3*math.sqrt(screening_l*cap))))
    clipping = .5 * 19.76 / (768e3 * screening_l)
    conservative_peak = audio[-1]['sine_peak_a'] + clipping
    checks=dict(
        ldo_supply_in_device_range=vmin>3.3+.145 and vmax<6,
        ldo_output_in_amp_dvdd_range=ldo_min>1.62 and ldo_max<3.63,
        load_switch_within_current_rating=margin_a<6,
        supervisor_falling_max_below_cm_rail_min=3.07*1.015<3.3*.95,
        filter_dc_unity=filter_gain(0,10e-6,.68e-6,4)==1,
        resonance_rounded_hand_check=math.isclose(nominal['4']['resonance_hz'],61.03e3,rel_tol=.0001),
        copper_loss_proportional_to_power=math.isclose(audio[-1]['two_inductor_copper_loss_at_25c_max_dcr_w'],2*audio[0]['two_inductor_copper_loss_at_25c_max_dcr_w']),
        screened_inductance_above_scaled_minimum=screening_l>required_effective_l,
        conservative_peak_below_25c_20pct_drop_current=conservative_peak<12)
    result=dict(date='2026-11-26',status='conditional_component_screen_not_physical_validation',
        source_revisions=dict(switch='SLVSDD0B September2017',ldo='SBVS338H July2024',
            supervisor='SBVS050N August2026',buffer='SCES937B February2025',
            amplifier='SLASEH5D November2020; Figure8-9/Table8-5',
            inductor='Bourns SRP1038A Rev08/21; replacement100M candidate'),
        peripheral_switch=dict(allocated_dc_a=peripheral_a,with_20pct_margin_a=margin_a,
            conditional_ron_ohm=ron,voltage_drop_at_margin_v=margin_a*ron,
            dissipation_at_margin_w=margin_a**2*ron,
            low_screened_rail_after_switch_v=vmin-margin_a*ron,
            ct_candidate_pf=ct_pf,ct_voltage_rating_minimum_v=30,
            approximate_rise_10_to_90_us=ramp_10_90_us,
            example_total_branch_capacitance_max_f=illustrative_cap_max,
            example_charge_current_a=charging_current,
            note='3W Flex and60mA/LED are allocations; boot loads, CT tolerance/slew distribution, minimum voltage and final branch capacitance still unverified; TPS22975 has no specified current limit or reverse blocking'),
        amplifier_ldo=dict(output_min_v=ldo_min,output_max_v=ldo_max,
            current_allocation_a=ldo_current_allocation,loss_screen_w=ldo_loss,
            jedec_reference_theta_ja_c_per_w=ldo_theta,
            illustrative_junction_rise_c=ldo_loss*ldo_theta,
            note='18mA amplifier current is typical only;100mA is an allocation, not a guaranteed worst case; design thermal/current ceiling and capacitors remain to qualify'),
        supervisor=dict(falling_min_v=3.07*.985,falling_max_v=3.07*1.015,
            release_delay_open_ct_min_ms=12,release_delay_open_ct_max_ms=28,
            sense_to_reset_delay_typical_us=20,
            note='20us is typical, not maximum; cannot guarantee preemptive isolation for arbitrary rail collapse'),
        filter_nominal=nominal,filter_corners=cases,audio_current_cases=audio,
        output_inductor_screen=dict(mpn='SRP1038A-100M',
            effective_minimum_required_at768khz_bd_h=required_effective_l,
            chosen_screen_l_h=screening_l,
            chosen_screen_note='-20% initial tolerance then-20% bias sensitivity; not a guaranteed full-temperature manufacturer limit',
            startup_peak_screen_a=max(startup),hard_clipping_ti_equation_screen_a=clipping,
            deliberately_conservative_sine_plus_clipping_screen_a=conservative_peak,
            manufacturer_25c_current_at20pct_inductance_drop_a=12,
            manufacturer_rms_for40c_reference_rise_a=7.5,
            maximum_dcr25c_ohm=.030,
            thermal_bias_short_circuit_gate='Still requires actual peak waveforms,temperature,inductance and fault review'),
        limitations=['One amplifier with passive two-way crossover remains a proposal; actual complex load not measured',
            'Ideal differential LC result excludes DCR/ESR, ferrite/core loss, capacitor bias, speaker impedance and layout',
            'Bourns12A/20pct-drop and7.5A/40C-rise figures are25C reference conditions, not validated board limits',
            'Startup/hard-clipping currents, amplifier startup and6ms normal shutdown timing require separate review/tests',
            'TXU0104 disabled outputs require explicit low state on amp PDN; I2C/FAULT/SDOUT and Flex crossings remain separate checks',
            'No automatic increase or decrease of the existing overall adapter allocation'],
        arithmetic_checks=checks)
    (ROOT/'reports/calculations/auxiliary-amp-study.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['peripheral_switch','amplifier_ldo','supervisor','filter_nominal','arithmetic_checks']},indent=2))
    if not all(checks.values()):raise SystemExit('Screen check failed')


if __name__=='__main__':
    main()
