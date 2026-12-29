import json,csv,math,zipfile,glob,os,shutil
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
O='/mnt/project-files/Shrimp-12FET-R12/JLCPCB order files, not cleared/';W='/tmp/kc/root/work/jlc/'
P={d['ref']:d for d in json.load(open(W+'parts.json'))}
S='JLCPCB stock';G='Global sourcing or send in';H='Solder by hand'
dk='https://www.digikey.com/en/products/detail/';jp='https://jlcpcb.com/partdetail/';lc='https://www.lcsc.com/product-detail/'
# schematic value match by refs: refs, description, footprint text, part, C no, status, seen stock, url, note
T=[
(['Q%d'%i for i in range(1,13)],'MOSFET 135 V, top-cooled','PG-HDSOP-16','IPTC020N13NM6ATMA1','C9900174069',G,'Not shown on the page',jp+'48220058-IPTC020N13NM6ATMA1/C9900174069','Listed by JLCPCB, but the page shows no stock. Ask for a price in Global Sourcing. Otherwise send in from Newark, 08AM2270 (335 in stock, sold in fives). Never accept C52742238, a VBsemi copy.'),
('C20 C21 C22 C24 C27 C28 C30 C31 C37 C38 C39 C40 C65 C66 C67 C68 C69 C70 C117 C118 C201 C202 C203 C204'.split(),'Ceramic 4.7 uF 100 V X7R','1210','12101C475K4T2A','C2325876',S,'1,976 (13 Nov 2026)',lc.replace('detail','image')+'C2325876.html','Same part as the schematic.'),
(['R119','R121','R123'],'Shunt 0.25 mOhm 1% 4 W','2725','CSS2725FTL250','',G,'No LCSC listing found',dk+'stackpole-electronics-inc/CSS2725FTL250/1923223','DigiKey had 57. Do not accept another brand until its pads are compared.'),
(['IC103','IC104','IC105'],'Half-bridge gate driver','VSON-8 4x4 mm','UCC27211ADRMR','C1848363',S,'8,131 (14 Dec 2026)',lc+'gate-drivers_texas-instruments-ucc27211adrmr_C1848363.html',''),
(['C127','C128','C129'],'Ceramic 4.7 uF 50 V X7R','0805','GRM21BZ71H475KE15L','C437557',S,'71,465 (27 Nov 2026)',lc+'C437557.html',''),
(['C135','C136','C137'],'Ceramic 1 uF 50 V X7R','0603','CL10B105KB8NQNC','C5199872',S,'2,353,250 (2 Nov 2026)',lc+'Multilayer-Ceramic-Capacitors-MLCC-SMD-SMT_Samsung-Electro-Mechanics-CL10B105KB8NQNC_C5199872.html','Schematic part is 35 V; this one is 50 V.'),
(['C%d'%i for i in range(141,147)],'Ceramic 10 nF 100 V X7R','0402','CC0402KRX7R0BB103','C527014',S,'60,800 (1 Oct 2026)',lc+'C527014.html',''),
(['D110'],'TVS diode 85 V','SMB (DO-214AA)','SMBJ85A-13-F','C135108',S,'325',lc+'TVS_DIODES_SMBJ85A-13-F_SMBJ85A-13-F_C135108.html','One direction only. Never a CA version.'),
(['D%d'%i for i in range(120,126)],'Schottky 30 V 0.5 A','TUMD2M','RSX051VYM30FHTR','C3760000',G,'Out of stock',lc+'schottky-diodes_rohm-semicon-rsx051vym30fhtr_C3760000.html','DigiKey had 10,109.'),
(['F101'],'Fuse 1.5 A 125 V','1206','TR/3216LV1.5-R','',G,'Not usable',dk+'eaton-electronics-division/TR-3216LV1-5-R/1645710','LCSC C3164336 is listed at 63 V DC, below the 84 V battery, so its number is left out. Use the DigiKey part, 283-5282-1-ND.'),
(['R%d'%i for i in range(129,135)],'Gate-on 33 Ohm 1% 0.5 W','0805','ERJP06F33R0V','C441971',S,'18,300 (19 Oct 2026)',lc+'C441971.html','Pulse type. 0.5 W instead of 0.75 W.'),
(['R%d'%i for i in range(136,142)],'Gate-off 10 Ohm 1% 0.5 W','0805','CRCW080510R0FKEAHP','C844598',S,'117,520 (24 Oct 2026)',lc+'chip-resistor-surface-mount_vishay-intertech-crcw080510r0fkeahp_C844598.html','0.5 W instead of 0.75 W.'),
(['R126','R127','R128'],'66.5 kOhm 0.1% 0.26 W','0805','TNPW080566K5BEEA','',G,'No LCSC listing found','https://www.digikey.com/en/products/detail/vishay-dale/TNPW080566K5BEEA/1607490','Mouser 71-TNPW080566K5BEEA had 4,035. LCSC C2849312 is only 0.13 W, too close to the 0.1 W it can see, and is out of stock.'),
('R118 R183 R184 R185 R186 R187 R188 R189 R190 R191 R192 R193'.split(),'10 kOhm 1%','0402','0402WGF1002TCE','C25744',S,'12,498,900 (22 Nov 2026)',lc+'Chip-Resistor-Surface-Mount_Uniroyal-Elec-0402WGF1002TCE_C25744.html',''),
(['R180','R181','R182'],'2 kOhm 0.1%','0402','RT0402BRD072KL','C852711',S,'471,300 (12 Nov 2026)','https://lcsc.com/product-detail/Chip-Resistor-Surface-Mount_YAGEO-RT0402BRD072KL_C852711.html','Same value and tolerance as the schematic part, Yageo. Keep 0.1%.'),
(['TH101'],'NTC 10 kOhm B3380','0603','NCP18XH103F03RB','C13564',S,'596,500 (26 Dec 2026)',lc+'C13564.html','1% instead of 0.5%.'),
(['R201','R202','R203'],'1.5 Ohm 5% 3 W','2512','35221R5JT','',G,'No LCSC listing found',dk+'te-connectivity-passive-product/35221R5JT/5245030','DigiKey had 80,565. No wirewound part.'),
(['C211','C212','C213'],'Ceramic 4.7 nF 630 V C0G','1206','GRM31C5C2J472JWA3L','C3872563',S,'415 (28 Oct 2026)',lc+'C3872563.html','Murata, same value, voltage and C0G type.'),
]
HAND=[(['C26','C29','C207','C208','C209','C210'],'Large capacitor 220 uF 100 V','100ZLJ220M12.5X25','Leads are bent and laid by hand. Hold until the recess measurement.'),
(['JM'],'20 pin socket, 2 mm','SQW-110-01-L-D-VS','The one LCSC version seen (C20908651) is out of stock. Can be sent in instead.'),
(['JP'],'6 pin socket, 2 mm','SQW-103-01-L-D-VS','Order from Samtec. 1.6 mm from the panel edge, under JLCPCB\'s 2.5 mm rule, so solder it by hand.'),
(['H8','H9','H10','H11','H12'],'Phase and battery wire pads','8 AWG wire','Solder these before the large capacitors.')]
CORR={**{f'Q{i}':270 for i in range(1,13)},'IC103':270,'IC104':270,'IC105':270,**{f'D{i}':90 for i in range(120,126)}}
refs=[r for t in T for r in t[0]];hand=[r for h in HAND for r in h[0] if r[0]!='H']
assert len(refs)==len(set(refs)) and set(refs)|set(hand)==set(P),(set(P)^(set(refs)|set(hand)))
key=lambda r:(''.join(c for c in r if c.isalpha()),int(''.join(c for c in r if c.isdigit()) or 0))
rows=[]
for r in sorted(refs,key=key):
    d=P[r];v=d['rot'] if d['side']=='Top' else 180-d['rot'];R=round((v+CORR.get(r,0))%360,2);rows.append([r,round(d['x'],4),round(d['y'],4),d['side'],R])
