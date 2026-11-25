#!/usr/bin/env python3
"""Stage 1 geometry/load/cost screening; not acoustic simulation or validation."""
import json
import math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
# Creator's preferred envelope, 2026-11-25. Cylinder and wall are study assumptions.
height_mm, width_mm, depth_mm = 200, 150, 150
wall_mm = 3
# Supplier displayed EUR prices checked 2026-11-25; not UK delivered prices.
woofer_eur, tweeter_eur = 36.45, 14.95
# ND20FA-6 manufacturer nominal impedance and catalogue DC resistance.
tweeter_nominal_ohm, tweeter_re_ohm = 6, 5.2
result = {
    'date': '2026-11-25',
    'status': 'screening_only_not_validated_or_creator_selected',
    'preferred_envelope_mm_HWD': [height_mm, width_mm, depth_mm],
    'assumptions': {'shape': 'cylinder or rectangular bounding box, not selected',
                    'wall_mm': wall_mm, 'four_tweeter_network': 'two series pairs in parallel'},
    'external_box_bounding_volume_l': height_mm * width_mm * depth_mm / 1e6,
    'external_cylinder_volume_l': math.pi * (width_mm / 2) ** 2 * height_mm / 1e6,
    'empty_cylinder_inside_walls_l': math.pi * (width_mm / 2-wall_mm) ** 2 * (height_mm-2*wall_mm) / 1e6,
    'maximum_square_board_side_in_inner_circle_mm': (width_mm-2*wall_mm)/math.sqrt(2),
    'four_tweeter_nominal_equivalent_ohm': (2*tweeter_nominal_ohm)/2,
    'four_tweeter_dc_equivalent_ohm': (2*tweeter_re_ohm)/2,
    'one_woofer_one_tweeter_displayed_eur': round(woofer_eur+tweeter_eur,2),
    'one_woofer_four_tweeters_displayed_eur': round(woofer_eur+4*tweeter_eur,2),
    'three_extra_tweeters_displayed_eur': round(3*tweeter_eur,2),
    'excluded_costs': ['UK tax adjustment, conversion and delivery', 'radiators or ports',
                      'crossover/filter parts', 'amplifier and all other electronics',
                      'PCB fabrication/assembly', 'enclosure/diffusers and hardware'],
    'limitations': ['No proven fit; internal volume is empty before any components/chambers',
                    'No polar response, interference, bass excursion or crossover simulation',
                    'Equivalent nominal/DC resistance is not minimum crossover input impedance',
                    'No parts purchase, driver count or amplifier topology approved'],
    'sources': {
        'woofer': 'https://www.daytonaudio.com/product/55/nd105-4-4-aluminum-cone-midbass-driver-4-ohm',
        'tweeter': 'https://www.daytonaudio.com/product/60/nd20fa-6-3-4-neodymium-dome-tweeter-6-ohm',
        'woofer_price': 'https://www.soundimports.eu/en/dayton-audio-nd105-4.html',
        'tweeter_price': 'https://www.soundimports.eu/en/dayton-audio-nd20fa-6.html',
    },
}
p = ROOT/'reports/calculations/omni-screening.json'
p.write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result, indent=2))
