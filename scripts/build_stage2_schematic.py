#!/usr/bin/env python3
"""Build the editable Ari Stage2 review draft with installed/reference symbols.

No external dependency, upstream edit, PCB, or manufacturing export. Unresolved
physical interfaces and values remain visibly marked; do not assemble this draft.
"""
import copy
import csv
import json
import math
from pathlib import Path
import uuid

from kicad_sexpr import a, child, children, dumps, expr as e, parse

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'hardware/mainboard'
LIB=ROOT/'hardware/libraries'
SUPPORT=Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols')
NS=uuid.UUID('57841139-72ae-45bb-9577-cdc8c956a42a')
ROOT_ID=str(uuid.uuid5(NS,'Ari-Speaker-root'))
PROJECT='Ari-Speaker'
library={}
pin_records=[]
components=[]


def uid(s):return str(uuid.uuid5(NS,s))
def fx(size=1.0,justify=None,hide=False):
    r=e('effects',e('font',e('size',a(size),a(size))))
    if justify:r.append(e('justify',a(justify)))
    if hide:r.append(e('hide',a('yes')))
    return r
def prop(k,v,x=0,y=0,hidden=True):
    return e('property',k,v,e('at',a(x),a(y),a(0)),fx(hide=hidden))


def load_symbol(lib,name):
    key=lib+':'+name
    if key in library:return key
    r=parse((SUPPORT/(lib+'.kicad_sym')).read_text())
    allsym={s[1]:s for s in children(r,'symbol')}
    s=copy.deepcopy(allsym[name])
    if child(s,'extends'):
        raise ValueError('Resolve inherited library symbol before use: '+key)
    s[1]=key
    library[key]=s
    return key


def custom(name,pins,source,footprint='',description='',width=10.16):
    key='Ari:'+name
    n=len(pins)
    half=math.ceil(n/2)
    top=(half-1)*1.27
    bottom=-top
    s=e('symbol',key,e('pin_names',e('offset',a(.762))),
        e('exclude_from_sim',a('no')),e('in_bom',a('yes')),e('on_board',a('yes')),
        prop('Reference','U'),prop('Value',name),prop('Footprint',footprint),
        prop('Datasheet',source),prop('Description',description))
    s.append(e('symbol',name+'_0_1',e('rectangle',e('start',a(-width),a(top+2.54)),
        e('end',a(width),a(bottom-2.54)),e('stroke',e('width',a(.254)),e('type',a('default'))),e('fill',e('type',a('background'))))))
    unit=e('symbol',name+'_1_1')
    for i,(num,pname,ptype) in enumerate(pins):
        left=i<half
        y=top-(i if left else i-half)*2.54
        unit.append(e('pin',a(ptype),a('line'),e('at',a(-(width+5.08) if left else width+5.08),a(y),a(0 if left else 180)),
            e('length',a(5.08)),e('name',pname,fx()),e('number',str(num),fx())))
    s.append(unit);library[key]=s
    return key


def symbol_pins(key,unit):
    result=[]
    for s in children(library[key],'symbol'):
        if any(s[1].endswith('_%s_%s'%(u,style)) for u in (0,unit) for style in (0,1)):
            result.extend(children(s,'pin'))
    return result


