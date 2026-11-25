#!/usr/bin/env python3
"""Updated CM5/no-host-USB allocation scenarios; not measured power maxima."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
loads={'cm5_5v_2p5a_design_capacity':12.5,'flex_allocation':3.0,
       'led_24x60ma_comparison_allocation':7.2,'carrier_controls_and_3v3_allocation':2.0}
buck_eff=.90;amp_eff=.88;other_input=.5
five=sum(loads.values())
r=dict(date='2026-11-25',status='design_allocation_not_measured_or_final',
 assumptions=dict(five_v_loads_w=loads,buck_efficiency=buck_eff,amp_efficiency=amp_eff,
                  input_overhead_w=other_input,margin_fraction=.2,voltage=19),
 source='CM5 datasheet Release 4 build 19 November 2026, Appendix B.3: accommodate 5V at up to 2.5A; external-rail loads separate',
 five_v_power_w=five,five_v_current_a=five/5,five_v_capacity_with_20pct_margin_a=five/5*1.2,
 scenarios=[])
for audio in [15,20,25,30]:
 total=five/buck_eff+audio/amp_eff+other_input
 r['scenarios'].append(dict(audio_electrical_output_w=audio,input_w=total,input_at_19v_a=total/19,
 required_adapter_w_with_20pct_margin=total*1.2,buck_loss_w=five*(1/buck_eff-1),amp_loss_w=audio*(1/amp_eff-1)))
r['limitations']=['Module capacity is not workload measurement or permission to exceed connector ratings',
'LED/microphone/carrier loads and efficiencies are explicit unmeasured allocations; verify exact BOM and loads',
'No USB accessory host load; no independent Ethernet power saving assumed',
'Audio scenarios do not establish safe full-band driver power or crossover loss',
'Current envelope, inrush, transients, cable drop, derating and thermal performance require qualification']
p=ROOT/'reports/calculations/cm5-power-budget.json';p.write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
