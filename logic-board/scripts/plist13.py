import json,re,csv,collections
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
OUT='/mnt/project-files/BBSHD-Logic-V12/Parts list/'
FX=0.72
o=json.load(open('/root/w/bomx13.json'))
fit=collections.defaultdict(list)
for x in o:
    if x['dnp'] or not x.get('f_Mfg Part #'): continue
    fit[x['f_Mfg Part #'].strip()].append(x['ref'])
def split(m,refs):
    a=[r for r in fit[m] if r in refs];assert len(a)==len(refs),(m,a)
    fit[m]=[r for r in fit[m] if r not in refs];fit[m+'|b']=a
split('TNPW04022K00BEED','R149 R151 R153 R164 R168'.split());split('SMF4L5.0A','D111 D112 D113 D114 D116 D117 D118 D126'.split());split('GRT31CC71E226ME13K','C110 C111 C112 C113 C207'.split())
key=lambda r:(re.match(r'[A-Z]+',r)[0],[int(n) for n in re.findall(r'\d+',r)])
O='Oct 2026'
# mpn: (description, order part (None=same), maker, DK number, stock, price USD, note, src)
D={
'STM32F405RGT6':('Processor, LQFP-64',None,'STMicroelectronics','497-11767-ND','37,884',round(22.75*FX,2),'LCSC C15742 is cheaper: 372 in stock, from $5.27. Price converted from CA$22.75.'),
'INA4181A1IPWR':('Current amplifier, 4 channel, TSSOP-20',None,'Texas Instruments','296-49081-1-ND','443',1.71,''),
'LM5164QDDARQ1':('12 V converter, 100 V 1 A, SO-8 with pad','LM5164DDAR','Texas Instruments',None,'0 (both versions)',None,'BUY FROM LCSC: C477928, LM5164DDAR, 175 in stock, from $2.53 (28 Dec 2026). Same chip without the automotive grade. DigiKey, Mouser and TI all show none; factory lead time 26 weeks.'),
'RT8259GJ6':('5 V converter, 24 V 1.2 A, TSOT-23-6',None,'Richtek',None,'Obsolete',None,'BUY FROM LCSC: C425775, 15,005 in stock, from $0.13. Discontinued at DigiKey, so buy spares; a future revision should move to a current part.'),
'AZ1117CH-3.3TRG1':('3.3 V regulator, 1 A, SOT-223',None,'Diodes Incorporated','AZ1117CH-3.3TRG1DICT-ND','235,717',round(.32*FX,2),''),
'SN65HVD1050AQDRQ1':('CAN transceiver, SOIC-8',None,'Texas Instruments','296-23669-1-ND','2,839',3.63,''),
'EJ2832AA2':('Bluetooth module, nRF52832, 5.1 x 11.3 mm',None,'KAGA FEI','865-EJ2832AA2CT-ND','265',15.21,'New in V12, replaces the discontinued EYSGJNZWY. Do not fit an EYSGJNZWY on V12, or this part on V11 or older: one pad needs a different voltage. Arrow and Verical listed 748 at about $13.09. Needs its own firmware loaded once.'),
'C3E-8.000-12-1020-R':('Crystal, 8 MHz',None,'Aker','3997-C3E-8.000-12-1020-RCT-ND','431',.61,''),
'B3U-1000PM':('Boot button','B3U-1000P','Omron','SW1020CT-ND','114,636 ('+O+')',1.17,'Same switch. The PM version is only sold as a 1,000 piece reel.'),
'636101111001':('Antenna socket, U.FL type',None,'Wurth Elektronik','732-636101111001CT-ND','21,846 ('+O+')',.59,'Only needed with the Bluetooth module.'),
'7447714680':('Inductor, 68 uH, 12 V converter',None,'Wurth Elektronik','732-2995-1-ND','5,032',round(3.63*FX,2),''),
'NR6028T150M':('Inductor, 15 uH, 5 V converter','NRS6028T150MMGJV','Taiyo Yuden','587-NRS6028T150MMGJVCT-ND','481',.36,'Original is discontinued. Same maker, size, inductance, current and resistance.'),
'MLZ1608N3R3LTD25':('Inductor, 3.3 uH, 0603',None,'TDK','445-MLZ1608N3R3LTD25CT-ND','6',.14,'Only 6 left at DigiKey.'),
'TR/3216LV750-R':('Fuse for display battery wire, 125 V, 1206','TR/3216LV1-R','Eaton','283-5283-1-ND','9,469',round(2.23*FX,2),'0.75 A version is not stocked by DigiKey or LCSC. This is the 1 A version, still below the 1.5 A fuse on the power board. Must be rated above 84 V DC.'),
'RSX051VYM30FHTR':('Schottky diode, 30 V 0.5 A, TUMD2M',None,'Rohm','RSX051VYM30FHCT-ND','10,109',.39,''),
'1N4148WQ-7-F':('Diode, 100 V, SOD-123','1N4148W-7-F','Diodes Incorporated','1N4148W-FDICT-ND','343,782 ('+O+')',round(.27*FX,2),'Same diode without the automotive grade; the automotive one is out of stock.'),
'KDZVTFTR3.9B':('Zener diode, 3.9 V',None,'Rohm','KDZVTFTR3.9BCT-ND','6,385',.69,''),
'SMF4L5.0A':('Surge protection diode, 5 V',None,'Littelfuse','F7465CT-ND','5,070 ('+O+')',.362,''),
'BSS123W-7-F':('MOSFET, 100 V, SOT-323','BSS123WQ-7-F','Diodes Incorporated','BSS123WQ-7-FDICT-ND','187,040 (date not shown)',.28,'Automotive version of the same part; the plain one is out of stock.'),
'LTST-C191KGKT':('LED, green, 0603',None,'Lite-On','160-1446-1-ND','2,250,130 ('+O+')',.15,''),
'LTST-C191KRKT':('LED, red, 0603',None,'Lite-On','160-1447-1-ND','1,477,292 ('+O+')',.15,''),
'CGA2B3X7R1H104K050EE':('Capacitor, 0.1 uF 50 V X7R 0402',None,'TDK','445-CGA2B3X7R1H104K050EECT-ND','56,967',.19,'Price shown is for one piece; lower at 10.'),
'C0402C103K1RACAUTO':('Capacitor, 10 nF 100 V X7R 0402',None,'KEMET','399-C0402C103K1RACAUTOCT-ND','82,081',.29,''),
'CGA2B2X8R2A102K050BA':('Capacitor, 1 nF 100 V X8R 0402',None,'TDK','445-15935-1-ND','8,885',.28,''),
'CL05C150JC51PNC':('Capacitor, 15 pF 100 V 0402',None,'Samsung','1276-CL05C150JC51PNCCT-ND','123,361',.10,''),
'GRT155R61E225KE13D':('Capacitor, 2.2 uF 25 V X5R 0402','GRM155R61E225ME15D','Murata','490-10457-1-ND','1,440,955',.17,'Original is out of stock. Same maker, value, voltage and size; tolerance 20% instead of 10%. Price is approximate.'),
'CGA3E2X7R2A222K080AE':('Capacitor, 2.2 nF 100 V X7R 0603','GCM188R72A222KA37D','Murata','490-4929-1-ND','57,494',None,'Original is out of stock (24 week lead time). Same value, voltage and size. Price not readable.'),
'GRT31CC71E226ME13K':('Capacitor, 22 uF 25 V X7S 1206',None,'Murata','490-GRT31CC71E226ME13KCT-ND','128,204 ('+O+')',1.22,'$0.79 each at 10.'),
'CGA3E2X7R2A332K080AA':('Capacitor, 3.3 nF 100 V X7R 0603',None,'TDK','445-5809-1-ND','5,362',.13,'Marked not for new designs; fine for this build.'),
'12101C475K4T2A':('Capacitor, 4.7 uF 100 V X7R 1210',None,'KYOCERA AVX','478-KAM32LR72A475KUCT-ND','65,913',.88,'Same part as on the power board: buy both boards together. Price approximate.'),
'CGA4J1X7R1H475K125AE':('Capacitor, 4.7 uF 50 V X7R 0805','GRM21BZ71H475KE15L','Murata','490-GRM21BZ71H475KE15LCT-ND','37,681',.63,'Original showed 0 in October. Same substitute as on the power board.'),
'GA0603A560JXAAC31G':('Capacitor, 56 pF 50 V 0603',None,'Vishay','720-GA0603A560JXAAC31GCT-ND','7,278',.27,''),
'RK73Z1ETTP':('Resistor, 0 Ohm link, 0402',None,'KOA Speer','2019-RK73Z1ETTPCT-ND','7,639,007',.10,''),
'TNPW04021K50BEED':('Resistor, 1.5 kOhm 0.1%, 0402',None,'Vishay','TNP1.50KDACT-ND','34,266',.26,''),
'TNPW0603100KBEEA':('Resistor, 100 kOhm 0.1%, 0603',None,'Vishay','TNP100KAACT-ND','70,792',.26,''),
'MCS0402PD1003DE500':('Resistor, 100 kOhm 0.5%, 0402',None,'Vishay','749-1519-1-ND','7,067',.19,''),
'TNPW040210K0BEED':('Resistor, 10 kOhm 0.1%, 0402',None,'Vishay','TNP10.0KDACT-ND','1,682,899',.219,'Also used on the power board.'),
'RC0603FR-0710KL':('Resistor, 10 kOhm 1%, 0603',None,'YAGEO','311-10.0KHRCT-ND','269,541',.10,'Price approximate.'),
'TNPW04021K00BEED':('Resistor, 1 kOhm 0.1%, 0402',None,'Vishay','TNP1.00KDACT-ND','542,592',.219,''),
'TNPW080520R0BEEA':('Resistor, 20 Ohm 0.1%, 0805',None,'Vishay','541-4564-1-ND','7,287',.47,''),
'TNPW060322R0BEEA':('Resistor, 22 Ohm 0.1%, 0603',None,'Vishay','541-TNPW060322R0BEEACT-ND','9,550',.35,''),
'TNPW0402220RBEED':('Resistor, 220 Ohm 0.1%, 0402',None,'Vishay','541-3140-1-ND','462',.26,''),
'TNPW04022K00BEED':('Resistor, 2 kOhm 0.1%, 0402',None,'Vishay','TNP2.00KDACT-ND','142,561',.26,''),
'RC0805FR-07357KL':('Resistor, 357 kOhm, KEY circuit, 0805','RC0805FR-07360KL','YAGEO','311-360KCRCT-ND','36,044',.10,'360 kOhm instead of 357 kOhm: no 357 kOhm 0805 that I checked is stocked. KEY reads 0.8% low, which does not matter for on/off. Keep 0805: KEY sees up to 84 V. Price approximate.'),
'RC0805FR-07680KL':('Resistor, 680 kOhm 1%, KEY switch-on, 0805',None,'YAGEO','311-680KCRCT-ND','5,570 (check: page unclear)',.10,'Price approximate.'),
'AC0603FR-07357KL':('Resistor, 357 kOhm 1%, 0603',None,'YAGEO','13-AC0603FR-07357KLCT-ND','6,200',.10,''),
'RN73H1JTTD4423B25':('Resistor, 442 kOhm 0.1%, 0603',None,'KOA Speer','2019-RN73H1JTTD4423B25CT-ND','2,882',.24,''),
'RN73H1ETTP5232B25':('Resistor, 52.3 kOhm 0.1%, 0402',None,'KOA Speer','2019-RN73H1ETTP5232B25CT-ND','3,788',.48,''),
'SG73P1JTTD60R4F':('Resistor, 60.4 Ohm 1%, CAN, 0603',None,'KOA Speer','2019-SG73P1JTTD60R4FCT-ND','4,938',.13,''),
'TNPW080566K5BEEA':('Resistor, 66.5 kOhm 0.1%, 0805',None,'Vishay','541-3814-1-ND','0; restock due 19 Jan 2027',.41,'BACKORDER. The power board needs three more of these. Stopgap: Yageo RC0805FR-0766K5L, 311-66.5KCRCT-ND, 1%, less exact.'),
'RG1608P-4992-B-T5':('Resistor, 49.9 kOhm 0.1%, 0603',None,'Susumu','RG16P49.9KBCT-ND','98,368',.10,''),
'BAV21W-7-F':('Diode, 200 V, SOD-123, KEY circuit',None,'Diodes Incorporated','BAV21W-FDICT-ND','236,425',round(.41*FX,2),'Read 29 Dec 2026.'),
'RC0402FR-0711KL':('Resistor, 11 kOhm 1%, 0402',None,'YAGEO','311-11.0KLRCT-ND','448,927',.10,'Read 29 Dec 2026. Price approximate.'),
'BZT52C13-TP':('Zener diode, 13 V, SOD-123','MMSZ5243B-TP','Micro Commercial Components','MMSZ5243B-TPMSCT-ND','3,424',.14,'Original is out of stock. Same maker, voltage, power and size.'),
'AO3407A':('MOSFET, P-channel 30 V, SOT-23, KEY circuit',None,'Alpha & Omega Semiconductor','785-1006-1-ND','382,246',round(.83*FX,2),'Do not swap: chosen because it needs at least 1.4 V to switch on. Marked not for new designs, but well stocked.'),
}
CHK='Same maker, 100 V, same pins and enable threshold (1.45 to 1.55 V) as the LM5164, compared in both TI datasheets. 0.5 A instead of 1 A; the load is estimated at 0.2 A. Read 29 Dec 2026.'
def lc_(m,desc,part,mk,note):D[m]=(desc,part,mk,None,None,None,note)
lc_('LM5164QDDARQ1','12 V converter, 100 V 1 A, SO-8 with pad','LM5164DDAR','Texas Instruments','MUST be the 1 A LM5164, not the LM5163 that V10 allowed: a display on 5 V needs it. LCSC stock page is from 28 Dec 2026, recheck. TME listed 4,153 at $5.88. DigiKey and Mouser are out of stock. Do not buy the -Q1 version from LCSC at $26.')
lc_('STM32F405RGT6','Processor, LQFP-64',None,'STMicroelectronics','Same part as at DigiKey, about $9 cheaper.')
lc_('SN65HVD1050AQDRQ1','CAN transceiver, SOIC-8','SN65HVD1050DR','Texas Instruments','Same chip without the automotive grade.')
lc_('SCT2330TVBR','5 V converter, 3 A, TSOT-23-6',None,'Silicon Content Technology','Since V10, replaces the discontinued RT8259. Stock page from 19 Oct 2026; recheck.')
lc_('SMMS0630-100M','Inductor, 10 uH 5.5 A, 5 V converter',None,'Shun Xiang Nuo','Since V10. Stands the converter\'s 5 A fault limit.')
lc_('GRT31CC71E226ME13K|b','Capacitor, 22 uF 25 V X5R 1206, 5 V, 3.3 V and display 5 V','GRM31CR61E226KE15L','Murata','Only for these five. C106 to C108 keep the X7S part.')
lc_('TNPW040210K0BEED','Resistor, 10 kOhm 1%, 0402','0402WGF1002TCE','UNI-ROYAL','Fit all 10 kOhm places. The LCSC file adds two more for R156 and R158.')
lc_('TNPW04021K00BEED','Resistor, 1 kOhm 1%, 0402','0402WGF1001TCE','UNI-ROYAL','')
lc_('TNPW0402220RBEED','Resistor, 220 Ohm 1%, 0402','0402WGF2200TCE','UNI-ROYAL','')
lc_('TNPW04022K00BEED|b','Resistor, 2 kOhm 1%, 0402','0402WGF2001TCE','UNI-ROYAL','Only for these five. R172, R178 and R179 keep the 0.1% part.')
lc_('CGA2B3X7R1H104K050EE','Capacitor, 0.1 uF 50 V X7R 0402','CL05B104KB54PNC','Samsung','')
lc_('SMF4L5.0A|b','Surge protection diode, 5 V','SMF5.0A','MDD','Only for these eight. D106 and D107 keep the original.')
lc_('AO3407A','MOSFET, P-channel 30 V, SOT-23, KEY circuit',None,'Alpha & Omega Semiconductor','Take only the one made by AOS (Alpha & Omega). Copies are sold under this number and their switch-on voltage is unknown.')
lc_('MLZ1608N3R3LTD25','Ferrite bead, 600 Ohm, 0603','BLM18KG601SN1D','Murata','Replaces the 3.3 uH filter coil, which is nearly out of stock.')
D['SRR1050A-680Y']=('Inductor, 68 uH 1.65 A ferrite, 12 V converter',None,'Bourns','SRR1050A-680YCT-ND','12,755',round(1.72*FX,2),'Used instead of the SMMS1040-680MT, whose maker limits it to 30 V; this coil sees over 70 V. Fits the same pads.')
D['RC0402FR-0710RL']=('Resistor, 10 Ohm 1%, 0402, current sensing inputs',None,'YAGEO','311-10.0LRCT-ND','142,765',round(.15*FX,2),'Since V10. Do not fit a higher value.')
D['RC0402FR-073K6L']=('Resistor, 3.6 kOhm 1%, 0402, speed sensor',None,'YAGEO','311-3.6KLRCT-ND','119',.10,'Was 2 kOhm in V9. Price approximate.')
D['TNPW080566K5BEEA']=('Resistor, 66.5 kOhm 0.1%, 0805',None,'Vishay','71-TNPW080566K5BEEA','4,035',.50,'BUY FROM MOUSER, together with the three for the power board. Keep this part: it runs at about 0.1 W.')
lc_('AP2553W6-7','Current limiter for the display 5 V, SOT-26',None,'Diodes Incorporated','New in V11. Not the AP2553A (it stays off after an overload) and not the AP2552 (inverted enable). Stock page from 13 Dec 2026.')
D['VSSAF510-M3/H']=('Schottky diode, 100 V 5 A, DO-221AC',None,'Vishay','VSSAF510-M3/HGICT-ND','35,935',round(1.29*FX,2),'New in V11. Keeps battery voltage out of the 5 V supply. Do not swap for a 1 A or a lower voltage diode.')
D['RC0402FR-0720KL']=('Resistor, 20 kOhm 1%, 0402, display current limit',None,'YAGEO','311-20.0KLRCT-ND','1,703,736',round(.16*FX,2),'New in V11. Sets the display limit to about 1.25 A.')
D={k:v for k,v in D.items() if k in fit}
LCSC={'LM5164QDDARQ1':('C477928','175',2.53),'AP2553W6-7':('C212302','56,250',.11),'STM32F405RGT6':('C15742','1,687',5.27),'SN65HVD1050AQDRQ1':('C14019','9,769',.40),'SCT2330TVBR':('C509067','3,040',.72),'SMMS0630-100M':('C128692','110,040',.05),
'GRT31CC71E226ME13K|b':('C77091','41,370',.13),'TNPW040210K0BEED':('C25744','12,498,900',.01),'TNPW04021K00BEED':('C11702','3,469,500',.01),'TNPW0402220RBEED':('C25091','1,266,600',.01),'TNPW04022K00BEED|b':('C4109','5,768,200',.01),
'CGA2B3X7R1H104K050EE':('C307331','1,493,200',.01),'SMF4L5.0A|b':('C193402','361,000',.02),'AO3407A':('C15155','53,565',.10),'MLZ1608N3R3LTD25':('C85833','1,363,100',.01)}
MOU={'TNPW080566K5BEEA'}
assert set(D)==set(fit),(set(fit)-set(D),set(D)-set(fit))
wb=Workbook();ws=wb.active;ws.title='Parts list'
F=lambda **k:Font(name='Arial',size=k.pop('size',10),**k)
W=Alignment(wrap_text=True,vertical='top')
ws['A1']='BBSHD logic board V12, parts list';ws['A1'].font=F(size=14,bold=True)
ws['A2']='Boards';ws['C2']=1;ws['A2'].font=F();ws['C2'].font=F(bold=True,color='0000FF');ws['C2'].fill=PatternFill('solid',fgColor='FFF2CC')
ws['D2']=f'Change the yellow cell. Prices are USD per piece, read 28 or 29 Dec 2026 unless a date is shown. Prices read in Canadian dollars were converted at {FX}.';ws['D2'].font=F()
H=['#','Per board','Needed','Part','Reference','Schematic part number','Part to order','Buy from','Order number','Stock','Price','Cost','Notes']
def head(r,h=H):
    for i,t in enumerate(h,1):
        c=ws.cell(r,i,t);c.font=F(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='1F3A5F');c.alignment=W
