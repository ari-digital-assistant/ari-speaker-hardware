"""Draw the Stage2 PD power path; values remain qualification candidates.

ST DS12499 Rev8; TI SLVSFC9C and SBVS186H; onsemi MMBT3904LT1/D Rev15.
No firmware image, physical validation or release approval is inferred.
"""


def draw_usb_power(Sheet, custom, load_symbol):
    sheets=[]
    s=Sheet('10_USB_C_Power','USB-C controller and eFuse: contract-gated20V qualification circuit',11)
    pd=load_symbol('Interface_USB','STUSB4500QTR')
    pdnets={'1':'PD_CC1','2':'PD_CC1','3':None,'4':'PD_CC2','5':'PD_CC2',
        '6':'PD_RESET','7':'PD_CFG_SCL','8':'PD_CFG_SDA','9':'PD_DISCH','10':'GND',
        '11':None,'12':'GND','13':'GND','14':None,'15':None,'16':'PD_VBUS_EN_N',
        '17':None,'18':'PD_VBUS_SENSE','19':'PD_ALERT_N','20':None,
        '21':'PD_VREG1V2','22':'GND','23':'PD_VREG2V7','24':'USB_C_VBUS_RAW','25':'GND'}
    s.component(pd,'U1001','STUSB4500QTR',81.28,109.22,pdnets,
        status='DS12499Rev8_pin_checked; requires_verified20V_only_NVM_and_RUN_link')
    ef=custom('TPS259470ARPWR',[(1,'EN_UVLO','input'),(2,'OVLO','input'),
        (3,'AUXOFF','open_collector'),(4,'FAULT','open_collector'),(5,'IN','power_in'),
        (6,'OUT','power_out'),(7,'DVDT','passive'),(8,'GND','power_in'),
        (9,'ILM','passive'),(10,'ITIMER','passive')],
        'https://www.ti.com/lit/ds/symlink/tps25947.pdf',description='SLVSFC9C table5-1; RPW footprint qualification pending')
    s.component(ef,'U1002','TPS259470ARPWR',292.1,86.36,
        {'1':'EFUSE_EN_UVLO','2':'EFUSE_OVLO','3':'EFUSE_AUXOFF','4':'EFUSE_FAULT',
         '5':'USB_C_VBUS_RAW','6':'HV_PROTECTED','7':'EFUSE_DVDT','8':'GND',
         '9':'EFUSE_ILM','10':None},status='pin_checked; values_and_transients_require_qualification')
    s.header('J1001','VBUS / GND / CC1 / CC2',180.34,66.04,
        ['USB_C_VBUS_RAW','GND','PD_CC1','PD_CC2'],4,
        status='LOGICAL_CONNECTOR_ONLY; exact_receptacle_fuse_TVS_ESD_HOLD')
    for ref,net,x in [('C1001','PD_VREG1V2',35.56),('C1002','PD_VREG2V7',91.44)]:
        s.cap(ref,'1uF /10V; effective>=0.5uF',x,210.82,net)
    s.cap('C1003','1uF /35V candidate',147.32,210.82,'USB_C_VBUS_RAW')
    s.resistor('R1002','140k /0.1% UVLO top',236.22,149.86,'USB_C_VBUS_RAW','EFUSE_EN_UVLO')
    s.resistor('R1006','10k /0.1% UVLO bottom',236.22,218.44,'EFUSE_EN_UVLO','GND')
    s.resistor('R1004','169k /0.1% OVLO top',302.26,149.86,'USB_C_VBUS_RAW','EFUSE_OVLO')
    s.resistor('R1005','10k /0.1% OVLO bottom',302.26,218.44,'EFUSE_OVLO','GND')
    s.resistor('R1003','1.13k /0.1% ILIM candidate',368.3,149.86,'EFUSE_ILM','GND')
    s.cap('C1004','10nF /50V; +/-10%',368.3,218.44,'EFUSE_DVDT')
    # These markers describe real source/return locations, not physical components.
    flag=load_symbol('power','PWR_FLAG')
    for ref,net,x in [('#FLG1001','USB_C_VBUS_RAW',177.8),('#FLG1002','GND',200.66)]:
        s.component(flag,ref,'PWR_FLAG',x,144.78,{'1':net},physical=False,
            status='ERC_source_semantics_at_external_power_entry; not_hardware_validation')
    s.text('Source/ground flags describe the external supply; they do not certify it.\nVBUS now feeds eFuse IN; separate Q1101 permission clamp holds EN low until PD permits.\nNo POWER_OK3 control: unused status outputs intentionally NC. ITIMER open=fastest response.\nHOLD: exact receptacle/fuse/TVS/CC-ESD, transient coordination, source-load rating and bench tests.',12.7,264.16,.95)
    sheets.append(s)

    s=Sheet('11_Power_Permit','Hardware power permission, service3V3 and converter startup ordering',12)
    ldo=custom('TPS70933DBVR',[(1,'IN','power_in'),(2,'GND','power_in'),
        (3,'EN','input'),(4,'NC','no_connect'),(5,'OUT','power_out')],
        'https://www.ti.com/lit/ds/symlink/tps709.pdf','Package_TO_SOT_SMD:SOT-23-5',
        description='SBVS186H Table5-1 TPS709 DBV (not TPS709A/B); EN floating enabled per manufacturer')
    s.component(ldo,'U1101','TPS70933DBVR',76.2,81.28,
        {'1':'USB_C_VBUS_RAW','2':'GND','3':None,'4':None,'5':'PD_3V3'},
        status='SBVS186H_TPS709_DBV_pin_checked; no20V_on_EN; thermal/capacitance_review')
    s.cap('C1101','2.2uF /35V candidate',35.56,144.78,'USB_C_VBUS_RAW')
    s.cap('C1102','4.7uF /10V; effective>=2.2uF',96.52,144.78,'PD_3V3')
    npn=custom('MMBT3904LT1G',[(1,'B','input'),(2,'E','passive'),(3,'C','open_collector')],
        'https://www.onsemi.com/download/data-sheet/pdf/mmbt3904lt1-d.pdf',
        'Package_TO_SOT_SMD:SOT-23',description='MMBT3904LT1/D Rev15 September2026;1B2E3C')
    s.component(npn,'Q1101','MMBT3904LT1G',292.1,81.28,
        {'1':'PERMIT_BASE','2':'GND','3':'EFUSE_EN_UVLO'},
        status='manufacturer_pin_checked; inhibition_bias_and_dynamic_qualification')
    s.component(load_symbol('Device','R'),'R1101','0R RUN link / DNP',180.34,73.66,
        {'1':'PD_VBUS_EN_N','2':'PD_PERMIT_N'},dnp=True,
        status='NOT_FITTED; populate_only_after_NVM_readback_and_source_qualification')
    s.resistor('R1102','100k /1%',180.34,144.78,'USB_C_VBUS_RAW','PD_PERMIT_N')
    s.resistor('R1103','10k /1%',236.22,144.78,'PD_PERMIT_N','PERMIT_BASE')
    s.resistor('R1104','10k /1%',292.1,144.78,'PERMIT_BASE','GND')
    # AUXOFF is pulled low until the eFuse has completed its output ramp.
    s.component(load_symbol('Device','D_Schottky'),'D1101','BAT54H / order suffix TBD',180.34,220.98,
        {'1':'EFUSE_AUXOFF','2':'BUCK_EN'},mpn='BAT54H',
        source='https://assets.nexperia.com/documents/data-sheet/BAT54H.pdf',
        status='Nexperia_v4_08Oct2024_web_pin1K2A_checked; clamp_vs_temperature_HOLD',
        footprint='Diode_SMD:D_SOD-123F')
    flag=load_symbol('power','PWR_FLAG')
    s.component(flag,'#FLG1101','PWR_FLAG',302.26,218.44,{'1':'5V_SYS'},physical=False,
        status='5V_source_after_passive_L201; source_topology_not_validation')
    s.text('R1101 is DNP: Q1101 clamps eFuse EN regardless of controller defaults.\nAfter verified NVM only: fit link; PD output low -> Q off; Hi-Z/reset/detach -> Q on.\nEN divider independently blocks default5V/9V/15V. OVLO remains a separate protection input.\nD1101 clamps buck EN while AUXOFF low; CM5 starts after eFuse ramp, not during it.\nHOLD: bias/leakage/temperature/fault/ramp tests; a failed clamp is not single-fault safe.',12.7,264.16,.95)
    sheets.append(s)

    s=Sheet('12_PD_Service','Separate service programming, bounded discharge paths and fault access',13)
    s.header('J1201','SERVICE: GND / REF / SCL / SDA / ALERT / RESET',76.2,83.82,
        ['GND','PD_3V3','PD_CFG_SCL','PD_CFG_SDA','PD_ALERT_N','PD_RESET'],6,
        status='Ari_service_pin_order; REF_IS_OUTPUT_ONLY; 3V3_open_drain_tool; no_CM5_bus')
    for ref,net,x in [('R1201','PD_CFG_SCL',167.64),('R1202','PD_CFG_SDA',220.98),('R1203','PD_ALERT_N',274.32),('R1204','EFUSE_FAULT',327.66)]:
        s.resistor(ref,'4.7k /1%',x,81.28,'PD_3V3',net)
    s.resistor('R1001','100k RESET default low',40.64,160.02,'PD_RESET','GND')
    s.switch('SW1201','PD RESET only',101.6,160.02,'PD_RESET','PD_3V3')
    s.resistor('R1205','1k /1%; >=1W pulse TBD',180.34,160.02,'USB_C_VBUS_RAW','PD_VBUS_SENSE')
    s.resistor('R1206','470R /1%; >=2W pulse TBD',292.1,160.02,'HV_PROTECTED','PD_DISCH')
    s.component(load_symbol('Connector','TestPoint'),'TP1201','EFUSE_FAULT',355.6,162.56,
        {'1':'EFUSE_FAULT'},status='service_testpoint; footprint_TBD',footprint='')
    s.text('Program with R1101 absent. Use a5V-only power source for initial NVM programming.\nJ1201 REF is target reference OUT, not an external power input. No UART/CM5 I2C tie.\nProgrammer must not drive unpowered pins; disconnect it before product qualification.\nR1205 limits raw-side VS discharge (<50mA); R1206 serves DISCH (<500mA).\nResistor pulse energy, controller discharge duration and actual capacitance remain to qualify.',12.7,238.76,1.0)
    sheets.append(s)
    return sheets
