#!/usr/bin/env python3
"""Check research-package integrity and scope; never claim hardware validation."""
import csv
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]

def main():
    results = []
    failures = []
    def check(name, condition, detail):
        results.append((name, bool(condition), detail))
        if not condition: failures.append(name + ': ' + detail)
    required = ['AGENTS.md', 'README.md', 'documentation/requirements/ORIGINAL_BRIEF.md',
                'documentation/requirements/REQUIREMENTS.md', 'documentation/architecture/SYSTEM_ARCHITECTURE.md',
                'documentation/architecture/AUDIO_AND_PRIVACY.md', 'documentation/architecture/PRELIMINARY_BOM.csv',
                'documentation/calculations/POWER_AUDIO_ACOUSTICS.md', 'documentation/calculations/COST_ESTIMATE.md',
                'documentation/decisions/DECISION_REGISTER.md', 'documentation/review/STAGE1_DECISION_PACKET.md',
                'documentation/review/RISK_REGISTER.md', 'documentation/testing/VALIDATION_PLAN.md',
                'reports/tooling/TOOLCHAIN.md', 'references/README.md', 'mechanical/README.md', 'manufacturing/README.md']
    check('Required research documents', all((ROOT / f).is_file() for f in required), f'{len(required)} required files')
    files = [ROOT / 'README.md', ROOT / 'AGENTS.md', ROOT / 'references/README.md']
    for directory in ['documentation', 'hardware', 'mechanical', 'manufacturing', 'reports']:
        files.extend(p for p in (ROOT / directory).rglob('*.md') if 'work' not in p.parts)
    missing = []
    link_count = 0
    for p in files:
        for match in re.finditer(r'\[[^\]]*\]\(([^)]+)\)', p.read_text()):
            target = match.group(1).split('#')[0]
            if not target or re.match(r'[a-zA-Z]+:', target): continue
            link_count += 1
            if not (p.parent / target).exists(): missing.append(str(p.relative_to(ROOT)) + ' -> ' + target)
    check('Local document links', not missing, f'{link_count} local links checked; ' + '; '.join(missing))
    with (ROOT / 'documentation/architecture/PRELIMINARY_BOM.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    fields = ['item_id', 'manufacturer', 'mpn', 'selection_status', 'electrical_specification', 'package',
              'datasheet_or_primary_source', 'estimated_GBP_unit_inc_VAT', 'availability_and_assembly_status']
    core_ids = {'CM', 'MIC', 'AMP', 'BUCK', 'EFUSE', 'PRIVSIGNAL', 'RAIL3V3', 'PERIPH5V', 'RAILGOOD', 'AMPDOMAIN'}
    check('Architectural BOM fields', core_ids.issubset({r['item_id'] for r in rows}) and all(all(r.get(k) for k in fields) for r in rows),
          f'{len(rows)} rows; TBD is explicit and not a verified part')
    check('BOM item IDs unique', len({r['item_id'] for r in rows}) == len(rows), 'No duplicate item IDs')
    parent_ids = {r['item_id'] for r in rows}
    child_failures = []
    for name in ['POWER_COMPONENT_CANDIDATES.csv', 'AUXILIARY_AMP_CANDIDATES.csv']:
        with (ROOT / 'documentation/architecture' / name).open(newline='') as f:
            children = list(csv.DictReader(f))
        if not children or len({r['item_id'] for r in children}) != len(children):
            child_failures.append(name + ': missing or duplicate rows')
        for r in children:
            if r['parent_architectural_item'] not in parent_ids or any(not value for value in r.values()):
                child_failures.append(name + ': invalid parent or empty field for ' + r['item_id'])
    check('Expanded candidate BOM integrity', not child_failures,
          '; '.join(child_failures) if child_failures else 'Parent bundles exist, candidate fields filled, child IDs unique; not an assembly BOM')
    cost = json.loads((ROOT / 'reports/costs/cost-results.json').read_text())
    check('Cost status disclosed', cost['status'] == 'total_cost_not_established' and
          cost['per_unit_totals'] == [None] * 4,
          'Current totals are TBD; unverified allowance model withdrawn')
    c = json.loads((ROOT / 'reports/calculations/engineering-results.json').read_text())
    check('Power budget internally consistent', abs(sum(c['assumed_5v_loads_w'].values()) / 5 - c['five_v_current_a']) < 1e-9,
          'Allocated 5V loads agree with current; not a measured worst-case limit')
    tool = json.loads((ROOT / 'reports/tooling/toolchain-results.json').read_text())
    by_name = {x['check']: x for x in tool['checks']}
    check('Recorded KiCad execution', all(by_name[x]['exit_code'] == 0 for x in ['version', 'schematic-pdf', 'reference-board-step']),
          'Reference PDF/STEP exports exit 0; warnings retained')
    check('Reference violations retained', by_name['reference-erc']['exit_code'] == 5 and by_name['reference-drc']['exit_code'] == 5,
          'Nonzero ERC/DRC is disclosed, not changed to a pass')
    check('PDF/STEP file signatures', (ROOT / 'reports/tooling/reference-cm4io-schematic.pdf').read_bytes().startswith(b'%PDF-') and
          (ROOT / 'reports/tooling/reference-cm4io-board-only.step').read_bytes().startswith(b'ISO-10303-21;'),
          'Basic file identity only; no claim of geometric/electrical correctness')
    stage_status = json.loads((ROOT / 'reports/stage1/exit-status.json').read_text())
    check('Current authorized design scope', (stage_status.get('stage2_authorized') or not list((ROOT / 'hardware').rglob('*.kicad_sch'))) and not list((ROOT / 'hardware').rglob('*.kicad_pcb')),
          'Stage2 schematics explicitly authorized26November2026; no Ari PCB/routing created')
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/reference_inventory.py')], cwd=ROOT, text=True, capture_output=True)
    check('Reference integrity', proc.returncode == 0, (proc.stdout + proc.stderr).strip())
    run_date = datetime.now(ZoneInfo('Europe/London')).strftime('%d %B %Y')
    lines = ['# Stage 1 research-package checks', '', f'Date: {run_date}.', '',
             '**These checks assess files, arithmetic and recorded tool behavior. They are not electrical, privacy, acoustic, safety or manufacturing validation.**', '',
             '| Check | Result | Evidence / limit |', '| --- | --- | --- |']
    for name, success, detail in results:
        lines.append(f'| {name} | {"PASS" if success else "FAIL"} | {detail} |')
    lines += ['', 'Physical tests: **not performed**. ReSpeaker Flex component choice: **creator-approved 25 November 2026**, subject to interface/privacy checks. Rear power-button behavior: **creator-approved 25 November 2026**; exact circuit/timing and other architectural choices pending. Mono output: **creator-approved 25 November 2026**; amplifier/driver/interface choices remain proposed. CM5 wireless / 4GB / 32GB component direction: **creator-approved 25 November 2026**; CM4-based reference circuits and power allocations require CM5 review. Ari schematic ERC: **now retained in reports/stage2; not a Stage1 validation result**. No Ari PCB/DRC. Reference ERC/DRC contain violations and inherited ignored categories as documented in `tooling/TOOLCHAIN.md`.', '',
              'Reproduce: `/usr/bin/python3 scripts/check_stage1.py`.']
    status_path = ROOT / 'reports/stage1/exit-status.json'
    if status_path.exists():
        stage_status = json.loads(status_path.read_text())
        if stage_status.get('stage1_accepted'):
            lines += ['', 'Creator status update26November2026: **Stage1 requirements/research complete and accepted with primary/fallback alternatives**. Stage2 schematic work is explicitly authorized and in progress; see the Stage2 review. Exact circuit/performance/privacy checks and complete cost remain open; acceptance is not a hardware test result. See `../documentation/review/STAGE2_HANDOFF.md`.']
    (ROOT / 'reports/STAGE1_CHECKS.md').write_text('\n'.join(lines) + '\n')
    for name, success, detail in results: print(('PASS' if success else 'FAIL'), name, '-', detail.rstrip())
    if failures: raise SystemExit(1)

if __name__ == '__main__':
    main()