head(4);r=5;dk=[];lc=[];mo=[]
for n,(m,d) in enumerate(D.items(),1):
    desc,sub,mk,num,st,pr,note=d;refs=sorted(fit[m],key=key);m0=m.split('|')[0];part=sub or m0
    src='DigiKey'
    if m in LCSC:src='LCSC';num,st,pr=LCSC[m]
    if m in MOU:src='Mouser'
    row=[n,len(refs),f'=B{r}*$C$2',desc,', '.join(refs),m0,part,src,num,st,pr,f'=IF(K{r}="","",C{r}*K{r})',note]
    for i,v in enumerate(row,1):
        c=ws.cell(r,i,v);c.font=F();c.alignment=W
    if part!=m0: ws.cell(r,7).fill=PatternFill('solid',fgColor='FCE4D6')
    if src!='DigiKey': ws.cell(r,8).fill=PatternFill('solid',fgColor='FFE699')
    ws.cell(r,11).number_format=ws.cell(r,12).number_format='$0.00'
    if src=='DigiKey': dk.append([len(refs),num,part,' '.join(refs)])
    if src=='Mouser':mo.append([len(refs),num,part,' '.join(refs)])
    if src=='LCSC': lc.append([len(refs),num,part,' '.join(refs)])
    r+=1
for ref,p,w,pins in(('JM1','MTMM-110-09-L-D-350','signal',20),('JP1','MTMM-103-09-L-D-350','supply',6)):
    n+=1
    row=[n,1,f'=B{r}*$C$2',f'{pins} pin header, 2 mm ({w} connector)',ref,'(none chosen before)',p,'Samtec direct',p,'Not checked',None,f'=IF(K{r}="","",C{r}*K{r})','CONFIRM WITH SAMTEC FIRST: board gap 13.6 mm, mating with the SQW socket on the power board. Post 8.9 mm, overall 13.6 mm. I calculate the pins reach into the socket by an acceptable 2.6 to 5.0 mm, using an insulator height of 1.5 mm that I inferred. The 16 pin sister part is $1.31 at Samtec.']
    for i,v in enumerate(row,1):
        c=ws.cell(r,i,v);c.font=F();c.alignment=W
    ws.cell(r,8).fill=PatternFill('solid',fgColor='FFE699');r+=1
