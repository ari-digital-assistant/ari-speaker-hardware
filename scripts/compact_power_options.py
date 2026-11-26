#!/usr/bin/env python3
"""Adapter sensitivity study. Assumed operating scenarios, not measured limits."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    scenarios = []
    for lighting_name, led_w, status in [
            ('original_comparison_allocation',7.2,'unmeasured allocation'),
            ('published_v6_working_full_white',4.32,'working-current arithmetic; not a guaranteed maximum'),
            ('illustrative_capped_lighting',1.5,'proposed enforced operating cap; not approved or verified')]:
        for audio_w in [15,20,25,30]:
            five_w = 12.5 + 3 + led_w + 2
            adapter_w = five_w/.90 + audio_w/.88 + .5
            with_margin = adapter_w*1.2
            scenarios.append(dict(lighting=lighting_name,lighting_evidence=status,
                audio_electrical_continuous_w=audio_w,five_v_allocation_w=five_w,
                input_before_margin_w=adapter_w,with_chosen20pct_margin_w=with_margin,
                fits_45w_arithmetic=with_margin<=45,
                fits_60w_arithmetic=with_margin<=60,
                fits_65w_arithmetic=with_margin<=65))
    r=dict(date='2026-11-26',status='supply_size_reopened_no_rating_approved',
        assumptions=dict(cm5_design_capacity_w=12.5,flex_unmeasured_allocation_w=3,
            carrier_unmeasured_allocation_w=2,buck_efficiency=.90,
            amplifier_efficiency=.88,input_overhead_w=.5,chosen_margin_fraction=.20),
        historical90w_reason='Original30W continuous-audio scenario62.04W input,74.44W after chosen20pct margin,then selection of a90W catalogue size; not a measured90W requirement',
        scenarios=scenarios,
        usb_c_direction=dict(connector='USB-C PD input candidate',voltage_candidate_v=20,
            sizing_target='Investigate compact60-65W class and lower where supported by verified operating envelope',
            pd_controller_research_candidate='STUSB4500QTR; standalone sink,not4500L5V-only variant',
            requirements=['Negotiate contract before enabling full system; do not boot full load from default5V',
                'Recalculate cable/connector limits,PD-contract current,protection/inrush and loss at20V',
                'Specify suitable cable and applicable PD current-rating/e-marker behavior',
                'Insufficient charger/profile must fail predictably without repeated boot cycling',
                'No claim that any USB-C phone charger will work']),
        limits=['No measured workload,battery backup,cable drop,transients,PD conversion/inrush budget or actual charger/certificate validation',
               'Continuous amplifier output is not typical music consumption or a proved safe driver output',
               'Brightness/power limits require defined behavior and validation; do not silently treat working-current data as maxima',
               'No change to approved CM5,privacy,preferred speaker envelope or no-internal-mains requirement',
               'USB-C wall format and available wattage are separate questions;90W never required this particular brick shape'])
    original=[s for s in scenarios if s['lighting']=='original_comparison_allocation' and s['audio_electrical_continuous_w']==30][0]
    assert abs(original['input_before_margin_w']-62.035353535353536)<1e-9
    assert abs(original['with_chosen20pct_margin_w']-74.44242424242424)<1e-9
    r['arithmetic_checks']=dict(original_budget_reproduced=True,
        increasing_audio_load_increases_input=all(
            a['input_before_margin_w']<b['input_before_margin_w']
            for i in [0,4,8] for a,b in zip(scenarios[i:i+3],scenarios[i+1:i+4])))
    (ROOT/'reports/calculations/compact-power-options.json').write_text(json.dumps(r,indent=2)+'\n')
    for s in scenarios:
        print(s['lighting'],s['audio_electrical_continuous_w'],'W audio:',
              f"{s['input_before_margin_w']:.2f}W input; {s['with_chosen20pct_margin_w']:.2f}W with chosen margin")


if __name__=='__main__':main()
