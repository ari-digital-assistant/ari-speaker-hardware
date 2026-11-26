#!/usr/bin/env python3
"""Retain every KiCad Stage2 draft check, including failed/nonzero reports."""
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]


def main():
    stamp=datetime.now(ZoneInfo('Europe/London')).strftime('%Y%m%dT%H%M%S%f')
    folder=ROOT/'reports/stage2/checks'/stamp
    folder.mkdir(parents=True)
    cli=shutil.which('kicad-cli')
    if not cli:raise SystemExit('KiCad CLI not found')
    sch=ROOT/'hardware/mainboard/Ari-Speaker.kicad_sch'
    env=os.environ.copy()
    for k,p in [('SYMBOL','symbols'),('FOOTPRINT','footprints'),('3DMODEL','3dmodels')]:
        env['KICAD10_'+k+'_DIR']='/Applications/KiCad/KiCad.app/Contents/SharedSupport/'+p
    cmds=[('version',['version','--format','about']),
        ('pdf',['sch','export','pdf','--output',str(folder/'Ari-Speaker-review.pdf'),str(sch)]),
        ('netlist',['sch','export','netlist','--format','kicadxml','--output',str(folder/'Ari-Speaker.xml'),str(sch)]),
        ('erc',['sch','erc','--format','json','--severity-all','--exit-code-violations','--output',str(folder/'erc.json'),str(sch)])]
    records=[]
    for name,args in cmds:
        command=[cli]+args
        try:
            p=subprocess.run(command,cwd=sch.parent,env=env,capture_output=True,text=True,timeout=120)
            r=dict(check=name,command=command,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr)
        except subprocess.TimeoutExpired as ex:
            r=dict(check=name,command=command,exit_code=None,error='120s timeout',stdout=str(ex.stdout),stderr=str(ex.stderr))
        (folder/(name+'.log')).write_text(json.dumps(r,indent=2)+'\n')
        records.append(r)
        print(name,r.get('exit_code'),r.get('error',''),flush=True)
    result=dict(date=datetime.now(ZoneInfo('Europe/London')).isoformat(),directory=str(folder.relative_to(ROOT)),
        status='draft_checks_not_electrical_validation',checks=records)
    (folder/'commands.json').write_text(json.dumps(result,indent=2)+'\n')
    (ROOT/'reports/stage2/latest-checks.json').write_text(json.dumps(result,indent=2)+'\n')
    print(str(folder),flush=True)
    if any(r.get('exit_code') not in (0,5) for r in records):raise SystemExit(1)


if __name__=='__main__':main()