class Sheet:
    def __init__(self,name,title,number):
        self.name=name;self.id=uid(name);self.number=number;self.nodes=[];self.keys=set()
        self.text(title,15.24,15.24,1.6)
        self.text('STAGE 2 REVIEW DRAFT — NOT FOR ASSEMBLY / NO PCB ROUTING',12.7,20.32,1.15)
    def text(self,text,x,y,size=1):
        self.nodes.append(e('text',text,e('at',a(x),a(y),a(0)),fx(size,'left'),e('uuid',uid(self.name+text+str(x)+str(y)))))
    def component(self,key,ref,value,x,y,nets,unit=1,mpn='',source='',status='review_draft',footprint=None):
        self.keys.add(key);s=library[key];sid=uid(self.name+ref+str(unit));pins=symbol_pins(key,unit)
        nodes=e('symbol',e('lib_id',key),e('at',a(x),a(y),a(0)),e('unit',a(unit)),
            e('exclude_from_sim',a('no')),e('in_bom',a('yes')),e('on_board',a('yes')),e('dnp',a('no')),e('uuid',sid))
        # Properties are placed outside symbol pin rows; per-sheet review catches collisions.
        coords=[list(map(float,child(p,'at')[1:3])) for p in pins]
        cx=x+(min(p[0] for p in coords)+max(p[0] for p in coords))/2 if coords else x
        ty=y-max(p[1] for p in coords)-7.62 if coords else y-7.62
        if len(pins)>2 and any(float(child(p,'at')[3]) in (90,270) for p in pins):cx+=35.56
        if self.name=='07_LED_Ring' and ref.startswith('C'):
            cx=x+15.24;ty=y+5.08
        ty=max(ty,43.18)
        nodes += [prop('Reference',ref,cx,ty-7.62,False),prop('Value',value,cx,ty-3.81,False)]
        defaults={p[1]:p[2] for p in children(s,'property')}
        nodes += [prop('Footprint',footprint if footprint is not None else defaults.get('Footprint',''),x,y),
                  prop('Datasheet',source or defaults.get('Datasheet',''),x,y),prop('MPN',mpn or (value if key.startswith(('Ari:','Analog_Switch:','74xGxx:','Power_','Amplifier_','Interface_')) and 'Functional' not in key else 'TBD'),x,y),
                  prop('Design_Status',status,x,y)]
        nodes.append(e('instances',e('project',PROJECT,e('path','/'+ROOT_ID+'/'+self.id,
            e('reference',ref),e('unit',a(unit))))))
        seen=set()
        for p in pins:
            num=child(p,'number')[1];pname=child(p,'name')[1]
            if num in seen:continue
            seen.add(num)
            px,py,ang=map(float,child(p,'at')[1:4]);sx=round(x+px,5);sy=round(y-py,5)
            nodes.append(e('pin',num,e('uuid',uid(sid+'pin'+num))))
            if num not in nets:raise ValueError(f'Explicit net or NC required for {ref}.{num} {pname}')
            net=nets[num]
            pin_records.append(dict(sheet=self.name,reference=ref,unit=unit,pin=num,pin_name=pname,net=net or 'NC',source=source or defaults.get('Datasheet',''),status=status))
            if net is None:
                self.nodes.append(e('no_connect',e('at',a(sx),a(sy)),e('uuid',uid(sid+'nc'+num))))
            else:
                dx=round(-math.cos(math.radians(ang))*5.08,5);dy=round(math.sin(math.radians(ang))*5.08,5)
                if len(pins)>2 and abs(dy)>abs(dx):
                    xs=sorted({float(child(q,'at')[1]) for q in pins if float(child(q,'at')[3])==ang})
                    dy=round(dy*(1+xs.index(px)),5)
                ex=round(sx+dx,5);ey=round(sy+dy,5)
                self.nodes.append(e('wire',e('pts',e('xy',a(sx),a(sy)),e('xy',a(ex),a(ey))),
                    e('stroke',e('width',a(0)),e('type',a('default'))),e('uuid',uid(sid+'wire'+num))))
                # Global labels keep inter-sheet connectivity explicit and exportable.
                la=0 if dx<=0 else 180
                self.nodes.append(e('global_label',net,e('shape',a('bidirectional')),e('at',a(ex),a(ey),a(la)),
                    fx(.85,'right' if la in (0,90) else 'left'),e('uuid',uid(sid+'label'+num)),
                    prop('Intersheetrefs','${INTERSHEET_REFS}',ex,ey)))
        self.nodes.append(nodes)
        components.append(dict(sheet=self.name,reference=ref,unit=unit,mpn=mpn or (value if key.startswith(('Ari:','Analog_Switch:','74xGxx:','Power_','Amplifier_','Interface_')) and 'Functional' not in key else 'TBD'),value=value,lib_id=key,status=status,source=source or defaults.get('Datasheet',''),footprint=footprint if footprint is not None else defaults.get('Footprint','')))
    def passive(self,kind,ref,value,x,y,n1,n2,status='value_candidate; exact_MPN_TBD'):
        self.component(load_symbol('Device',kind),ref,value,x,y,{'1':n1,'2':n2},status=status)
    def resistor(self,ref,value,x,y,n1,n2):self.passive('R',ref,value,x,y,n1,n2)
    def cap(self,ref,value,x,y,n1,n2='GND'):self.passive('C',ref,value,x,y,n1,n2)
    def switch(self,ref,name,x,y,n1,n2):self.component(load_symbol('Switch','SW_Push'),ref,name,x,y,{'1':n1,'2':n2},status='functional_switch; exact_MPN_TBD')
    def header(self,ref,name,x,y,nets,n,source='',status='Ari_defined_harness_pin_order; mating_parts_TBD'):
        key=load_symbol('Connector_Generic',f'Conn_01x{n:02d}')
        self.component(key,ref,name,x,y,{str(i+1):v for i,v in enumerate(nets)},source=source,status=status,footprint='')
    def save(self):
        r=e('kicad_sch',e('version',a(20250114)),e('generator',a('eeschema')),e('generator_version','10.0'),
            e('uuid',self.id),e('paper','A3'),e('title_block',e('title',self.name+' — Ari Speaker'),e('date','2026-11-26'),
              e('rev','0.2.0-draft'),e('company','Ari Speaker — engineering prototype'),e('comment',a(1),'Review draft; unresolved items remain explicit')),
            e('lib_symbols',*[copy.deepcopy(library[k]) for k in sorted(self.keys)]),*self.nodes,
            e('sheet_instances',e('path','/'+ROOT_ID+'/'+self.id,e('page',str(self.number)))))
        (OUT/(self.name+'.kicad_sch')).write_text(dumps(r)+'\n')


