import sys;sys.path.insert(0,'/tmp/w13/s14');from cu import *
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
('CL21B103KBANNNC','Ceramic capacitor, 10 nF 50 V X7R 0805','CL21B103KBANNNC','','',None,'',None,''),
('0603WAF1002T5E','Resistor, 10 kOhm 1%, 0603','0603WAF1002T5E','','',None,'',None,''),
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

D='/mnt/project-files/Shrimp-12FET-R14/Parts list/'
RD={r[0]:r for r in R}
MS='https://www.mouser.com/en/c/passive-components/resistors/film-resistors/?case+code+-+in=0805&resistance=66.5+kOhms'
# schematic part -> supplier, order part, supplier no, stock, price, url, order multiple, alternate, alternate url, notes
N={
'IPTC020N13NM6':('Newark','IPTC020N13NM6ATMA1','08AM2270','335',7.31,'https://www.newark.com/infineon/iptc020n13nm6atma1/mosfet-n-channel-135v-297a-hdsop/dp/08AM2270',5,'IPTC017N12NM6ATMA1 (120 V), same package. DigiKey 448-IPTC017N12NM6ATMA1CT-ND, $5.86 at 10. Fallback only, thin voltage margin.','https://www.digikey.com/en/products/detail/infineon-technologies/IPTC017N12NM6ATMA1/17840351','Sold in fives, so 15 gives 3 spares. $7.31 each is the price at 15. Stock is thin elsewhere: buy these first. LCSC C52742238 is a VBsemi copy, do not use it.'),
'EKYC101ELL331MK25S':('DigiKey','100ZLJ220M12.5X25','1189-1040-ND','80,449',2.01,'https://www.digikey.com/en/products/detail/rubycon/100ZLJ220M12-5X25/1189-1040-ND/3133967',1,'Chemi-Con EKYC101ELL331MK25S, 330 uF: preferred if it comes back in stock (22 week lead time). Do not mix the two.','https://www.trustedparts.com/en/part/chemi-con/EKYC101ELL331MK25S','Rubycon 220 uF 100 V, 12.5 x 25 mm, 5 mm lead spacing. Replaces the Chemi-Con in the schematic. Runs hotter on long climbs: ripple rating about 13.3 A for six, against 16.9 A. Bend both leads 4 to 5 mm toward the outer edge. Check first that 25 mm capacitors fit the motor recess.'),
'UCC27211DRMR':('LCSC','UCC27211ADRMR','C1848363','8,131 (14 Dec 2026)',1.0058,'https://www.lcsc.com/product-detail/gate-drivers_texas-instruments-ucc27211adrmr_C1848363.html',1,'Same part at DigiKey: 296-UCC27211ADRMRCT-ND, 835 in stock, $2.59','https://www.digikey.com/en/products/detail/texas-instruments/ucc27211adrmr/6572575','LCSC price is its lowest and may need volume. A version of the schematic part, same pin order.'),
'TNPW080566K5BEEA':('Mouser','TNPW080566K5BEEA','71-TNPW080566K5BEEA','4,035',0.50,MS,1,'Susumu RG2012P-6652-B-T5, Mouser 754-RG2012P-6652-BT5, 5,892 in stock, $0.12. Series is listed at 150 V, but only 0.125 W.',MS,'Same part as the schematic, no need to wait for January. Kept over the cheaper Susumu: at 84 V this resistor can reach 0.1 W, which is close to the Susumu limit on a hot board. This one is rated 0.26 W.'),
'CL21B103KBANNNC':('LCSC','CL21B103KBANNNC','C1710','Check the page',None,'https://www.lcsc.com/product-detail/C1710.html',100,'Any 10 nF 50 V X7R 0805','','Between gate and source, on the component side. Order of 100 assumed as the minimum.'),
'0603WAF1002T5E':('LCSC','0603WAF1002T5E','C25804','Check the page',None,'https://www.lcsc.com/product-detail/Chip-Resistor-Surface-Mount_UNI-ROYAL-Uniroyal-Elec-0603WAF1002T5E_C25804.html',100,'Any 10 kOhm 1% 0603','','Holds each gate off, on the component side. Order of 100 assumed as the minimum.'),
'TNPW040210K0BEED':('LCSC','0402WGF1002TCE','C25744','12,498,900 (22 Nov 2026)',0.01,'https://www.lcsc.com/product-detail/Chip-Resistor-Surface-Mount_Uniroyal-Elec-0402WGF1002TCE_C25744.html',100,'Vishay TNPW040210K0BEED, 0.1%, DigiKey TNP10.0KDACT-ND, $0.22','https://www.digikey.com/en/products/detail/vishay-dale/TNPW040210K0BEED/1606424','Ordinary 1% part is fine here: these only hold gates and inputs off. $0.01 is a safe guess, the page says from $0.0006. Order of 100 assumed as the minimum.'),
}
rows=[]
for r in R:
    q=sorted(B[r[0]],key=nk)
    if r[0] in N:x=N[r[0]]
    else:
        sup='Samtec' if r[0].startswith('SQW') else 'DigiKey';l=r[7]
        x=(sup,r[2],r[3],r[4],r[5],r[6],1,(f'LCSC {l[1]}, {l[0]}: {l[5]}. {l[2] if "stock" in l[2].lower() or "Not" in l[2] else l[2]+" in stock"}.' if l else ''),(l[4] if l else ''),r[8])
        if r[0]=='12101C475K4T2A' :x=x[:7]+('','')+('Cheaper Holy Stone and Samsung parts exist but were left out: their capacitance at 84 V is not checked.',)
        if r[0]=='CSS2725FTL250':x=x[:7]+('','')+('Only 57 at DigiKey, 27 week factory lead time. The RALEC part at LCSC was left out until its pad drawing is compared.',)
        if r[0]=='TNPW04022K00BEED':x=x[:9]+('Keep 0.1%: these set the phase voltage readings.',)
    rows.append((r[0],r[1],q,x))
