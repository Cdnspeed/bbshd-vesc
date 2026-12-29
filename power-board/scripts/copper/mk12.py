import sys;sys.path.insert(0,'/tmp/w13');from cu import *
from collections import defaultdict
import csv
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter as L
print({p[1]:g(p,'net')[0][-1] for p in g(F['IC103'],'pad') if g(p,'net')})
B=defaultdict(list)
for r,f in F.items():
    if r[0]=='H':continue
    pr={p[1]:p[2] for p in g(f,'property')};B[pr['Mfg Part #']].append(r)
nk=lambda r:(''.join(c for c in r if c.isalpha()),int(''.join(c for c in r if c.isdigit()) or 0))
DK='https://www.digikey.com/en/products/detail/';LC='https://www.lcsc.com/product-detail/'
# schematic mpn: what, digikey order mpn, dk no, stock, price(1 board qty), url, lcsc(mpn,no,stock,price,url,note), note
R=[
('IPTC020N13NM6','MOSFET, 135 V 1.8 mOhm, top-cooled TOLT (PG-HDSOP-16)','IPTC020N13NM6ATMA1','448-IPTC020N13NM6ATMA1CT-ND','71 (18 Oct 2026), check',6.303,DK+'infineon-technologies/IPTC020N13NM6ATMA1/21676111',None,'Few in stock and a factory lead time of 33 to 52 weeks. Second source: Newark 08AM2270, 335 in stock, $7.73 each at 10. Backup, same package and pins: IPTC017N12NM6ATMA1, 120 V, DigiKey 448-IPTC017N12NM6ATMA1CT-ND, 3,200 in stock (18 Oct 2026), $5.86 each at 10; only 10 to 18 V above the simulated spikes. LCSC lists only a VBsemi copy (C52742238), do not use it.'),
('EKYC101ELL331MK25S','Bulk capacitor, 330 uF 100 V, 12.5 x 25 mm','EKYC101ELL331MK25S','','Not confirmed',None,'https://www.digikey.com/en/products/result?keywords=EKYC101ELL331MK25S',None,'Bend both leads 4 to 5 mm toward the outer edge. Check DigiKey stock first. Alternate, same holes: Rubycon 100ZLJ220M12.5X25, DigiKey 1189-1040-ND, 80,468 in stock, $2.01 each. Hold until the recess measurement confirms that 25 mm capacitors fit.'),
('12101C475K4T2A','Ceramic capacitor, 4.7 uF 100 V X7R 1210','12101C475K4T2A','478-KAM32LR72A475KUCT-ND','65,913',0.73,DK+'kyocera-avx/12101C475K4T2A/9374708',('C1210X475K101TX','C5451695','290 (25 Oct 2026)',0.1766,LC+'C5451695.html','Other brand; capacitance at 84 V not checked'),''),
('CSS2725FTL250','Current shunt, 0.25 mOhm 1% 4 W, 2725','CSS2725FTL250','CSS2725FTL250CT-ND','57',1.66,DK+'stackpole-electronics-inc/CSS2725FTL250/1923223',('LR2725-24R00025F1','C154693','5,385 (13 Oct 2026)',0.5097,LC+'C154693.html','Other brand (RALEC); compare pad drawing before using'),'Low DigiKey stock, 27 week factory lead time.'),
('UCC27211DRMR','Half-bridge gate driver, VSON-8 4 x 4 mm','UCC27211ADRMR','296-UCC27211ADRMRCT-ND','835',2.59,DK+'texas-instruments/ucc27211adrmr/6572575',('UCC27211ADRMR','C1848363','8,131 (14 Dec 2026)',1.0058,LC+'gate-drivers_texas-instruments-ucc27211adrmr_C1848363.html','A version'),'Schematic part UCC27211DRMR is out of stock at DigiKey until about April 2027. The A version has the same pin order.'),
('CGA4J1X7R1H475K125AE','Ceramic capacitor, 4.7 uF 50 V X7R 0805','GRM21BZ71H475KE15L','490-GRM21BZ71H475KE15LCT-ND','37,681',0.63,DK+'murata-electronics/GRM21BZ71H475KE15L/13904833',('GRM21BZ71H475KE15L','C437557','71,465 (27 Nov 2026)',0.0761,LC+'C437557.html','Same substitute as DigiKey'),'Schematic part (TDK) showed 0 in stock in October; same value, voltage and size.'),
('CGA3E1X7R1V105K080AC','Ceramic capacitor, 1 uF 35 V X7R 0603','C1608X7R1V105K080AC','445-7414-1-ND','363,656 (24 Oct 2026)',0.24,DK+'tdk/C1608X7R1V105K080AC/2732849',('CL10B105KB8NQNC','C5199872','2,353,250 (2 Nov 2026)',0.01,LC+'Multilayer-Ceramic-Capacitors-MLCC-SMD-SMT_Samsung-Electro-Mechanics-CL10B105KB8NQNC_C5199872.html','Samsung, 50 V'),'Schematic part (automotive version) is out of stock until about February 2027; same value, voltage and size.'),
('C0402C103K1RACAUTO','Ceramic capacitor, 10 nF 100 V X7R 0402','C0402C103K1RACAUTO','399-C0402C103K1RACAUTOCT-ND','82,081',0.29,DK+'kemet/C0402C103K1RACAUTO/19200876',('CC0402KRX7R0BB103','C527014','60,800 (1 Oct 2026)',0.0096,LC+'C527014.html','Yageo; minimum order 50'),''),
('SMBJ85A','TVS diode, 85 V, SMB','SMBJ85A','SMBJ85ABCT-ND','11,836',None,DK+'bourns-inc/SMBJ85A/2254570',('SMBJ85A-13-F','C135108','325',0.1038,LC+'TVS_DIODES_SMBJ85A-13-F_SMBJ85A-13-F_C135108.html','Diodes Inc., same 137 V clamp'),'DigiKey price not readable; expect under $1.'),
('RSX051VYM30FHTR','Schottky diode, 30 V 0.5 A, TUMD2M','RSX051VYM30FHTR','RSX051VYM30FHCT-ND','10,109',0.39,DK+'rohm-semiconductor/RSX051VYM30FHTR/8028513',('RSX051VYM30FHTR','C3760000','Out of stock',0.1102,LC+'schottky-diodes_rohm-semicon-rsx051vym30fhtr_C3760000.html','Same part'),''),
('TR/3216LV1.5-R','Fuse, 1.5 A 125 V, 1206','TR/3216LV1.5-R','283-5282-1-ND','2,829',1.51,DK+'eaton-electronics-division/TR-3216LV1-5-R/1645710',None,'Must be rated above 84 V DC. LCSC C3164336 is only rated 63 V DC, so do not use it.'),
('RCS080533R0FKEA','Gate-on resistor, 33 Ohm 1% 0.75 W, 0805','RCS080533R0FKEA','541-10531-1-ND','62,253',0.20,DK+'vishay-dale/RCS080533R0FKEA/5869108',('ERJP06F33R0V','C441971','Not checked',None,LC+'C441971.html','Panasonic pulse-withstanding type; check stock'),'Was 10 Ohm on R11.'),
('RCS080510R0FKEA','Gate-off resistor, 10 Ohm 1% 0.75 W, 0805','RCS080510R0FKEA','541-2829-1-ND','883',0.18,DK+'vishay-dale/RCS080510R0FKEA/5866975',('CRCW080510R0FKEAHP','C844598','117,520 (24 Oct 2026)',0.0185,LC+'chip-resistor-surface-mount_vishay-intertech-crcw080510r0fkeahp_C844598.html','Vishay 0.5 W type'),'Was 2.2 Ohm on R11.'),
('TNPW080566K5BEEA','Phase sense resistor, 66.5 kOhm 0.1%, 0805','TNPW080566K5BEEA','541-3814-1-ND','0; restock due 19 Jan 2027',0.41,DK+'vishay-dale/TNPW080566K5BEEA/1607490',None,'Backorder. Stopgap: Yageo RC0805FR-0766K5L, 311-66.5KCRCT-ND, 1%, in stock; phase voltage readings would be less exact.'),
('TNPW040210K0BEED','Resistor, 10 kOhm 0.1%, 0402','TNPW040210K0BEED','TNP10.0KDACT-ND','1,682,899',0.219,DK+'vishay-dale/TNPW040210K0BEED/1606424',('TNPW040210K0BEED','C844452','54,300 (2 Oct 2026)',0.0747,LC+'chip-resistor-surface-mount_vishay-tnpw040210k0beed_C844452.html','Same part; sold in tens'),''),
('TNPW04022K00BEED','Phase sense resistor, lower half, 2 kOhm 0.1%, 0402','TNPW04022K00BEED','TNP2.00KDACT-ND','142,561',0.26,DK+'vishay-dale/TNPW04022K00BEED/1606342',('TNPW04022K00BETD','C1720041','Not shown on the page (22 Oct 2026)',None,'https://jlcpcb.com/partdetail/VishayIntertech-TNPW04022K00BETD/C1720041','Vishay, same value, tolerance and size'),'Corrected 28 Dec 2026: R180, R181 and R182 were wrongly listed as 10 kOhm. Must be 2 kOhm.'),
('NCU18XH103D6SRB','Temperature sensor, 10 kOhm NTC, 0603','NCU18XH103D6SRB','490-18148-1-ND','30,433 (24 Oct 2026)',0.44,DK+'murata-electronics/NCU18XH103D6SRB/9686713',('NCP18XH103F03RB','C13564','596,500 (26 Dec 2026)',0.0202,LC+'C13564.html','Murata, same curve (B 3380), looser tolerance'),''),
('35221R5JT','Spike-damping resistor, 1.5 Ohm 5% 3 W, 2512','35221R5JT','A121179CT-ND','80,565',1.02,DK+'te-connectivity-passive-product/35221R5JT/5245030',None,'One per phase. Do not swap for a wirewound part. No LCSC part found.'),
('C1206X472JBGACTU','Spike-damping capacitor, 4.7 nF 630 V C0G, 1206','C1206X472JBGACTU','399-12257-1-ND','1,523',1.27,DK+'kemet/C1206X472JBGACTU/5414844',None,'One per phase. Any substitute must be C0G and rated 200 V or more. LCSC C106077 is X7R and had only 6 in stock, so not suggested.'),
('SQW-110-01-L-D-VS','20 pin socket, 2 mm (signal connector)','SQW-110-01-L-D-VS','','Not listed',None,'https://www.samtec.com/partnumber/sqw-110-01-l-d-vs-a?vendor=digikey',None,'Order from Samtec. DigiKey lists the -A version (SAM8862-ND, $3.09, 340 in stock), but it has alignment pins and the board has no holes for them.'),
('SQW-103-01-L-D-VS','6 pin socket, 2 mm (supply connector)','SQW-103-01-L-D-VS','','No listing found',None,'https://www.samtec.com/products/sqw-103-01-l-d-vs',None,'Order from Samtec, list price $2.08 on 2 Oct 2026. Samtec says it is for existing customers only, so ask them first.'),
]
assert {r[0] for r in R}==set(B),(set(B)^{r[0] for r in R})
D='/mnt/project-files/Shrimp-12FET-R12/Parts list/'
wb=Workbook();w=wb.active;w.title='Parts list'
hf=PatternFill('solid',fgColor='1F3A5F');W=Font(name='Arial',size=10,bold=True,color='FFFFFF');N=Font(name='Arial',size=10);Lk=Font(name='Arial',size=10,color='0563C1',underline='single');wr=Alignment(wrap_text=True,vertical='top')
w['A1']='BBSHD power board R12, parts list';w['A1'].font=Font(name='Arial',size=14,bold=True)
w['A2']='Boards to build';w['C2']=1;w['A2'].font=Font(name='Arial',size=10,bold=True);w['C2'].font=Font(name='Arial',size=10,bold=True,color='0000FF');w['C2'].fill=PatternFill('solid',fgColor='FFF2CC')
w['D2']='Change the yellow cell. Prices are USD per piece, read 28 and 29 Dec 2026 unless a date is shown, at the price break for one board (LCSC: lowest listed price, may need volume).'
w['D2'].font=N
H=['#','Per board','Needed','Part','Reference','Schematic part number','DigiKey: part to order','DigiKey number','DigiKey stock','DigiKey price','DigiKey cost','LCSC: part','LCSC number','LCSC stock','LCSC price from','LCSC note','Notes']
for i,h in enumerate(H,1):
    c=w.cell(4,i,h);c.font=W;c.fill=hf;c.alignment=Alignment(wrap_text=True,vertical='center')
