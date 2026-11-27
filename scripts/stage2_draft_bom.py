#!/usr/bin/env python3
"""Export one row per drawn component, explicitly retaining missing selections."""
import csv
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    drawn=json.loads((ROOT/'reports/stage2/drawn-components.json').read_text())
    arch=list(csv.DictReader((ROOT/'documentation/architecture/PRELIMINARY_BOM.csv').open()))
    children=[]
    for name in ('POWER_COMPONENT_CANDIDATES.csv','AUXILIARY_AMP_CANDIDATES.csv'):
        children+=list(csv.DictReader((ROOT/'documentation/architecture'/name).open()))
    candidates=arch+children
    known=['SRP1038A-4R7M','SRP1038A-100M','GRM32ER71E226KE15L','C0805C684K5RACTU','PEC11R-4215F-S0024']
    rows=[];seen=set()
    for c in drawn:
        if not c.get('physical',True):continue
        if c['reference'] in seen:continue
        seen.add(c['reference'])
        mpn=next((n for n in known if n in c['value']),c['mpn'])
        match=next((r for r in candidates if r.get('mpn')==mpn),{})
        manufacturer=match.get('manufacturer','TBD')
        source=c['source'] or match.get('datasheet_or_primary_source','TBD')
        if mpn.startswith(('TPS','TAS','TMUX','TXU','SN74','STUSB','LM661')):
            manufacturer='STMicroelectronics' if mpn.startswith('STUSB') else 'Texas Instruments'
        if mpn=='MMBT3904LT1G':manufacturer='onsemi'
        if mpn=='BAT54H':manufacturer='Nexperia'
        if mpn=='WS2812B-2020-V6':manufacturer='Worldsemi'
        if mpn.startswith(('SRP','PEC11')):manufacturer='Bourns'
        if mpn.startswith('GRM'):manufacturer='Murata'
        if mpn.startswith('C0805'):manufacturer='KEMET'
        if c['reference']=='U101':
            manufacturer='Raspberry Pi; Amphenol'
        if source.startswith('Stage2 '):source='TBD; functional boundary only'
        if not source:source='TBD'
        rows.append(dict(reference=c['reference'],sheet=c['sheet'],quantity_drawn=1,value=c['value'],
            mpn=mpn,manufacturer=manufacturer,selection_status=c['status'],dnp=c.get('dnp',False),
            footprint=c['footprint'] or 'TBD; not assigned',package=match.get('package','TBD; verify exact MPN package drawing'),
            primary_source=source,estimated_GBP_unit_inc_VAT='TBD; Stage1 priced subsets not a quote for this draft',
            sourcing_and_alternatives='TBD; no live stock or assembly eligibility checked for this schematic; see architectural BOM for dated candidates'))
    p=ROOT/'documentation/stage2/DRAFT_SCHEMATIC_BOM.csv';p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    print(f'{len(rows)} drawn reference rows; draft inventory only, not a complete prototype or assembly BOM.')


if __name__=='__main__':main()
