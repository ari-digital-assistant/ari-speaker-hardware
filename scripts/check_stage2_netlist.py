#!/usr/bin/env python3
"""Check KiCad's exported connectivity, independently of drawing coordinates.

This detects missing pins, merged nets and ineffective NC markers. It does not
establish that the intended circuit, pin assignments or power sequencing work.
"""
import csv
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def main():
    latest = json.loads((ROOT/'reports/stage2/latest-checks.json').read_text())
    folder = ROOT/latest['directory']
    xml = ET.parse(folder/'Ari-Speaker.xml')
    exported = {}
    for net in xml.findall('.//nets/net'):
        for node in net.findall('node'):
            key = (node.get('ref'), node.get('pin'))
            if key in exported:
                raise ValueError('Pin exported on multiple nets: '+str(key))
            exported[key] = net.get('name').lstrip('/')
    all_pins = list(csv.DictReader((ROOT/'reports/stage2/pin-net-review.csv').open()))
    intended = [p for p in all_pins if not p['reference'].startswith('#')]
    failures = []
    for pin in intended:
        key = (pin['reference'], pin['pin'])
        actual = exported.get(key)
        expected = pin['net']
        if expected == 'NC':
            ok = actual is None or actual.startswith('unconnected-')
        else:
            ok = actual == expected
        if not ok:
            failures.append(dict(reference=key[0], pin=key[1], expected=expected, actual=actual))
    # Cross-check quantities and the draft's intentional power-input break.
    drawn = json.loads((ROOT/'reports/stage2/drawn-components.json').read_text())
    intended_refs = {r['reference'] for r in drawn if r.get('physical',True)}
    actual_refs = {r.get('ref') for r in xml.findall('.//components/comp')}
    if intended_refs != actual_refs:
        failures.append(dict(error='Component references differ', missing=sorted(intended_refs-actual_refs), extra=sorted(actual_refs-intended_refs)))
    critical = {
        ('U501','26'): 'AMP_A_RAW', ('U501','23'): 'AMP_A_RAW',
        ('U501','17'): 'AMP_B_RAW', ('U501','20'): 'AMP_B_RAW',
        ('J501','1'): 'SPK_A_FILTERED', ('J501','2'): 'SPK_B_FILTERED',
        ('U1001','24'): 'USB_C_VBUS_RAW', ('U1002','5'): 'USB_C_VBUS_RAW',
        ('U1002','6'): 'HV_PROTECTED', ('U601','3'): 'LED_SPI_DATA',
        ('D701','1'): 'LED_DIN_02', ('D701','2'): 'GND',
        ('D701','3'): 'LED_DIN_01', ('D701','4'): '5V_PERIPH',
        ('SW801','ISO_COM'): 'PRIVACY_ISOLATE',
        ('SW801','LED_COM'): '5V_PRIVACY_HW',
        ('U1001','18'): 'PD_VBUS_SENSE', ('R1205','1'): 'USB_C_VBUS_RAW',
        ('R1205','2'): 'PD_VBUS_SENSE', ('Q1101','3'): 'EFUSE_EN_UVLO',
        ('R1101','1'): 'PD_VBUS_EN_N', ('R1101','2'): 'PD_PERMIT_N',
        ('D1101','1'): 'EFUSE_AUXOFF', ('D1101','2'): 'BUCK_EN',
    }
    for key, expected in critical.items():
        if exported.get(key) != expected:
            failures.append(dict(error='Critical boundary', reference=key[0], pin=key[1], expected=expected, actual=exported.get(key)))
    run_link = next(x for x in xml.findall('.//components/comp') if x.get('ref')=='R1101')
    if 'dnp' not in {p.get('name') for p in run_link.findall('property')}:
        failures.append(dict(error='R1101 programming interlock must remain DNP in exported schematic'))
    erc = json.loads((folder/'erc.json').read_text())
    violations = [dict(sheet=s['path'], **v) for s in erc['sheets'] for v in s['violations']]
    inputs = sorted((ROOT/'hardware').rglob('*.kicad_sch')) + sorted((ROOT/'hardware').rglob('*.kicad_sym'))
    result = dict(date=datetime.now().astimezone().isoformat(),
        status='pass_connectivity_export_only' if not failures else 'fail',
        reviewed_pin_dispositions=len(intended), virtual_source_markers=len(all_pins)-len(intended), symbol_units=len(drawn), unique_components=len(actual_refs),
        failures=failures, erc_violation_count=len(violations),
        erc_severity_counts={s:sum(v['severity']==s for v in violations) for s in ('error','warning','exclusion')},
        ignored_erc_categories=erc['ignored_checks'],
        input_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
        limitation='Checks exported net identities, not correctness of chosen circuit, pin sources, footprints or real hardware.')
    (folder/'connectivity-review.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('input_sha256','ignored_erc_categories')},indent=2))
    if failures:sys.exit(1)


if __name__ == '__main__':main()
