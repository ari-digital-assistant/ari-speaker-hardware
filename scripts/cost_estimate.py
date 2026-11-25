#!/usr/bin/env python3
"""Gross GBP planning allowances. No verified quotations or stock promises."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUANTITIES = [1, 5, 10, 100]
# Per usable unit; the one-unit case absorbs prototype batch/setup minimums.
COSTS = {
    'PCB fabrication, carrier/control/privacy boards': [85, 18, 12, 4],
    'Assembly, setup, stencil and hand operations': [110, 32, 20, 7],
    'Electronic components including controls/connectors': [116, 85, 72, 48],
    'Compute Module CM4104032': [120, 118, 115, 108],
    'ReSpeaker Flex circular subsystem': [65, 62, 60, 54],
    'DMA105-4 driver, evaluation baseline': [26, 25, 24, 20],
    'One DMA105-PR, evaluation baseline': [17, 16, 15, 12],
    '19V/90W supply and UK mains lead': [42, 40, 38, 30],
    'PETG enclosure, grille, seals and damping': [30, 27, 24, 18],
    'Antenna, heatsink, cables and fixings': [16, 14, 12, 9],
    'Allocated shipping/import handling': [20, 10, 7, 4],
}

def main():
    folder = ROOT / 'reports/costs'; folder.mkdir(parents=True, exist_ok=True)
    totals = [sum(v[i] for v in COSTS.values()) for i in range(4)]
    lines = ['# Preliminary cost estimate — 25 November 2026', '',
             '**Planning estimates only. No verified quotation, reserved inventory or order exists.**', '',
             'All amounts are GBP per usable unit. Gross planning allowances include assumed UK VAT where applicable; import treatment, exchange rate, delivery and final supplier taxes must be reconciled with actual quotes. No current FX rate is asserted. Quantity reductions are assumed purchasing/setup amortization, not supplier price breaks.', '',
             '| Cost category | 1 unit | 5 units | 10 units | 100 units |',
             '| --- | ---: | ---: | ---: | ---: |']
    for name, values in COSTS.items():
        lines.append('| ' + name + ' | ' + ' | '.join(f'£{v:.0f}' for v in values) + ' |')
    for name, values in [
        ('Estimated unit subtotal', totals),
        ('Unit budget including 25% contingency', [v * 1.25 for v in totals]),
        ('Batch subtotal', [v * q for v, q in zip(totals, QUANTITIES)]),
        ('Batch budget including 25% contingency', [v * q * 1.25 for v, q in zip(totals, QUANTITIES)]),
    ]:
        lines.append('| **' + name + '** | ' + ' | '.join(f'**£{v:,.0f}**' for v in values) + ' |')
    lines += ['', '## Assumptions and limits', '',
              '- The one-unit case charges small PCB/assembly minimums, stencil and setup to one usable prototype. Extra bare/assembled boards may remain. Actual assembler MOQ and hand-assembly scope are not quoted.',
              '- Fabrication includes a four-layer carrier plus simpler control/privacy boards; no outline/area, stack-up or panel is frozen. Assembly includes fine-pitch connectors, exposed-pad ICs and hand-fitted mechanics. These dominate low-volume uncertainty.',
              '- Electronic components allowance is a rounded architectural BOM budget, not a priced schematic BOM. The preliminary CSV includes alternative/TBD rows that are not additive selections. Final passives, protection, magnetics, connectors and sourcing fees can change it.',
              '- The baseline is one DMA105-4 plus one PR, used for comparing costs only. It is not signed off as meeting the acoustic target. Add roughly £17 at quantity one for a second PR; a two-way/larger-driver redesign needs a new amplifier, acoustic and cost budget, not a simple driver-price swap.',
              '- Prices of exact CM4/CM5 UK variants and Seeed stock could not be reliably verified. £120 and £65 quantity-one figures are conservative gross allowances, not observed offers. CM4 price sensitivity of ±£25 changes the unit total by the same amount. No comparative CM5 saving/premium is established.',
              '- The manufacturer Seeed Flex product/SKU is verified; a manufacturer-authored product sheet indexed by Mouser lists $54.90 excluding VAT, dated October 2026. It is a dated indicator, not a UK delivered quotation. Do not convert it using an invented current FX rate.',
              '- LCSC C478472 is a verified TAS5805MPWPR listing and C143790 a PEC11R encoder listing. Neither establishes current JLC assembly eligibility, live stock, rotation mapping or landed cost. Other supplier IDs are intentionally TBD.',
              '- Exact adapter certification/plug/UK lead, antenna kit, acoustic fabric, heatsink and shipping must be priced before purchase. No tooling, electronics engineer fee, engineering labour, measurement instruments, software/licensing/certification or failed/revised PCB spins are included.',
              '- Unit totals are uncertain by at least ±35% at this stage; the 25% contingency is a budget reserve, not a statistical confidence interval or guaranteed ceiling. 100-unit estimates do not authorize mass production.',
              '', '## Relationship to the earlier £250 estimate', '',
              'Integration has not demonstrated a saving below £250. The conservative baseline is about £647 for one first usable custom prototype, £399 each at ten, and £314 each at 100 before contingency. A previous off-the-shelf estimate and a custom-board development build are different purchasing cases. Reprice after schematic/rough placement and obtain an actual fabrication/assembly quotation before optimizing. Do not sacrifice privacy, thermal margin or music performance to force an unsupported target.',
              '', '## Source routes', '',
              '- Raspberry Pi exact configurations: https://www.raspberrypi.com/products/compute-module-4/ and https://www.raspberrypi.com/products/compute-module-5/',
              '- Seeed SKU 100005504: https://www.seeedstudio.com/reSpeaker-Flex-XVF3800-Circular-4-p-6737.html ; dated manufacturer-authored sheet: https://www.mouser.com/datasheet/3/1361/1/100005504.pdf',
              '- Assembly capability/format research: https://jlcpcb.com/capabilities/pcb-assembly-capabilities and https://jlcpcb.com/help/article/bill-of-materials-for-pcb-assembly',
              '- Parts listings: https://www.lcsc.com/product-detail/C478472.html and https://www.lcsc.com/product-detail/C143790.html',
              '', 'Generated by `scripts/cost_estimate.py`; edit the input allowances in that script and regenerate.']
    (ROOT / 'documentation/calculations/COST_ESTIMATE.md').write_text('\n'.join(lines) + '\n')
    report = dict(date='2026-11-25', currency='GBP', status='estimate_not_quote',
                  quantities=QUANTITIES, per_unit_categories=COSTS, per_unit_totals=totals,
                  contingency_fraction=0.25)
    (folder / 'cost-results.json').write_text(json.dumps(report, indent=2) + '\n')
    with (folder / 'cost-estimate.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['category'] + [f'qty_{q}_GBP_per_unit' for q in QUANTITIES])
        for name, values in COSTS.items(): w.writerow([name] + values)
        w.writerow(['total'] + totals)
    print(dict(zip(QUANTITIES, totals)))

if __name__ == '__main__':
    main()
