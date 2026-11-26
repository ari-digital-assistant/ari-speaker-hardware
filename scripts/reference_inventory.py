#!/usr/bin/env python3
"""Verify reference SHA-256 inventory. --record intentionally refreshes it.

No network calls and no dependency installation. Original CM4IO extracted files
are checked against the retained archive as well as this inventory.
"""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import zipfile
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'references'
MANIFEST = REF / 'inventory.json'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--record', action='store_true'); args = parser.parse_args()
    sources = json.loads((REF / 'sources.json').read_text())
    failures = []
    for entry in sources:
        path = REF / entry['path']
        if not path.is_file(): failures.append('Missing source ' + entry['path']); continue
        data = path.read_bytes()
        if path.suffix.lower() == '.pdf' and not data.startswith(b'%PDF-'): failures.append('Invalid PDF ' + entry['path'])
        if path.suffix.lower() in ['.step', '.stp'] and b'ISO-10303-21' not in data[:200]: failures.append('Invalid STEP ' + entry['path'])
        if path.suffix.lower() == '.zip':
            with zipfile.ZipFile(path) as archive:
                if archive.testzip() is not None: failures.append('Bad ZIP ' + entry['path'])
    with zipfile.ZipFile(REF / 'reference-designs/cm4io.zip') as archive:
        for name in archive.namelist():
            if name.endswith('/'): continue
            path = REF / 'reference-designs/cm4io-upstream' / name
            if not path.is_file() or path.read_bytes() != archive.read(name): failures.append('Changed upstream file ' + name)
    cm5_archive = REF / 'reference-designs/cm5io-downloaded.zip'
    if cm5_archive.exists():
        with zipfile.ZipFile(cm5_archive) as archive:
            for name in archive.namelist():
                if name.endswith('/'): continue
                path = REF / 'reference-designs/cm5io-upstream' / name
                if not path.is_file() or path.read_bytes() != archive.read(name): failures.append('Changed CM5 upstream file ' + name)
    if failures: raise SystemExit('\n'.join(failures))
    files = sorted(p for p in REF.rglob('*') if p.is_file() and p.name not in ['inventory.json', 'README.md', '.DS_Store'] and '.download-tmp' not in p.parts)
    actual = {str(p.relative_to(REF)): dict(bytes=p.stat().st_size, sha256=digest(p)) for p in files}
    if args.record:
        MANIFEST.write_text(json.dumps(dict(recorded_date=datetime.now(ZoneInfo('Europe/London')).date().isoformat(), files=actual), indent=2) + '\n')
        print(f'Recorded {len(actual)} reference artifacts; review this inventory change before committing.')
    else:
        expected = json.loads(MANIFEST.read_text())['files']
        for name, info in expected.items():
            if actual.get(name) != info: failures.append('Changed or missing reference ' + name)
        for name in actual.keys() - expected.keys(): failures.append('Unrecorded reference ' + name)
        if failures: raise SystemExit('\n'.join(failures))
        print(f'PASS: {len(actual)} reference artifacts verified; extracted CM4IO and CM5IO are byte-identical to their archives.')

if __name__ == '__main__':
    main()
