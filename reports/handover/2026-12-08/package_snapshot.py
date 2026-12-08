#!/usr/bin/env python3
"""Copy the requested project handover to Downloads without Git internals or voice audio."""
from pathlib import Path
import hashlib
import json
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
NAME = 'Ari-Speaker-Handover-2026-12-08'
TARGET = Path('/Users/keith/Downloads') / (NAME+'-project-snapshot.zip')

def main():
    names = subprocess.check_output(
        ['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z'],
        cwd=ROOT,
    ).decode().split('\0')
    files=[]
    for name in sorted(set(names)):
        if not name:
            continue
        p=ROOT/name
        if not p.is_file() or p.is_symlink():
            continue
        if name == 'reports/handover/2026-12-08/archive-checks.json':
            # The archive's own final checksum cannot be embedded in itself.
            continue
        if any(part in {'.git','.codex-attachments','__pycache__'} for part in p.relative_to(ROOT).parts):
            continue
        if p.suffix.lower() in {'.wav','.mp3','.flac','.m4a','.pem','.key'}:
            continue
        if p.name in {'.env','.DS_Store'} or p.name.startswith(('.env.','id_rsa','id_ed25519')):
            continue
        files.append((name,p))
    manifest={
        'date':'2026-12-08',
        'source_repository':str(ROOT),
        'head_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'working_tree_status':subprocess.check_output(['git','status','--short'],cwd=ROOT,text=True),
        'scope':'Working-file snapshot including dated reference originals and reports; not a manufacturing release or public redistribution approval',
        'excluded':'Git internals and host trust/firmware caches, chat attachments, symlinks, private voice audio and credential files',
        'files':[],
    }
    for name,p in files:
        data=p.read_bytes()
        manifest['files'].append({'path':name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
    guide='''ARI SPEAKER HANDOVER — 8 DECEMBER 2026

Open the accompanying Ari-Speaker-Handover-2026-12-08.html in any browser.
A copy is also inside ari-speaker-hardware/reports/handover/2026-12-08/.

This ZIP contains the current working project, including all 13 editable
schematic sheets, the latest retained schematic PDF and XML netlist, BOMs,
pin dispositions, engineering documents, scripts, reports and downloaded
manufacturer references with their existing notices.

Project: ari-speaker-hardware/hardware/mainboard/Ari-Speaker.kicad_pro
Latest review PDF:
ari-speaker-hardware/reports/stage2/checks/20261127T184805218806/Ari-Speaker-review.pdf

Stage 1 accepted. Stage 2 incomplete. No routed Ari PCB or manufacturing
release. Basic purchased-module USB audio works; the last double-talk
replay was unclear. Read the handover before continuing.

PROJECT-SNAPSHOT-MANIFEST.json lists exact source commit, working state,
file sizes and SHA256s. The snapshot may include local changes beyond its
named HEAD commit; inspect working_tree_status rather than assuming a
clean historical checkout. Git history itself is not in this ZIP; use the
original repository for branches and commits.

No SSH private keys, API credentials, Wi-Fi credentials, host trust files,
chat attachments or private voice recordings are included. Raw recordings
remain in /tmp on the Pi and may disappear on reboot. The vendor binary is
recoverable from its pinned URL/hash in the firmware metadata, and its Pi
copy was still present at handover.

Third-party reference files retain their own notices. This local handover
is not permission to republish them or send them as Ari manufacturing data.
'''
    with zipfile.ZipFile(TARGET,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        z.writestr('HANDOVER-START-HERE.txt',guide)
        z.writestr('PROJECT-SNAPSHOT-MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
        for name,p in files:
            z.write(p,'ari-speaker-hardware/'+name)
    with zipfile.ZipFile(TARGET) as z:
        corrupt=z.testzip()
        if corrupt:
            raise RuntimeError('ZIP CRC failed: '+corrupt)
        for required in ['hardware/mainboard/Ari-Speaker.kicad_pro',
                         'hardware/mainboard/Ari-Speaker.kicad_sch',
                         'documentation/stage2/DRAFT_SCHEMATIC_BOM.csv',
                         'reports/stage2/pin-net-review.csv',
                         'reports/stage2/checks/20261127T184805218806/Ari-Speaker-review.pdf']:
            assert 'ari-speaker-hardware/'+required in z.namelist(), required
    sha=hashlib.sha256(TARGET.read_bytes()).hexdigest()
    result={'archive':str(TARGET),'bytes':TARGET.stat().st_size,'sha256':sha,
            'project_files':len(files),'zip_crc_check':'passed','required_design_files':'present',
            'source_commit':manifest['head_commit'],'working_tree_status':manifest['working_tree_status']}
    (HERE/'archive-checks.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='working_tree_status'},indent=2))

if __name__=='__main__':
    main()