last=r-1
ws.cell(r,2,f'=SUM(B5:B{last})');ws.cell(r,4,'Total, priced lines only');ws.cell(r,12,f'=SUM(L5:L{last})').number_format='$0.00'
for i in(2,4,12): ws.cell(r,i).font=F(bold=True)
r+=2
for t in ('Orange = a substitute for the schematic part; the schematic still has the original. Yellow = not from DigiKey. LCSC prices are the lowest shown and may need volume; small parts have a minimum order, often 100.',
 'Not included: bare board, wires, M2 screws and standoffs, Tag-Connect TC2030 programming cable, and an antenna if you fit the Bluetooth module.',
 'Quantities are exact, except two extra 10 kOhm resistors in the LCSC file (see below). For hand assembly, add 5 to 10 spares of each 0402 and 0603 part; they are easy to lose.'):
    ws.cell(r,1,t).font=F();r+=1
r+=1;ws.cell(r,1,'Left off the board on purpose').font=F(size=12,bold=True);r+=1
for t in ('Solder jumpers SJ1 to SJ7 are part of the board: nothing to buy.',
 'Pedal sensor pull-ups R156 and R158 (10 kOhm, TNPW040210K0BEED): unfitted as on the Shrimp, but needed if the BBSHD pedal sensor has open-collector outputs (not confirmed). The LCSC file has two extra 10 kOhm resistors for them.',
 'Also unfitted on the original Shrimp: R107, R162.'):
    ws.cell(r,1,t).font=F();r+=1