sub=PatternFill('solid',fgColor='FCE4D6')
for k,r in enumerate(R):
    n=5+k;q=sorted(B[r[0]],key=nk);l=r[7] or ('','','No suitable part found',None,None,'')
    v=[k+1,len(q),f'=B{n}*$C$2',r[1],', '.join(q),r[0],r[2],r[3],r[4],r[5],f'=IF(J{n}="","",C{n}*J{n})',l[0],l[1],l[2],l[3],l[5],r[8]]
    for i,x in enumerate(v,1):c=w.cell(n,i,x if x!='' else None);c.font=N;c.alignment=wr
    for i,u in((7,r[6]),(13,l[4])):
        if u and w.cell(n,i).value:w.cell(n,i).hyperlink=u;w.cell(n,i).font=Lk
    if r[2]!=r[0]:w.cell(n,7).fill=sub
    if l[0] and l[0]!=r[0]:w.cell(n,12).fill=sub
    w.cell(n,10).number_format=w.cell(n,11).number_format='$0.00';w.cell(n,15).number_format='$0.0000'
e=5+len(R);w.cell(e,4,'Total, priced DigiKey lines only').font=Font(name='Arial',size=10,bold=True);c=w.cell(e,11,f'=SUM(K5:K{e-1})');c.font=Font(name='Arial',size=10,bold=True);c.number_format='$0.00'
w.cell(e,2,f'=SUM(B5:B{e-1})').font=N
w.cell(e+1,4,'Orange = a substitute for the schematic part. Wires, M2 screws and the bare board are not included.').font=N
for i,x in enumerate([4,8,8,34,34,25,25,29,18,10,10,24,12,20,10,28,60],1):w.column_dimensions[L(i)].width=x
w.freeze_panes='E5';w.page_setup.orientation='landscape';w.page_setup.fitToWidth=1;w.page_setup.fitToHeight=0;w.sheet_properties.pageSetUpPr.fitToPage=True
wb.save(D+'BBSHD-Power-R12 parts list.xlsx')
with open(D+'DigiKey upload, one board.csv','w',newline='') as f:
    c=csv.writer(f);c.writerow(['Quantity','DigiKey Part Number','Manufacturer Part Number','Customer Reference'])
    for r in R:
        if r[3] or r[0].startswith('EKYC'):q=sorted(B[r[0]],key=nk);c.writerow([len(q),r[3],r[2],' '.join(q)])
with open(D+'LCSC upload, one board.csv','w',newline='') as f:
    c=csv.writer(f);c.writerow(['Quantity','LCSC Part Number','Manufacturer Part Number','Customer Reference','Check'])
    for r in R:
        if r[7]:q=sorted(B[r[0]],key=nk);c.writerow([len(q),r[7][1],r[7][0],' '.join(q),r[7][2]])
print(len(R),sum(len(v) for v in B.values()),round(sum(len(B[r[0]])*r[5] for r in R if r[5]),2),'no price',[r[0] for r in R if not r[5]])
