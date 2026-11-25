#!/usr/bin/env python3
"""Read-only KiCad smoke checks on a disposable copy of the official CM4IO.

Outputs are tool diagnostics, never an Ari design or manufacturing release.
Does not install dependencies or change global KiCad configuration.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports/tooling'
WORK = OUT / 'work/cm4io'
UPSTREAM = ROOT / 'references/reference-designs/cm4io-upstream'
SUPPORT = Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport')

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copytree(UPSTREAM, WORK, dirs_exist_ok=True)
    cli = shutil.which('kicad-cli')
    if not cli:
        raise SystemExit('kicad-cli not found')
    env = os.environ.copy()
    for kind, folder in [('SYMBOL', 'symbols'), ('FOOTPRINT', 'footprints'), ('3DMODEL', '3dmodels')]:
        env[f'KICAD10_{kind}_DIR'] = str(SUPPORT / folder)
    checks = [
        ('version', ['version', '--format', 'about']),
        ('schematic-pdf-help', ['sch', 'export', 'pdf', '--help']),
        ('pcb-step-help', ['pcb', 'export', 'step', '--help']),
        ('pcb-gerber-help', ['pcb', 'export', 'gerbers', '--help']),
        ('pcb-drill-help', ['pcb', 'export', 'drill', '--help']),
        ('pcb-position-help', ['pcb', 'export', 'pos', '--help']),
        ('schematic-pdf', ['sch', 'export', 'pdf', '-o', str(OUT / 'reference-cm4io-schematic.pdf'), str(WORK / 'CM4IOv5.kicad_sch')]),
        ('reference-erc', ['sch', 'erc', '--format', 'json', '--severity-all', '--exit-code-violations', '-o', str(OUT / 'reference-erc.json'), str(WORK / 'CM4IOv5.kicad_sch')]),
        ('reference-drc', ['pcb', 'drc', '--format', 'json', '--severity-all', '--exit-code-violations', '-o', str(OUT / 'reference-drc.json'), str(WORK / 'CM4IOv5.kicad_pcb')]),
        ('reference-board-step', ['pcb', 'export', 'step', '--board-only', '--force', '-o', str(OUT / 'reference-cm4io-board-only.step'), str(WORK / 'CM4IOv5.kicad_pcb')]),
    ]
    results = []
    for name, args in checks:
        command = [cli] + args
        record = {'check': name, 'command': command}
        try:
            p = subprocess.run(command, env=env, capture_output=True, text=True, timeout=60)
            record.update(exit_code=p.returncode, stdout=p.stdout, stderr=p.stderr)
        except subprocess.TimeoutExpired as e:
            record.update(exit_code=None, error='Timed out after 60 seconds', stdout=str(e.stdout), stderr=str(e.stderr))
        (OUT / (name + '.log')).write_text(json.dumps(record, indent=2) + '\n')
        results.append(record)
        print(name, record.get('exit_code'), record.get('error', ''), flush=True)
    report = {'date': '2026-11-25', 'scope': 'Official CM4IO reference; NOT Ari design validation', 'checks': results}
    (OUT / 'toolchain-results.json').write_text(json.dumps(report, indent=2) + '\n')

if __name__ == '__main__':
    main()