def build():
    OUT.mkdir(parents=True,exist_ok=True);LIB.mkdir(parents=True,exist_ok=True)
    refroot=parse((ROOT/'references/reference-designs/cm5io-upstream/CM5_GPIO.kicad_sch').read_text())
    cm=copy.deepcopy(next(s for s in children(child(refroot,'lib_symbols'),'symbol') if s[1]=='CM5IO:ComputeModule5-CM5'))
    cm[1]='RPiReference:ComputeModule5-CM5';library[cm[1]]=cm
    # Official symbol retained verbatim apart from library namespace; provenance below.
    s=Sheet('01_CM5','CM5 carrier: official module symbol / native recovery and GPIO',2)
    gpio={'49':'I2S_BCLK_HOST','26':'I2S_LRCLK_HOST','25':'I2S_TX_HOST','27':'I2S_RX_HOST',
        '58':'HOST_I2C_SDA','56':'HOST_I2C_SCL','47':'AMP_PDN_CMD','45':'PERIPH_EN',
        '44':'LED_SPI_DATA','34':'ENC_A','30':'ENC_B','31':'ENC_PUSH','28':'ARI_BUTTON',
        '29':'SW_MUTE_BUTTON','50':'FACTORY_RESET_BUTTON','46':'PRIVACY_STATUS_HOST',
        '48':'AMP_FAULT_HOST','55':'UART_TX','51':'UART_RX','24':'CM_RAIL_GOOD',
        '78':'CM_3V3','84':'CM_3V3','86':'CM_3V3','88':'CM_1V8','90':'CM_1V8',
        '92':'PWR_BUT','93':'N_RPIBOOT'}
    for p in symbol_pins(cm[1],1):
        num=child(p,'number')[1];name=child(p,'name')[1]
        gpio.setdefault(num,'GND' if name=='GND' else '5V_SYS' if '+5v_' in name else None)
    hs={'103':'RECOVERY_USB_DM','105':'RECOVERY_USB_DP','134':'FLEX_USB_DP','136':'FLEX_USB_DM'}
    for p in symbol_pins(cm[1],2):
        num=child(p,'number')[1];hs.setdefault(num,'GND' if child(p,'name')[1]=='GND' else None)
    src='https://datasheets.raspberrypi.com/cm5/cm5-datasheet.pdf; official CM5IOrev2 reference'
    s.component(cm[1],'U101','CM5104032',95.25,124.46,gpio,unit=1,mpn='CM5104032;2x10164227-1001A1RLF',source=src,status='official_reference_symbol; selected_connections_review')
    s.component(cm[1],'U101','CM5104032',113.03,124.46,hs,unit=2,mpn='CM5104032;2x10164227-1001A1RLF',source=src,status='official_reference_symbol; selected_connections_review')
    s.text('No Ethernet, display, PCIe, external SD or fan fitted. Unused pins intentionally NC.\nCC1/CC2 are NOT wired to20V input. GPIO_VREF=CM_3V3.\nUSB3-0 USB2 pair serves internal Flex; dedicated USB2 pair serves recovery.\nI2S pins are GPIO assignments; actual OS/clock configuration remains to verify.',12.7,220.98)
    for i in range(4):s.cap('C10'+str(i+1),'10uF / 10V candidate',330.2+i*20.32,76.2,'5V_SYS')
    s.header('J101','UART: GND / TX / RX / REF only',350.52,134.62,['GND','UART_TX','UART_RX','CM_3V3'],4)
    s.header('J102','RECOVERY: GND / D- / D+; NO POWER',350.52,175.26,['GND','RECOVERY_USB_DM','RECOVERY_USB_DP'],3)
    s.switch('SW101','FORCE USB BOOT strap',345.44,218.44,'N_RPIBOOT','GND')
    s.text('USB connector/ESD and physical recovery cable stillTBD.\nNo power from UART/recovery adapter.\nNative USB_OTG_ID remains floating for device/recovery.\nVerify all GPIO and USB functions before layout.',300,245)
    sheets=[s]
    # Main converter, exact device pin map from TI table4-1.
    key=custom('TPS56838RPAR',[(1,'EN','input'),(2,'FB','input'),(3,'AGND','power_in'),(4,'PG','open_collector'),(5,'SS','output'),(6,'SW','power_out'),(7,'BOOT','passive'),(8,'VIN','power_in'),(9,'PGND','power_in'),(10,'MODE','input')],
        'https://www.ti.com/lit/ds/symlink/tps56837.pdf',description='TI SLVSGM3B table4-1; exactRPA footprint stillTBD')
    s=Sheet('02_5V_Converter','Main5V converter and always-available auxiliary supply',3)
    s.component(key,'U201','TPS56838RPAR',76.2,76.2,{'1':'BUCK_EN','2':'BUCK_FB','3':'GND','4':'BUCK_PG','5':None,'6':'BUCK_SW','7':'BUCK_BOOT','8':'HV_PROTECTED','9':'GND','10':'BUCK_MODE'},status='pin_table_checked; EN_voltage_review_REQUIRED')
    s.resistor('R201','100k /1% candidate',35.56,132.08,'HV_PROTECTED','BUCK_EN')
    s.resistor('R202','22k /1% candidate',60.96,132.08,'BUCK_EN','GND')
    s.passive('L','L201','4.7uH SRP1038A-4R7M',142.24,76.2,'BUCK_SW','5V_SYS')
    s.cap('C201','100nF /25V',116.84,132.08,'BUCK_BOOT','BUCK_SW')
    s.cap('C202','22uF /35V effectiveTBD',35.56,190.5,'HV_PROTECTED')
    s.cap('C203','100nF /50V',60.96,190.5,'HV_PROTECTED')
    s.cap('C204','22uF GRM32ER71E226KE15L',167.64,76.2,'5V_SYS')
    s.cap('C205','22uF GRM32ER71E226KE15L',193.04,76.2,'5V_SYS')
    s.resistor('R203','74.2k /0.1%',142.24,132.08,'5V_SYS','BUCK_FB')
    s.resistor('R204','10k /0.1%',167.64,132.08,'BUCK_FB','GND')
    s.cap('C206','100pF Cff candidate',193.04,132.08,'5V_SYS','BUCK_FB')
    s.resistor('R205','30.1k /1%',218.44,132.08,'BUCK_MODE','GND')
    s.resistor('R206','100k PG pullup',218.44,76.2,'CM_3V3','BUCK_PG')
    ldo=custom('TPS7A2033PDBVR',[(1,'IN','power_in'),(2,'GND','power_in'),(3,'EN','input'),(4,'NC','no_connect'),(5,'OUT','power_out')],
        'https://www.ti.com/lit/ds/symlink/tps7a20.pdf','Package_TO_SOT_SMD:SOT-23-5')
    s.component(ldo,'U202','TPS7A2033PDBVR',302.26,76.2,{'1':'5V_SYS','2':'GND','3':'5V_SYS','4':None,'5':'AMP_3V3_AUX'},status='SBVS338H_SOT23_pin_table_checked; thermal_review')
    s.cap('C207','1uF /10V effective>=1uF',274.32,132.08,'5V_SYS')
    s.cap('C208','2.2uF /10V effective>=1uF',327.66,132.08,'AMP_3V3_AUX')
    s.text('SS deliberately open: manufacturer default soft start.\nMain5V target5.052V; source, loop, connector and thermal verification remain.\nEN divider is a provisional value calculation, NOT final UVLO coordination.\nAGND/PGND join at IC per manufacturer layout, not an arbitrary split plane.',12.7,241.3)
    sheets.append(s)
    # Peripheral branch and supervisor: no Linux authority over privacy indicator.
    sw=custom('TPS22975DSGR',[(1,'VIN','power_in'),(2,'VIN','power_in'),(3,'ON','input'),(4,'VBIAS','power_in'),(5,'GND','power_in'),(6,'CT','passive'),(7,'VOUT','power_out'),(8,'VOUT','power_out'),(9,'EP','power_in')],
        'https://www.ti.com/lit/ds/symlink/tps22975.pdf')
    s=Sheet('03_Domains','Peripheral gating, host rail health and reverse blocking',4)
    s.component(sw,'U301','TPS22975DSGR',76.2,81.28,{'1':'5V_SYS','2':'5V_SYS','3':'PERIPH_EN','4':'5V_SYS','5':'GND','6':'PERIPH_CT','7':'5V_PERIPH','8':'5V_PERIPH','9':'GND'})
    s.resistor('R301','100k defaultOFF',40.64,139.7,'PERIPH_EN','GND')
    s.cap('C301','2.2nF /50V',76.2,139.7,'PERIPH_CT')
    s.cap('C302','1uF /10V',106.68,139.7,'5V_SYS')
    ideal=load_symbol('Power_Management','LM66100DCK')
    s.component(ideal,'U302','LM66100DCKR',190.5,81.28,{'1':'5V_PERIPH','2':'GND','3':'FLEX_5V_PORT','4':None,'5':'GND','6':'FLEX_5V_PORT'},source='https://www.ti.com/lit/ds/symlink/lm66100.pdf',status='SLVSEZ8A_pin_table_checked; load/voltage/inrush_review')
    s.header('J301','FLEX USB carrier-end harness',190.5,144.78,['FLEX_5V_PORT','FLEX_USB_DM','FLEX_USB_DP','GND'],4)
    sup=load_symbol('Power_Supervisor','TPS3808DBV')
    s.component(sup,'U303','TPS3808G33DBVR',302.26,81.28,{'1':'CM_RAIL_GOOD','2':'GND','3':'5V_SYS','4':None,'5':'CM_3V3','6':'5V_SYS'})
    s.resistor('R302','10k',274.32,139.7,'CM_3V3','CM_RAIL_GOOD')
    s.resistor('R303','100k',302.26,139.7,'CM_RAIL_GOOD','GND')
    s.cap('C303','100nF /10V',330.2,139.7,'5V_SYS')
    s.text('LM66100 CE tied toOUT for reverse-current comparator operation.\nDo not substitute a plain TPS22975 path: it lacks reverse blocking.\nJ301 is OUR harness pin assignment, not a claimed Flex JST pinout.\nFlex-end mating/orientation and VBUS/service tests remain required.\nSupervisor20us response is typical, not a universal rail-collapse guarantee.',12.7,210.82)
    sheets.append(s)
    # Audio data/control domains and digital power amplifier.
    tx=custom('TXU0104PWR',[(1,'VCCA','power_in'),(2,'A1','input'),(3,'A2','input'),(4,'A3','input'),(5,'A4','input'),(6,'NC','no_connect'),(7,'GND','power_in'),(8,'OE','input'),(9,'NC','no_connect'),(10,'B4Y','output'),(11,'B3Y','output'),(12,'B2Y','output'),(13,'B1Y','output'),(14,'VCCB','power_in')],
        'https://www.ti.com/lit/ds/symlink/txu0104.pdf','Package_SO:TSSOP-14_4.4x5mm_P0.65mm')
    s=Sheet('04_Audio_Domains','Common playback path and amplifier power-domain interface',5)
    s.component(tx,'U401','TXU0104PWR',76.2,81.28,{'1':'CM_3V3','2':'I2S_BCLK_HOST','3':'I2S_LRCLK_HOST','4':'I2S_TX_HOST','5':'AMP_PDN_CMD','6':None,'7':'GND','8':'CM_RAIL_GOOD','9':None,'10':'AMP_PDN','11':'AMP_SDIN','12':'AMP_LRCLK','13':'AMP_SCLK','14':'AMP_3V3_AUX'})
    s.resistor('R401','10k defaultOFF',40.64,149.86,'AMP_PDN','GND')
    s.cap('C401','100nF',76.2,149.86,'CM_3V3');s.cap('C402','100nF',106.68,149.86,'AMP_3V3_AUX')
    mux=load_symbol('Analog_Switch','TMUX1574PW')
    s.component(mux,'U402','TMUX1574PWR',200.66,83.82,{'1':'GND','2':'HOST_I2C_SCL','3':None,'4':'AMP_I2C_SCL','5':'HOST_I2C_SDA','6':None,'7':'AMP_I2C_SDA','8':'GND','9':None,'10':None,'11':None,'12':None,'13':None,'14':None,'15':'AMP_BUS_ISOLATE','16':'AMP_3V3_AUX'})
    inv=load_symbol('74xGxx','74LVC1G04')
    s.component(inv,'U403','SN74LVC1G04DBVR',312.42,81.28,{'1':None,'2':'CM_RAIL_GOOD','3':'GND','4':'AMP_BUS_ISOLATE','5':'AMP_3V3_AUX'},source='https://www.ti.com/lit/ds/symlink/sn74lvc1g04.pdf',status='SCES214AF_DBV_pin_table_checked; rail_state_review')
    s.resistor('R402','100k defaultISOLATE',312.42,149.86,'AMP_3V3_AUX','AMP_BUS_ISOLATE')
    for i,(rail,net) in enumerate([('CM_3V3','HOST_I2C_SCL'),('CM_3V3','HOST_I2C_SDA'),('AMP_3V3_AUX','AMP_I2C_SCL'),('AMP_3V3_AUX','AMP_I2C_SDA')]):s.resistor('R40'+str(i+3),'4.7k I2C candidate',40.64+i*40.64,205.74,rail,net)
    s.component(load_symbol('74xGxx','74LVC1G17'),'U404','SN74LVC1G17DBVT',220.98,157.48,{'1':None,'2':'AMP_FAULT','3':'GND','4':'AMP_FAULT_BUFFERED','5':'CM_3V3'},status='one_way_fault_sense;ADR_strap_loading_review')
    s.resistor('R407','1k',220.98,205.74,'AMP_FAULT_BUFFERED','AMP_FAULT_HOST')
    s.cap('C403','100nF',279.4,205.74,'AMP_3V3_AUX')
    s.cap('C404','100nF',340.36,149.86,'AMP_3V3_AUX')
    s.cap('C405','100nF',259.08,157.48,'CM_3V3')
    s.header('J401','FLEX I2S LOGICAL PORT / no physical mapping',312.42,205.74,['I2S_BCLK_HOST','I2S_LRCLK_HOST','I2S_TX_HOST','I2S_RX_HOST','GND'],5,status='LOGICAL_INTERFACE_ONLY; DO_NOT_WIRE_TO_FLEX_UNTIL_PAD_CLOCK_MAP_VERIFIED')
    s.text('All sources/EQ/volume/limiting BEFORE common-reference fork.\nJ401 is a logical review boundary, NOT a Flex pad/FPC assignment.\nMCLK arrangement and Flex-domain backfeed isolation remainHOLD.\nUSB/headphone-to-analogue-amplifier alternative is NOT connected toTAS5805M.',12.7,251.46)
    sheets.append(s)
    amp=load_symbol('Amplifier_Audio','TAS5805MPWP')
    s=Sheet('05_Digital_Amplifier','Mono PBTL amplifier — exact TI Figure8-9 pre-filter topology',6)
    m={'1':'GND','2':'AMP_3V3_AUX','3':'AMP_FAULT','4':'AMP_VRDIG','5':'GND','6':'AMP_LRCLK','7':'AMP_SCLK','8':'AMP_SDIN','9':None,'10':'AMP_I2C_SDA','11':'AMP_I2C_SCL','12':'AMP_PDN','13':'AMP_AVDD','14':'GND','15':'HV_PROTECTED','16':'HV_PROTECTED','17':'AMP_B_RAW','18':'BST_BP','19':'GND','20':'AMP_B_RAW','21':'BST_BM','22':'BST_AM','23':'AMP_A_RAW','24':'GND','25':'BST_AP','26':'AMP_A_RAW','27':'HV_PROTECTED','28':'HV_PROTECTED','29':'GND'}
    s.component(amp,'U501','TAS5805MPWPR',88.9,101.6,m,status='TI_pin_table_and_PBTL_pairing_checked; DSP_config/load_pending')
    for i,(bs,out) in enumerate([('BST_AP','AMP_A_RAW'),('BST_AM','AMP_A_RAW'),('BST_BP','AMP_B_RAW'),('BST_BM','AMP_B_RAW')]):s.cap('C50'+str(i+1),'220nF /50V bootstrap',177.8+i*45.72,68.58,bs,out)
    s.passive('L','L501','10uH SRP1038A-100M',187.96,124.46,'AMP_A_RAW','SPK_A_FILTERED')
    s.passive('L','L502','10uH SRP1038A-100M',259.08,124.46,'AMP_B_RAW','SPK_B_FILTERED')
    s.cap('C505','680nF /50V C0805C684K5RACTU',187.96,180.34,'SPK_A_FILTERED')
    s.cap('C506','680nF /50V C0805C684K5RACTU',259.08,180.34,'SPK_B_FILTERED')
    s.header('J501','FLOATING speaker/crossover',335.28,132.08,['SPK_A_FILTERED','SPK_B_FILTERED'],2)
    for i,(net,val) in enumerate([('AMP_VRDIG','1uF /16V'),('AMP_AVDD','1uF /16V'),('AMP_3V3_AUX','4.7uF /10V'),('HV_PROTECTED','22uF /35V effectiveTBD'),('HV_PROTECTED','390uF /35V rippleTBD')]):s.cap('C'+str(507+i),val,45.72+i*66.04,226.06,net)
    s.resistor('R501','4.7k ADR=0x2C / Table7-5',350.52,205.74,'AMP_3V3_AUX','AMP_FAULT')
    s.text('PBTL: pins26+23 (A+ andA-) join BEFORE L501. Pins17+20 join BEFORE L502.\nNeither speaker terminal is ground. Configure PBTL before enabling.\nExact crossover impedance, gain/DSP blob and shutdown timing remainHOLD.\nInternal AVDD/VR_DIG must NOT power external circuitry. HV max/transient review pending.',12.7,259.08)
    sheets.append(s)
    # User controls and powered-off-safe LED chain.
    tx1=custom('TXU0101DCKR',[(1,'VCCA','power_in'),(2,'GND','power_in'),(3,'A','input'),(4,'BY','output'),(5,'OE','input'),(6,'VCCB','power_in')],
        'https://www.ti.com/lit/ds/symlink/txu0101.pdf','Package_TO_SOT_SMD:SOT-363_SC-70-6')
    led=custom('WS2812B_2020_V6',[(1,'DOUT','output'),(2,'GND','power_in'),(3,'DIN','input'),(4,'VDD','power_in')],
        'https://www.world-semi.com/downloads/datasheets/en/ws2812b-2020-v6-1.0.pdf',description='WorldsemiV1.4 page2 visually verified:1DO2GND3DI4VDD; footprint stillTBD')
    s=Sheet('06_Controls_Lighting','Controls, native power button and individually addressable ring',7)
    enc=load_symbol('Device','RotaryEncoder_Switch')
    s.component(enc,'SW601','PEC11R-4215F-S0024',55.88,71.12,{'A':'ENC_A','B':'ENC_B','C':'GND','S1':'ENC_PUSH','S2':'GND'},status='Bourns functional terminals; physical footprint verification pending')
    for i,net in enumerate(['ENC_A','ENC_B','ENC_PUSH','ARI_BUTTON','SW_MUTE_BUTTON','FACTORY_RESET_BUTTON']):
        s.resistor('R60'+str(i+1),'10k pullup',35.56+i*55.88,134.62,'CM_3V3',net)
    for i,net in enumerate(['ARI_BUTTON','SW_MUTE_BUTTON','FACTORY_RESET_BUTTON','PWR_BUT']):s.switch('SW60'+str(i+2),net,144.78+i*66.04,71.12,net,'GND')
    s.component(tx1,'U601','TXU0101DCKR',71.12,208.28,{'1':'CM_3V3','2':'GND','3':'LED_SPI_DATA','4':'LED_DATA_5V','5':'CM_RAIL_GOOD','6':'5V_PERIPH'})
    s.resistor('R607','330R edge damping candidate',129.54,203.2,'LED_DATA_5V','LED_DIN_01')
    s.resistor('R608','100k inputidle',129.54,248.92,'LED_DIN_01','GND')
    s.cap('C601','100nF',35.56,248.92,'CM_3V3');s.cap('C602','100nF',71.12,248.92,'5V_PERIPH')
    s.header('J601','RING:5V/GND/DATA carrier end',220.98,203.2,['5V_PERIPH','GND','LED_DIN_01'],3)
    s.text('Hardware privacy red indicator is on privacy sheet, never this software ring.\nButton and encoder debounce/software behavior per requirements.\nNative CM5 PWR_BUT normal press/long hold; no battery backup.\nRing uses24LEDs on separate sheet; same-board J601 can be DNP header/testpoints.',12.7,269.24,.9)
    sheets.append(s)
    s=Sheet('07_LED_Ring','24 RGB LEDs — exactV1.4 pin drawing transcribed; footprint review remains',8)
    for i in range(24):
        col=i%6;row=i//6;x=48.26+col*60.96;y=66.04+row*50.8
        n=i+1;din=f'LED_DIN_{n:02d}';dout=f'LED_DIN_{n+1:02d}' if n<24 else None
        s.component(led,'D7%02d'%n,'WS2812B-2020-V6',x,y,{'1':dout,'2':'GND','3':din,'4':'5V_PERIPH'},status='V1.4_page2_pin_drawing_visually_checked;footprint_HOLD',footprint='')
        s.cap('C7%02d'%n,'100nF /10V',x,y+20.32,'5V_PERIPH')
    s.text('DO NOT FABRICATE: pin order checked against retainedV1.4 page2; physical footprintTBD.\nSPI encoding/timing study is a proposal, not an observed waveform.\nUse configurable brightness/night mode; actual maximum current and noise to measure.',12.7,269.24,.95)
    sheets.append(s)
    # Physical privacy: all relevant signal contacts and power cutoff; no software EN.
    s=Sheet('08_Privacy','Physical microphone interposer — conceptual contact boundary, not qualified mating pinout',9)
    fpc={str(i):'GND' for i in range(1,25)}
    core={};array={}
    for n in range(1,25):
        if n in (1,2):core[str(n)]='MIC_VDD_CORE';array[str(n)]='MIC_VDD_ARRAY'
        elif n==4:core[str(n)]='MIC_CLK_CORE';array[str(n)]='MIC_CLK_ARRAY'
        elif n in (6,8,10,12,14,16,18,20):
            idx=(n-4)//2;core[str(n)]=f'MIC_D{idx}_CORE';array[str(n)]=f'MIC_D{idx}_ARRAY'
        elif n in (22,23):
            idx=n-21;core[str(n)]=f'MIC_GPIO{idx}_CORE';array[str(n)]=f'MIC_GPIO{idx}_ARRAY'
        else:core[str(n)]=array[str(n)]='GND'
    s.component(load_symbol('Connector_Generic','Conn_01x24'),'J801','CORE FPC table transcription',50.8,81.28,core,status='manufacturer_table_ONLY;orientation/mating/HW_revision_HOLD',footprint='')
    s.component(load_symbol('Connector_Generic','Conn_01x24'),'J802','ARRAY FPC table transcription',350.52,81.28,array,status='manufacturer_table_ONLY;orientation/mating/HW_revision_HOLD',footprint='')
    signals=['MIC_CLK']+[f'MIC_D{i}' for i in range(1,9)]+['MIC_GPIO1','MIC_GPIO2']
    for i in range(3):
        nets={'1':'GND','8':'GND','15':'PRIVACY_ISOLATE','16':'PRIV_3V3_HW'}
        for j,(ap,bp,dp) in enumerate([('2','3','4'),('5','6','7'),('11','10','9'),('14','13','12')]):
            sig=signals[i*4+j] if i*4+j<len(signals) else None
            nets[ap]=sig+'_CORE' if sig else None;nets[bp]=None;nets[dp]=sig+'_ARRAY' if sig else None
        s.component(mux,'U80'+str(i+1),'TMUX1574PWR',129.54+i*71.12,96.52,nets,status='pin_table_checked;switch_logic_and_FPC_qualification_pending')
        s.cap('C80'+str(i+1),'100nF',129.54+i*71.12,157.48,'PRIV_3V3_HW')
    # Functional switch terminals intentionally have NON-NUMERIC semantic pin IDs.
    # No actual MPN/footprint or manufacturing terminal numbers are invented.
    swpins=[(p+'_'+t,p+'_'+t,'passive') for p in ['PWR','ISO','LED','SENSE'] for t in ['COM','LIVE','MUTE']]
    pvsw=custom('Physical_4PDT_Functional',swpins,'Stage2 functional ganged-switch requirement; exactMPN/contact numberingTBD',description='Ganged break-before-make required; semantic terminals are NOT physical pin numbers',width=25.4)
    s.component(pvsw,'SW801','HARDWARE CUTOFF / MPN TBD',172.72,226.06,{'PWR_COM':'MIC_VDD_ARRAY','PWR_LIVE':'MIC_VDD_CORE','PWR_MUTE':'MIC_DISCHARGE','ISO_COM':'PRIVACY_ISOLATE','ISO_LIVE':'GND','ISO_MUTE':'PRIV_3V3_HW','LED_COM':'5V_PRIVACY_HW','LED_LIVE':None,'LED_MUTE':'PRIV_RED_SUPPLY','SENSE_COM':'PRIV_SENSE_RAW','SENSE_LIVE':'GND','SENSE_MUTE':'PRIV_3V3_HW'},status='FUNCTIONAL_ONLY;MPN_and_contact_order_TBD')
    s.resistor('R801','100k defaultISOLATE',40.64,213.36,'PRIV_3V3_HW','PRIVACY_ISOLATE')
    s.resistor('R802','1k discharge candidate',40.64,254,'MIC_DISCHARGE','GND')
    s.resistor('R803','1.5k Vf/visibilityTBD',302.26,213.36,'PRIV_RED_SUPPLY','PRIV_RED_ANODE')
    s.passive('LED','D801','Independent RED / MPN TBD',350.52,213.36,'GND','PRIV_RED_ANODE')
    sense=load_symbol('74xGxx','74LVC1G17')
    s.component(sense,'U804','SN74LVC1G17DBVT',259.08,231.14,{'1':None,'2':'PRIV_SENSE_RAW','3':'GND','4':'PRIV_STATUS_BUFFERED','5':'CM_3V3'})
    s.cap('C804','100nF',231.14,175.26,'CM_3V3')
    s.resistor('R804','1k contention limit',228.6,254,'PRIV_STATUS_BUFFERED','PRIVACY_STATUS_HOST')
    s.text('Semantic4PDT switch: all poles mechanically linked; no software writes toISOLATE or redLED.\nMIC_VDD_CORE is the actual microphone supply, NOT an extra tied regulator output.\nGrounds stay connected; all11non-ground signals isolate. Neither FPC footprint is selected.\nNo privacy guarantee until rail/backfeed/raw-channel/reconnect testing and review.',12.7,269.24,.85)
    sheets.append(s)
    s=Sheet('09_Privacy_Power','Privacy hardware supply independent of Linux peripheral switching',10)
    for i,vin in enumerate(['5V_SYS','FLEX_5V_PORT']):
        s.component(ideal,'U90'+str(i+1),'LM66100DCKR',76.2+i*111.76,76.2,{'1':vin,'2':'GND','3':'5V_PRIVACY_HW','4':None,'5':'GND','6':'5V_PRIVACY_HW'},source='https://www.ti.com/lit/ds/symlink/lm66100.pdf',status='reverse_blocking_OR_proposal; leakage/inrush/threshold_tests_required')
    s.component(ldo,'U903','TPS7A2033PDBVR',302.26,76.2,{'1':'5V_PRIVACY_HW','2':'GND','3':'5V_PRIVACY_HW','4':None,'5':'PRIV_3V3_HW'})
    for i,net in enumerate(['5V_SYS','FLEX_5V_PORT','5V_PRIVACY_HW','PRIV_3V3_HW']):s.cap('C90'+str(i+1),'2.2uF /10V effective>=1uF',45.72+i*81.28,144.78,net)
    s.text('Privacy supply ORs main5V with module/service-side5V through reverse-blocking devices.\nNo Linux-controlled enable in this redLED/isolation supply.\nCore service power must not backfeed carrier throughU302 or any signal.\nVerify actual module5V/JST/USB power paths; no duplicate external5V sources tied directly.\nReverse-current leakage, signal-voltage bounds, ramps and switch failures require bench validation.',12.7,218.44)
    sheets.append(s)
    # Power-input worksheet: exact controller/eFuse pins, unresolved gating remains OPEN.
    s=Sheet('10_USB_C_Power','USB-C PD negotiation / protection — power-path gating deliberately unresolved',11)
    pd=load_symbol('Interface_USB','STUSB4500QTR')
    pdnets={'1':'PD_CC1','2':'PD_CC1','3':None,'4':'PD_CC2','5':'PD_CC2','6':'PD_RESET','7':'PD_CFG_SCL','8':'PD_CFG_SDA','9':'PD_DISCH','10':'GND','11':'PD_ATTACH_N','12':'GND','13':'GND','14':'PD_OK3_N','15':None,'16':'PD_VBUS_EN_N','17':None,'18':'USB_C_VBUS_RAW','19':'PD_ALERT_N','20':None,'21':'PD_VREG1V2','22':'GND','23':'PD_VREG2V7','24':'USB_C_VBUS_RAW','25':'GND'}
    s.component(pd,'U1001','STUSB4500QTR',88.9,101.6,pdnets,status='DS12499Rev8_pin_table_checked;NVM_and_load_gating_HOLD')
    s.resistor('R1001','100k RESET low',40.64,175.26,'PD_RESET','GND')
    s.cap('C1001','1uF /10V',88.9,175.26,'PD_VREG1V2');s.cap('C1002','1uF /10V',132.08,175.26,'PD_VREG2V7')
    s.cap('C1003','1uF /35V raw',40.64,228.6,'USB_C_VBUS_RAW')
    s.header('J1001','PD connector LOGICAL boundary',190.5,76.2,['USB_C_VBUS_RAW','GND','PD_CC1','PD_CC2'],4,status='LOGICAL_ONLY;USB-C_MPN/ESD/connector_pins_NOT_SELECTED')
    ef=custom('TPS259470ARPWR',[(1,'EN_UVLO','input'),(2,'OVLO','input'),(3,'AUXOFF','open_collector'),(4,'FAULT','open_collector'),(5,'IN','power_in'),(6,'OUT','power_out'),(7,'DVDT','passive'),(8,'GND','power_in'),(9,'ILM','passive'),(10,'ITIMER','passive')],
        'https://www.ti.com/lit/ds/symlink/tps25947.pdf',description='SLVSFC9C table5-1; exactHotRod footprintTBD')
    s.component(ef,'U1002','TPS259470ARPWR',302.26,101.6,{'1':'EFUSE_EN_HOLD','2':'EFUSE_OVLO','3':None,'4':'EFUSE_FAULT','5':'PD_GATED_VBUS_PENDING','6':'HV_PROTECTED','7':'EFUSE_DVDT','8':'GND','9':'EFUSE_ILM','10':None},status='pin_table_checked;POWER_PATH_IS_OPEN_DRAFT_NOT_OPERATIONAL')
    s.resistor('R1002','100k HOLD_OFF',259.08,175.26,'EFUSE_EN_HOLD','GND')
    s.resistor('R1003','TBD_ILIM_NOT_OLD4.02k',302.26,175.26,'EFUSE_ILM','GND')
    s.resistor('R1004','TBD_OVP_TOP',350.52,175.26,'PD_GATED_VBUS_PENDING','EFUSE_OVLO')
    s.resistor('R1005','TBD_OVP_BOTTOM',350.52,228.6,'EFUSE_OVLO','GND')
    s.cap('C1004','TBD_INRUSH_SOA',302.26,228.6,'EFUSE_DVDT')
    s.text('HOLD: no rawVBUS-to-load gate is drawn until topology/ratings are verified.\nPD_GATED_VBUS_PENDING is NOT shorted toRAW. EN is held low, not assumed valid.\nPOWER_OK3 can remain asserted on detach; it is not a safe lone enable.\nDefineNVM20V/current, valid-contract+attachment gating, TVS/ESD/fuse and source limits.\nThis deliberately incomplete power-input worksheet MUST NOT be built.',12.7,269.24,.95)
    sheets.append(s)
    # Root hierarchy; no reference PCB copied or represented as an Ari layout.
    root=e('kicad_sch',e('version',a(20250114)),e('generator',a('eeschema')),e('generator_version','10.0'),e('uuid',ROOT_ID),e('paper','A3'),
        e('title_block',e('title','Ari Speaker — Stage2 hierarchical review draft'),e('date','2026-11-26'),e('rev','0.2.0-draft'),
        e('company','Ari Speaker'),e('comment',a(1),'Not for manufacture; incomplete items visible on sheets')),e('lib_symbols'))
    for i,s in enumerate(sheets):
        x=20.32+(i%3)*129.54;y=50.8+(i//3)*58.42
        root.append(e('sheet',e('at',a(x),a(y)),e('size',a(114.3),a(35.56)),e('fields_autoplaced',a('yes')),
            e('stroke',e('width',a(.254)),e('type',a('default'))),e('fill',e('color',a(0),a(0),a(0),a(0))),e('uuid',s.id),
            prop('Sheetname',s.name,x+57.15,y-2.54,False),prop('Sheetfile',s.name+'.kicad_sch',x+57.15,y+38.1,False),
            e('instances',e('project',PROJECT,e('path','/'+ROOT_ID,e('page',str(s.number)))))))
        root.append(e('text',s.name.replace('_',' '),e('at',a(x+8),a(y+15),a(0)),fx(1.4,'left'),e('uuid',uid('root-title-'+s.name))))
        s.save()
    root.append(e('text','REAL EDITABLE DRAFT — known pins connected; unresolved choices explicitlyHOLD/TBD.\nOfficial CM5IO-derived module symbol; other circuits are Ari draft work.\nSee reports/stage2 and documentation/stage2; no manufacturing package or physical validation.',e('at',a(20.32),a(20.32),a(0)),fx(1.1,'left'),e('uuid',uid('root-notes'))))
    root.append(e('sheet_instances',e('path','/',e('page','1'))))
    (OUT/(PROJECT+'.kicad_sch')).write_text(dumps(root)+'\n')
    # Fresh project: DO NOT inherit upstream ignored ERC/DRC settings.
    project=OUT/(PROJECT+'.kicad_pro')
    if not project.exists():project.write_text(json.dumps({'meta':{'filename':project.name,'version':1},'text_variables':{'DRAFT_STATUS':'NOT FOR ASSEMBLY'}},indent=2)+'\n')
    rootlib=e('kicad_symbol_lib',e('version',a(20241209)),e('generator',a('kicad_symbol_editor')))
    reflib=e('kicad_symbol_lib',e('version',a(20241209)),e('generator',a('kicad_symbol_editor')))
    for key,s in library.items():
        if key.startswith('Ari:') or key.startswith('RPiReference:'):
            ss=copy.deepcopy(s);ss[1]=key.split(':',1)[1]
            (rootlib if key.startswith('Ari:') else reflib).append(ss)
    (LIB/'Ari.kicad_sym').write_text(dumps(rootlib)+'\n');(LIB/'RPiReference.kicad_sym').write_text(dumps(reflib)+'\n')
    # Only project-local tables are changed.
    table=e('sym_lib_table',e('version',a(7)))
    for name in ['Ari','RPiReference']:
        table.append(e('lib',e('name',name),e('type','KiCad'),e('uri','${KIPRJMOD}/../libraries/'+name+'.kicad_sym'),e('options',''),e('descr','Ari Stage2 local/reference symbols')))
    for name in sorted({k.split(':')[0] for k in library if not k.startswith(('Ari:','RPiReference:'))}):
        table.append(e('lib',e('name',name),e('type','KiCad'),e('uri','${KICAD10_SYMBOL_DIR}/'+name+'.kicad_sym'),e('options',''),e('descr','Installed KiCad library')))
    (OUT/'sym-lib-table').write_text(dumps(table)+'\n')
    fpt=e('fp_lib_table',e('version',a(7)),e('lib',e('name','CM5IO'),e('type','KiCad'),e('uri','${KIPRJMOD}/../../references/reference-designs/cm5io-upstream/CM5IO.pretty'),e('options',''),e('descr','Immutable official CM5IO reference footprint; not an Ari board')))
    (OUT/'fp-lib-table').write_text(dumps(fpt)+'\n')
    report=ROOT/'reports/stage2';report.mkdir(parents=True,exist_ok=True)
    (report/'drawn-components.json').write_text(json.dumps(components,indent=2)+'\n')
    with (report/'pin-net-review.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(pin_records[0]),lineterminator='\n');w.writeheader();w.writerows(pin_records)
    print(f'Generated {len(sheets)+1} editable sheets; {len(components)} symbol units; {len(pin_records)} explicit pin dispositions.')


if __name__=='__main__':build()
