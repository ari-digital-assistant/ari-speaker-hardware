#!/usr/bin/env python3
"""DC arithmetic screens for drawn candidates, not simulation or validation."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    rtop=100_000; rbottom=22_000
    fbtop=74_200; fbbottom=10_000
    result={
        'date':'2026-11-26',
        'status':'conditional_DC_arithmetic_only',
        'buck_enable':{
            'resistors_ohm':[rtop,rbottom], 'nominal_input_V':20,
            'nominal_EN_V':20*rbottom/(rtop+rbottom),
            'at_28V_VIN_and_1pct_resistor_extremes_EN_V':28*(rbottom*1.01)/(rtop*.99+rbottom*1.01),
            'EN_absolute_max_V':6,
            'source':'TI SLVSGM3B sections5.1/5.5; references/datasheets/tps56837.pdf',
            'limits':'Excludes EN internal bias/current, transients and source tolerance; 28V is VIN absolute max, not approved operation. Divider is not PD contract qualification.'},
        'buck_feedback':{
            'resistors_ohm':[fbtop,fbbottom], 'nominal_reference_V':.6,
            'nominal_output_V':.6*(1+fbtop/fbbottom),
            'reference_min_V':.591,'reference_max_V':.609,
            'min_with_0p1pct_resistors_V':.591*(1+fbtop*.999/(fbbottom*1.001)),
            'max_with_0p1pct_resistors_V':.609*(1+fbtop*1.001/(fbbottom*.999)),
            'source':'TI SLVSGM3B electrical characteristics, full-temperature VFB',
            'limits':'Excludes feedback loading, dynamic regulation, ripple, layout and distribution drop; not a guaranteed CM5 input envelope.'},
        'rail_good_divider':{
            'pullup_ohm':10_000,'pulldown_ohm':100_000,'rail_V_assumed':3.3,
            'nominal_high_V':3.3*100_000/110_000,
            'limits':'Ignores leakage and tolerance; verify all receiving thresholds and rail-collapse waveforms.'},
        'flex_reverse_blocker':{
            'assumed_load_W':3,'assumed_voltage_V':5,'assumed_current_A':.6,
            'screen_Ron_ohm':.120,'DC_drop_V':.6*.120,'conduction_W':.6**2*.120,
            'source':'TI SLVSEZ8A electrical characteristics; 5V Ron bound under stated test conditions',
            'limits':'3W is a prior allocation, not a measured maximum. Does not cover startup, USB voltage limits, leakage or reverse-current transients.'},
    }
    assert result['buck_enable']['at_28V_VIN_and_1pct_resistor_extremes_EN_V']<6
    p=ROOT/'reports/stage2/circuit-screens.json';p.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