for c,w in zip('ABCDEFGHIJKLM',(4,8,8,34,34,25,24,14,30,20,9,9,64)): ws.column_dimensions[c].width=w
ws.freeze_panes='E5';ws.page_setup.orientation='landscape';ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0;ws.sheet_properties.pageSetUpPr.fitToPage=True
wb.save(OUT+'BBSHD-Logic-V12 parts list.xlsx')
for f,h,rows in(('DigiKey upload, one board.csv','DigiKey Part Number',dk),('LCSC upload, one board.csv','LCSC Part Number',lc),('Mouser upload, one board.csv','Mouser Part Number',mo)):
    with open(OUT+f,'w',newline='') as fh:
        w=csv.writer(fh);w.writerow(['Quantity',h,'Manufacturer Part Number','Customer Reference']);w.writerows(rows+([[2,'C25744','0402WGF1002TCE','Spare for R156 R158']] if f.startswith('LCSC') else []))
# check
allr=[x['ref'] for x in o if not x['dnp'] and x.get('f_Mfg Part #')]
got=[a for q in dk+lc+mo for a in q[3].split()]
assert sorted(got)==sorted(allr) and len(set(got))==len(got)
assert all(q[0]==len(q[3].split()) and q[1] for q in dk+lc+mo)
dn=[x['ref'] for x in o if x['dnp']];assert not set(dn)&set(got)
print('fitted',len(allr)+2,'dk',len(dk),sum(q[0] for q in dk),'lcsc',lc,'types',len(D)+2)
print('nompn fitted',sorted(x['ref'] for x in o if not x['dnp'] and not x.get('f_Mfg Part #')))
print('dnp',dn)
print('cost',sum(len(fit[m])*(d[5] or 0) for m,d in D.items()))
