#!/usr/bin/env python3
"""ND105-4 + DMA105-PR linear screening. No acoustic/physical validation."""
import csv, hashlib, json, math, subprocess, sys
from pathlib import Path
import engineering_calculations as model
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'reports/calculations'
ND = dict(re=3.7, le=.00076, fs=78.7, qms=7.42, mms=.0074,
          cms=.00055, sd=.00515, bl=4.52, xmax=.004)
# Manufacturer values; original archived ND105-4 sheet, page 1.
def main():
    outputs = [OUT/'engineering-results.json', OUT/'bass-model.csv']
    before = {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in outputs}
    proc = subprocess.run([sys.executable,str(ROOT/'scripts/engineering_calculations.py')],capture_output=True,text=True)
    after = {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in outputs}
    if proc.returncode or before != after: raise RuntimeError('Legacy default-model outputs changed; inspect before proceeding')
    (OUT/'compact-bass-legacy-check.json').write_text(json.dumps(dict(command='scripts/engineering_calculations.py',exit_code=proc.returncode,sha256_before=before,sha256_after=after,identical=True),indent=2)+'\n')
    fs_from_params=1/(2*math.pi*math.sqrt(ND['mms']*ND['cms']))
    qes_from_params=2*math.pi*ND['fs']*ND['mms']*ND['re']/ND['bl']**2
    assert abs(fs_from_params-ND['fs'])<1
    assert abs(qes_from_params-.66)<.03
    test_mass=model.pr_mass(1.6,1,55)
    zero=model.bass(100,0,1.6,1,test_mass,65,driver=ND)
    full=model.bass(100,10,1.6,1,test_mass,65,driver=ND)
    half=model.bass(100,5,1.6,1,test_mass,65,driver=ND)
    assert zero['driver_peak_mm']==0 and zero['pr_peak_mm']==0 and zero['copper_w']==0
    assert abs(half['driver_peak_mm']/full['driver_peak_mm']-.5)<1e-12
    assert abs(half['pr_peak_mm']/full['pr_peak_mm']-.5)<1e-12
    assert abs(half['copper_w']/full['copper_w']-.25)<1e-12
    (OUT/'compact-bass-sanity-checks.json').write_text(json.dumps(dict(status='arithmetic_checks_passed_not_hardware_validation',fs_from_mms_cms_hz=fs_from_params,qes_from_motor_parameters=qes_from_params,zero_voltage=True,linear_displacement_scaling=True,quadratic_copper_loss_scaling=True),indent=2)+'\n')
    cases=[]; curves=[]
    for volume in [1.2,1.6,2.0]:
      for count in [1,2]:
       for fb in [50,55,60]:
        mass=model.pr_mass(volume,count,fb)
        for hp in [0,55,65,75]:
         points=[model.bass(20*25**(i/400),10,volume,count,mass,hp,driver=ND) for i in range(401)]
         d=max(points,key=lambda p:p['driver_peak_mm']);pr=max(points,key=lambda p:p['pr_peak_mm'])
         # 80% of nominal excursion is an illustrative screening margin, not a safe rating.
         scale=min(.8*ND['xmax']*1000/d['driver_peak_mm'], .8*model.PR['xmax']*1000/pr['pr_peak_mm'])
         cases.append(dict(net_l=volume,pr_count=count,fb_hz=fb,hpf_hz=hp,
             pr_mass_g=mass*1000,pr_added_mass_g=(mass-model.PR['mms'])*1000,
             mass_feasibility='nonnegative added mass; attachment limit unverified' if mass>=model.PR['mms'] else 'below bare PR moving mass; not achievable by adding mass; reject absent documented removable mass',
             driver_peak_at_10vrms_mm=d['driver_peak_mm'],driver_peak_freq_hz=d['f_hz'],
             pr_peak_at_10vrms_mm=pr['pr_peak_mm'],
             illustrative_80pct_excursion_voltage_vrms=10*scale,
             equivalent_nominal_4ohm_w=(10*scale)**2/4))
         for point in points: curves.append(dict(net_l=volume,pr_count=count,fb_hz=fb,hpf_hz=hp,**point))
    with (OUT/'compact-bass-curves.csv').open('w',newline='') as f:
      w=csv.DictWriter(f,fieldnames=list(curves[0]),lineterminator='\n');w.writeheader();w.writerows(curves)
    result=dict(date='2026-11-25',status='linear_screening_not_physical_validation',driver='ND105-4',
       driver_parameters_si=ND,pr='DMA105-PR',voltage_vrms=10,
       static_sag_from_mms_cms_mm=9.81*ND['mms']*ND['cms']*1000,
       frequency_hz=[20,500],leakage='Q=10 at 60Hz, assumed',
       limitations=['No waveguide/baffle/directivity/crossover model','No thermal compression, nonlinearities or measured box loss',
                    'No physical fit or PR added-mass limit verified','Power equivalents use nominal 4ohm; actual input varies with impedance',
                    '80 percent excursion screen is a chosen margin, not a manufacturer or measured safe operating limit'],cases=cases)
    (OUT/'compact-bass-results.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Legacy default outputs unchanged; ND105-4 screening cases:',len(cases))
    for c in cases:
      if c['hpf_hz']==65 and c['net_l'] in [1.6,2.0] and c['fb_hz']==55:print(json.dumps(c))
if __name__=='__main__':main()