# check: rebuild pin 1 from the finished file, JLCPCB zero position (IC and SOP: pin 1 lower left; diode: cathode left)
Z={'IC':(-1.2,-1.9),'Q':(4.2,-6.75),'D12':(-.65,0),'D110':(-2.15,0)}   # Q entry is the gate, pin 8
worst=0
for r,x,y,s,R in rows:
    k=next((k for k in Z if r.startswith(k)),None)
    if not k:continue
    u,v=Z[k];t=math.radians(R);dx,dy=u*math.cos(t)-v*math.sin(t),u*math.sin(t)+v*math.cos(t)
    if s=='Bottom':dx=-dx
    e=math.hypot(x+dx-P[r]['p1'][0],y+dy-P[r]['p1'][1]);worst=max(worst,e)
    assert e<.1,(r,e,x+dx,y+dy,P[r]['p1'])
print('pin 1 rebuilt from placement file, worst error mm',round(worst,3))
with open(O+'BBSHD-Power-R12 JLCPCB placement.csv','w',newline='') as f:
    c=csv.writer(f);c.writerow(['Designator','Mid X','Mid Y','Layer','Rotation']);c.writerows([[a,f'{b}mm',f'{q}mm',s,R] for a,b,q,s,R in rows])
with open(O+'BBSHD-Power-R12 JLCPCB parts list.csv','w',newline='') as f:
    c=csv.writer(f);c.writerow(['Comment','Designator','Footprint','JLCPCB Part #'])
    for t in T:c.writerow([t[3],','.join(t[0]),t[2],t[4]])