rows=[(a,('Bulk capacitor, 220 uF 100 V, 12.5 x 25 mm' if a.startswith('EKYC') else 'Resistor, 10 kOhm 1%, 0402' if a=='TNPW040210K0BEED' else b),q,x) for a,b,q,x in rows]
wb=Workbook();w=wb.active;w.title='Parts list';A=lambda **k:Font(name='Arial',size=10,**k)
hf=PatternFill('solid',fgColor='1F3A5F');wr=Alignment(wrap_text=True,vertical='top');sub=PatternFill('solid',fgColor='FCE4D6')
w['A1']='BBSHD power board R14, parts list';w['A1'].font=Font(name='Arial',size=14,bold=True)
w['A2']='Boards to build';w['A2'].font=A(bold=True);w['C2']=1;w['C2'].font=A(bold=True,color='0000FF');w['C2'].fill=PatternFill('solid',fgColor='FFF2CC')
w['D2']='Change the yellow cell. Updated 30 Dec 2026 for R14. Prices are USD, read 28 and 29 Dec 2026 unless a date is shown. Shipping is not included.';w['D2'].font=A()
H=['#','Per board','Needed','Order quantity','Part','Reference','Schematic part number','Buy from','Part to order','Supplier number','Stock','Unit price','Cost','Alternate','Notes']
for i,h in enumerate(H,1):c=w.cell(4,i,h);c.font=A(bold=True,color='FFFFFF');c.fill=hf;c.alignment=Alignment(wrap_text=True,vertical='center')
for k,(sc,what,q,x) in enumerate(rows):
    n=5+k;m=x[6]
    v=[k+1,len(q),f'=B{n}*$C$2',f'=CEILING(C{n},{m})' if m>1 else f'=C{n}',what,', '.join(q),sc,x[0],x[1],x[2],x[3],x[4],f'=IF(L{n}="","",D{n}*L{n})',x[7],x[9]]
    for i,z in enumerate(v,1):c=w.cell(n,i,z if z!='' else None);c.font=A();c.alignment=wr
    for i,u in((9,x[5]),(14,x[8])):
        if u and w.cell(n,i).value:w.cell(n,i).hyperlink=u;w.cell(n,i).font=A(color='0563C1',underline='single')
    if x[1]!=sc:w.cell(n,9).fill=sub
    w.cell(n,12).number_format=w.cell(n,13).number_format='$0.00'
e=5+len(rows)
for i,sp in enumerate(('Newark','DigiKey','LCSC','Mouser')):
    w.cell(e+i,5,sp+', priced lines').font=A();c=w.cell(e+i,13,f'=SUMIF(H5:H{e-1},"{sp}",M5:M{e-1})');c.number_format='$0.00';c.font=A()
w.cell(e+4,5,'Total of priced lines').font=A(bold=True);c=w.cell(e+4,13,f'=SUM(M{e}:M{e+3})');c.number_format='$0.00';c.font=A(bold=True);w.cell(e+4,2,f'=SUM(B5:B{e-1})').font=A()
w.cell(e+5,5,'Orange = differs from the schematic part number. No price: surge diode, both Samtec sockets, and the 0805 and 0603 parts that are new on R14 (a few cents). Wires, M2 screws and the bare board are not included.').font=A()
for i,z in enumerate([4,8,8,9,32,32,24,10,24,26,18,9,10,44,60],1):w.column_dimensions[L(i)].width=z
w.freeze_panes='F5';w.page_setup.orientation='landscape';w.page_setup.fitToWidth=1;w.page_setup.fitToHeight=0;w.sheet_properties.pageSetUpPr.fitToPage=True
wb.save(D+'BBSHD-Power-R14 parts list.xlsx')
import math
seen=[]
for sp in('DigiKey','LCSC','Mouser','Newark'):
    with open(D+sp+' upload, one board.csv','w',newline='') as f:
        c=csv.writer(f);c.writerow(['Quantity',sp+' Part Number','Manufacturer Part Number','Customer Reference'])
        for sc,what,q,x in rows:
            if x[0]==sp:assert x[2],sc;c.writerow([math.ceil(len(q)/x[6])*x[6],x[2],x[1],' '.join(q)]);seen+=q
print(sorted(set(sum(B.values(),[]))-set(seen)),len(seen))
