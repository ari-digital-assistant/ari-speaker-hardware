#!/usr/bin/env python3
"""Price evidenced portions without filling unpriced engineering with allowances."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    folder = ROOT / 'reports/costs'
    sources = json.loads((folder/'stage1-closeout-sources.json').read_text())
    ledger = {}
    for date in ('2026-11-25', '2026-11-26'):
        for r in json.loads((folder/f'live-component-prices-{date}.json').read_text())['records']:
            ledger[r['mpn']] = dict(url=r['url'], stock=r['advertised_stock'],
                tiers_usd=[[p['minimum_quantity'],p['unit_price']] for p in r['prices']], date=date)
    for r in sources['new_component_prices']:
        ledger[r['mpn']] = dict(r, date=sources['date'])
    # These are disjoint fitted parts: no architectural bundle/child double count.
    parts = [('10164227-1001A1RLF',2,1), ('TAS5805MPWPR',1,1),
        ('TPS56838RPAR',1,1), ('TPS259470ARPWR',1,1), ('STUSB4500QTR',1,1),
        ('TMUX1574PWR',3,1), ('SN74LVC1G17DBVT',1,5),
        ('WS2812B-2020-V6',24,5), ('TXU0101DCKR',1,1),
        ('PEC11R-4215F-S0024',1,1), ('TPS22975DSGR',1,1),
        ('TPS7A2033PDBVR',1,5), ('TPS3808G33DBVR',1,1), ('TXU0104PWR',1,1),
        ('SRP1038A-100M',2,1), ('C0805C684K5RACTU',2,5),
        ('SRP1038A-4R7M',1,1), ('GRM32ER71E226KE15L',2,5)]
    gbp_per_eur = sources['fx']['gbp_per_eur']
    gbp_per_usd = gbp_per_eur/sources['fx']['usd_per_eur']
    vat = 1.20  # Explicit modelling assumption, not a destination checkout result.
    result = dict(date=sources['date'], status='partial_priced_coverage_not_total',
        gbp_per_usd=gbp_per_usd, gbp_per_eur=gbp_per_eur, vat_assumption=.20,
        source_ledger='reports/costs/stage1-closeout-sources.json', batches=[])
    for qty in (1,5,10,100):
        priced=[]
        for mpn, fitted, multiple in parts:
            r = ledger[mpn]
            purchase = math.ceil(qty*fitted/multiple)*multiple
            tier = max((p for p in r['tiers_usd'] if p[0]<=purchase),key=lambda p:p[0])
            priced.append(dict(mpn=mpn,fitted_per_unit=fitted,purchase_quantity=purchase,
                currency='USD',unit_price=tier[1],batch_cost_usd=purchase*tier[1],
                observed_stock=r['stock'],within_observed_stock=purchase<=r['stock'],
                source=r['url'],source_date=r['date']))
        # No unverified volume discounts: same observed external-part rate at every qty.
        externals = dict(compute_module=106.06*vat*qty,
            microphone=54.90*gbp_per_usd*vat*qty,
            three_acoustic_parts=(30.12+12.36+12.36)*gbp_per_eur*vat*qty,
            charger_and_cable=(24.99+7.99)*qty,passive_cooler=4.80*qty)
        # Fabrication proxy: one carrier + two DIFFERENT daughterboard designs.
        pcbqty=max(5,qty)
        carrier={5:25.70,10:32.90,100:176.70}[pcbqty]
        small={5:5.20,10:6.30,100:42.70}[pcbqty]
        pcb_gbp=(carrier+2*small)*gbp_per_usd*vat
        parts_gbp=sum(x['batch_cost_usd'] for x in priced)*gbp_per_usd*vat
        subtotal=sum(externals.values())+pcb_gbp+parts_gbp
        # Published FEES only. Counts are transparent sensitivity assumptions,
        # not an Ari CPL or a confirmed service offer.
        fee_scenarios=[]
        for mode in ('economic','standard'):
            designs=3
            if mode=='economic':
                fixed=designs*(8.18+1.53)+20*3.07
                fixture=0
            else:
                fixed=designs*(25.56+8.21)+40*1.53
                fixture=designs*(16.42 if qty<30 else 24.63 if qty<100 else 41.04)
            smt=qty*600*.0016
            manual=qty*24*.0164+3.58
            fees=fixed+fixture+smt+manual
            fee_scenarios.append(dict(service=mode,designs=designs,
                assumed_total_feeder_lines=20 if mode=='economic' else 40,
                assumed_smt_joints_per_complete_unit=600,
                assumed_manual_joints_per_complete_unit=24,
                batch_fee_model_usd=fees,per_complete_unit_gbp=fees*gbp_per_usd*vat/qty,
                priced_coverage_plus_fees_per_unit_gbp=(subtotal+fees*gbp_per_usd*vat)/qty,
                limit='Not full assembly cost: actual BOM/CPL/process eligibility/minima, x-ray, attrition, handling and quote-specific fees unresolved. Not an upper/lower bound.'))
        result['batches'].append(dict(quantity=qty,priced_ic_control_filter_parts=priced,
            external_parts_batch_gbp=externals,priced_electronics_batch_gbp=parts_gbp,
            fabrication_proxy_batch_gbp=pcb_gbp,
            priced_subset_batch_gbp=subtotal,priced_subset_per_complete_unit_gbp=subtotal/qty,
            fabrication_quantity_per_design=pcbqty,assembly_fee_sensitivities=fee_scenarios,
            sourcing_shortfalls=[x['mpn'] for x in priced if not x['within_observed_stock']],
            complete_total_gbp=None))
    result['unpriced_required']=sources['unpriced_required']
    result['design_covered']='Historical Stage1 proposal26November2026; does not price the current Stage2 schematic or its changed quantities'
    result['limits']=['Stage2 increases LDO/status-buffer quantities and adds amp-bus isolation, ideal diodes and PD support; these are not priced here', 'No invented allowance or blanket contingency added to missing parts',
        'Mixed currencies converted using retained ECB23November reference;20pctVAT is a model',
        'No shipping, payment FX, import duty/handling, print/reprint costs or engineering/reviewer fees',
        'Chargers, passive crossover and microphone interface remain conditional proposals',
        'Fabrication dimensions are pricing proxies, not approved outlines or proof of fit',
        'Out-of-stock CM5/woofer and insufficient25-observed supervisor stock prevent treating this as an orderable basket',
        'Lab equipment, sacrificial bench fixtures, reference speaker and development IO board are separate project costs']
    assert len({p[0] for p in parts})==len(parts)
    assert all(x['complete_total_gbp'] is None for x in result['batches'])
    assert all(next(p for p in x['priced_ic_control_filter_parts'] if p['mpn']=='WS2812B-2020-V6')['purchase_quantity']%5==0 for x in result['batches'])
    (folder/'stage1-cost-coverage.json').write_text(json.dumps(result,indent=2)+'\n')
    lines=['# Stage 1 sourced cost coverage','', '26 November 2026. **These are incomplete priced subtotals, not complete prototype prices.**', '',
        '**Historical coverage:** these quantities price the26November Stage1 proposal, not the current Stage2 schematic. Stage2 adds support ICs and increases LDO/status-buffer quantities; the current build cost remainsTBD. See the draft schematic BOM.', '',
        'The original all-in allowance totals remain withdrawn. A precise total cannot be obtained honestly from an incomplete architectural BOM. This report prices the evidenced parts and shows published manufacturing-fee sensitivity without guessing the missing prices.', '',
        'Sources: [dated source ledger](../../reports/costs/stage1-closeout-sources.json), [machine-readable calculations](../../reports/costs/stage1-cost-coverage.json), [run log](../../reports/costs/stage1-cost-coverage.log).', '',
        '## Comparable per-unit figures', '',
        '| Finished units | Priced parts + bare-board proxy | Plus economic fee scenario | Plus standard fee scenario | Complete delivered cost |',
        '| ---: | ---: | ---: | ---: | --- |']
    for b in result['batches']:
        a=b['assembly_fee_sensitivities']
        lines.append(f"| {b['quantity']} | £{b['priced_subset_per_complete_unit_gbp']:.2f} | £{a[0]['priced_coverage_plus_fees_per_unit_gbp']:.2f} | £{a[1]['priced_coverage_plus_fees_per_unit_gbp']:.2f} | TBD |")
    b=result['batches'][0]
    lines += ['', '**Do not read the economic and standard columns as a complete-cost range.** Both omit required items. Economic eligibility is unproven; the standard scenario is not a guaranteed ceiling. Volume figures use observed component tiers but no assumed discount on modules, drivers, charger or cooler; sourcing gaps remain.', '',
        '## One-prototype priced breakdown','', '| Category | Modelled GBP including assumed VAT |','| --- | ---: |']
    for k,v in b['external_parts_batch_gbp'].items():lines.append(f"| {k.replace('_',' ')} | £{v:.2f} |")
    lines += [f"| 18 priced IC/control/filter/socket lines, including minimum buys | £{b['priced_electronics_batch_gbp']:.2f} |",
        f"| Bare boards:5 carrier +5 controls +5 interposer pricing proxies | £{b['fabrication_proxy_batch_gbp']:.2f} |", '',
        '## Manufacturing assumptions','',
        'Fabrication uses observed JLC web-calculator prices for a100×100mm four-layer ENIG carrier and two separate60×60mm two-layer lead-free-HASL daughterboard designs. Board quantities5/10/100 were priced without uploading files, saving a cart or ordering. Normal100-carrier lead time is5–6days; expedited and inherited plugged-via observations are excluded. Actual design may require different outline, finish, layer count or process.', '',
        'Assembly is a calculation from the JLC tariff updated22October2026, not an Ari quote:3design setups/stencils,20extended feeder lines for economic or40total feeder lines for standard,600SMT joints and24manual joints per complete unit, plus one hand-labor charge. Standard fixtures use published quantity bands. All counts are chosen sensitivity assumptions; real counts, paneling and service minima are unverified. X-ray, attrition, handling and other applicable charges are not included.', '',
        '## Enclosure material comparator','',
        'The creator owns the A1Mini, so no new printer purchase is included. Bambu’s HF URL redirected to PETGMatte; the displayed single-roll/MSRP comparator was£12.99 per1kg refill includingVAT, versus a promotional10-roll headline£7.79 that is not used. The retained PETGMatte sheet gives1.37g/cm³. An illustrative150mm-diameter×200mm-high cylinder with3mm walls/end caps contains about375cm³ of shell before openings/internal structure: about514g or£6.68 consumed material at that comparator. This is **not a sliced Ari enclosure** or a selected material. Braces, guides, knob, supports, waste, electricity, shipping and reprints are unpriced; cash purchase may require a whole spool and an available reusable spool.', '',
        '## Required costs still missing','', *['- '+x for x in result['unpriced_required']], '',
        'A complete build estimate must additionally say whether bring-up equipment, development boards, paid independent review and labour are included. None is silently priced at zero here.']
    (ROOT/'documentation/calculations/STAGE1_COST_COVERAGE.md').write_text('\n'.join(lines)+'\n')
    print('PASS: duplicate/minimum-purchase/unknown-total checks')
    for b in result['batches']:
        print(b['quantity'], f"priced subset £{b['priced_subset_per_complete_unit_gbp']:.2f}/unit; complete total TBD",'stock shortfalls:',','.join(b['sourcing_shortfalls']) or 'none among18priced lines')


if __name__=='__main__':
    main()
