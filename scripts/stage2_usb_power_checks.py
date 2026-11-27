#!/usr/bin/env python3
"""DC corner arithmetic and idealized power-permission requirements checks.

Not SPICE, a PD protocol implementation, measured behavior or a component fault
guarantee. Dynamic/thermal/transient holds are deliberately retained.
"""
import itertools
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def divider_window(top, bottom, threshold, tol=.001, leakage=.1e-6):
    values=[]
    for t,b,trip,current in itertools.product((-tol,tol),(-tol,tol),threshold,(-leakage,leakage)):
        rt=top*(1+t);rb=bottom*(1+b)
        # Signed current leaves the divider node: Vin=Vtrip*(1+Rt/Rb)+I*Rt.
        values.append(trip*(1+rt/rb)+current*rt)
    return dict(min_V=min(values),max_V=max(values))


def main():
    uv=divider_window(140e3,10e3,(1.183,1.223))
    ov=divider_window(169e3,10e3,(1.183,1.223))
    ov_fall=divider_window(169e3,10e3,(1.076,1.116))
    rlim=1130
    ilimit=dict(nominal_A=3334/rlim,min_A=.9*3334/(rlim*1.001),max_A=1.1*3334/(rlim*.999))
    rows=[]
    # Use worst limits to distinguish guaranteed voltage screens from the
    # modeled Q1101 state. No claim of actual controller response is made.
    for link,reset,attached,vin in itertools.product((False,True),(False,True),(False,True),(0,5,9,15,19,20,21,22,24)):
        requested_20v=vin in (19,20,21)
        st_low=not reset and attached and requested_20v
        clamp_on=not (link and st_low)
        voltage_valid=vin>uv['max_V'] and vin<ov['min_V']
        model_on=not clamp_on and voltage_valid
        expected=link and not reset and attached and requested_20v
        assert model_on==expected
        rows.append(dict(run_link_fitted=link,reset=reset,attached=attached,raw_V=vin,modeled_main_enabled=model_on))
    assert uv['min_V']>15 and uv['max_V']<19
    assert ov['min_V']>21 and ov['max_V']<22  # Static trip comparison only; cutoff does not bound upstream raw VBUS.
    assert ilimit['max_A']<3.25
    discharges=[]
    for name,r,imax,c in [('raw_sense',1000,.050,3.2e-6),('protected_bulk',470,.500,440e-6)]:
        v=22;rmin=r*.99;rmax=r*1.01
        peak=v/rmin
        assert peak<imax
        discharges.append(dict(path=name,nominal_R_ohm=r,assumed_C_F=c,
            initial_current_at22V_A=peak,pin_limit_A=imax,
            initial_resistor_power_W=v*v/rmin,stored_energy_J=.5*c*v*v,
            nominal_RC_time_22V_to0p8V_s=r*c*math.log(v/.8),
            with_Cplus20pct_Rplus1pct_time_s=rmax*c*1.2*math.log(v/.8),
            limit='Capacitance/initial voltage are screens, not measured maxima; pulse-rated MPN and NVM timing still to qualify.'))
    # The optional programmer is not part of the product's runtime control.
    profile=dict(status='qualification_candidate_NOT_a_release_NVM_image',
        SNK_PDO_NUMB=2,PDO1_V=5,PDO1_A=.5,PDO2_V=20,PDO2_A=3.25,
        PDO3='disabled',POWER_ONLY_ABOVE_5V=1,REQ_SRC_CURRENT=0,
        POWER_OK_CFG='00b; POWER_OK pins unused',USB_COMM_CAPABLE=0,SNK_UNCONS_POWER=0,
        VBUS_DISCH_DISABLE=0,VBUS_DISCH_TIME_TO_0V=15,VBUS_DISCH_TIME_TO_PDO=15,
        SHIFT_VBUS_HL2_percent=5,SHIFT_VBUS_LL2_percent=5,
        programming='Official GUI-exported40-byte image/readback still required; retained upstream example must NOT be flashed as an Ari configuration.')
    result=dict(date='2026-11-27',status='pass_stated_DC_screens_and_idealized_state_requirements',
        source_documents=['ST DS12499Rev8 Tables6/16','TI SLVSFC9C Tables6.5/6.6 and equations13/14/17','TI SBVS186H Table5-1'],
        uvlo_rising=uv,ovlo_rising=ov,ovlo_falling=ov_fall,current_limit=ilimit,
        current_limit_caveat='This is a3.25A/65W qualification candidate, not approved product power or audio limiting. Minimum trip current can be below the previous25W simultaneous-load scenario; source-load envelope remains open.',
        startup=dict(CdvdT_F=10e-9,nominal_slew_V_per_ms=2000/10000,
            assumed_output_C_F=440e-6,nominal20V_ramp_ms=100,nominal_inrush_A=.088,
            nominal_average_capacitive_loss_W=.88,capacitive_charge_loss_J=.088,
            limits='TI equation13 is nominal only. Requires ramp/load/thermal measurements; buck is inhibited during ramp by AUXOFF. No short-circuit or SOA pass claimed.'),
        idealized_state_cases=len(rows),state_results=rows,discharge=discharges,
        known_limits=[
            'The eFuse cannot protect its own IN or raw ST VDD from source overvoltage. Static OVLO trip values do not bound raw voltage. TVS/ESD/fuse/receptacle and surge coordination remain HOLD.',
            'OVLO hysteresis can keep the path off at normal20V after a fault; unplug/reset behavior requires qualification.',
            'Q1101 bias, semiconductor leakage, temperature, reset/disconnect timing and clamp component failures are not validated by this model.',
            'AUXOFF can be as high as1V when unpowered; diode clamp alone is NOT guaranteed to stop the buck immediately during capacitor rundown.',
            'R1101 stays DNP until NVM readback, source/current and physical startup tests pass.',
            'No NVM or hardware was programmed; no physical measurements performed.'])
    p=ROOT/'reports/stage2/usb-power-checks.json';p.write_text(json.dumps(result,indent=2)+'\n')
    p=ROOT/'documentation/stage2/PD_QUALIFICATION_PROFILE.json';p.write_text(json.dumps(profile,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='state_results'},indent=2))


if __name__=='__main__':main()