wb=Workbook();w=wb.active;w.title='Who supplies what';A=lambda **k:Font(name='Arial',size=10,**k);wr=Alignment(wrap_text=True,vertical='top')
w['A1']='BBSHD power board R12 at JLCPCB: who supplies and solders each part';w['A1'].font=Font(name='Arial',size=14,bold=True)
w['A2']='Not cleared to order. Stock was read from public pages on the dates shown and must be checked again. JLCPCB needs a few spare small parts per type.';w['A2'].font=A()
for i,h in enumerate(['Supply','Per board','Part','Reference','Order part','JLCPCB number','Stock seen','Note'],1):
    c=w.cell(4,i,h);c.font=A(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='1F3A5F')
col={S:'E2EFDA',G:'FCE4D6',H:'DDEBF7'};n=5
allr=[(t[5],len(t[0]),t[1],', '.join(t[0]),t[3],t[4],t[6],t[8],t[7]) for t in T]+[(H,len(h[0]),h[1],', '.join(h[0]),h[2],'','',h[3],'') for h in HAND]
allr.sort(key=lambda z:[G,S,H].index(z[0]))
for z in allr:
    for i,v in enumerate(z[:8],1):c=w.cell(n,i,v or None);c.font=A();c.alignment=wr
    w.cell(n,1).fill=PatternFill('solid',fgColor=col[z[0]])
    if z[8]:w.cell(n,5).hyperlink=z[8];w.cell(n,5).font=A(color='0563C1',underline='single')
    n+=1
for i,x in enumerate([26,10,30,40,26,16,24,70],1):w.column_dimensions['ABCDEFGH'[i-1]].width=x
w.freeze_panes='A5';w.page_setup.orientation='landscape';w.page_setup.fitToWidth=1;w.page_setup.fitToHeight=0;w.sheet_properties.pageSetUpPr.fitToPage=True
wb.save(O+'BBSHD-Power-R12 who supplies what.xlsx')
from collections import Counter
print(Counter(z[0] for z in allr),Counter({k:sum(z[1] for z in allr if z[0]==k) for k in col}),len(T),'types placed',len(rows),'parts placed')
