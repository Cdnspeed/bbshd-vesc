import json,csv,math,zipfile,glob,os,shutil
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
O='/mnt/project-files/Shrimp-12FET-R14/JLCPCB order files, not cleared/';W='/tmp/kc/root/work/jlc14/'
P={d['ref']:d for d in json.load(open(W+'parts.json'))}
S='JLCPCB stock';G='Global sourcing or send in';H='Solder by hand'
dk='https://www.digikey.com/en/products/detail/';jp='https://jlcpcb.com/partdetail/';lc='https://www.lcsc.com/product-detail/'
# schematic value match by refs: refs, description, footprint text, part, C no, status, seen stock, url, note
B_='Basic';E_='Extended';M='Solder yourself, MOSFET side';H='Solder yourself, component side'
# refs, part, package, MPN, C no, library, C$ on the owner's 30 Dec quote for 5 boards, reason it stays Extended / note, link
T=[
('C20 C21 C22 C24 C27 C28 C30 C31 C37 C38 C39 C40 C65 C66 C67 C68 C69 C70 C117 C118 C201 C202 C203 C204'.split(),'Ceramic 4.7 uF 100 V X7R','1210','12101C475K4T2A','C2325876',E_,127.0736,'Must be 100 V at 84 V. No Basic part of this value and rating was found.',lc+'C2325876.html'),
(['C127','C128','C129'],'Ceramic 4.7 uF 50 V X7R','0805','GRM21BZ71H475KE15L','C437557',E_,2.9486,'Basic C1779 is X5R and 25 V, limited to 85 C. This sits beside the hot MOSFETs and needs X7R.',lc+'C437557.html'),
(['C135','C136','C137'],'Ceramic 1 uF 50 V X7R','0603','CL10B105KB8NQNC','C5199872',E_,0.6174,'Boot capacitor. Basic C15849 is X5R: hot and at 12 V it could fall below the 0.5 uF needed.',lc+'C5199872.html'),
(['C211','C212','C213'],'Ceramic 4.7 nF 630 V C0G','1206','GRM31C5C2J472JWA3L','C3872563',E_,3.4991,'Must be C0G and 200 V or more. No Basic part found.',lc+'C3872563.html'),
(['D110'],'TVS diode 85 V','SMB (DO-214AA)','SMBJ85A-13-F','C135108',E_,1.3533,'No Basic 85 V clamp found.',lc+'C135108.html'),
(['D%d'%i for i in range(120,126)],'Schottky 40 V 1 A','SOD-323','1N5819WS','C191023',B_,None,'Replaces RSX051VYM30FHTR, which is 29 short. Leads land on both pads; the solder paste on the larger pad was made smaller for it.',lc+'C191023.html'),
(['IC103','IC104','IC105'],'Half-bridge gate driver','VSON-8 4x4 mm','UCC27211ADRMR','C1848363',E_,29.6844,'No Basic 120 V half-bridge driver fits this footprint.',lc+'C1848363.html'),
(['R119','R121','R123'],'Shunt 0.25 mOhm 1% 4 W','2725','CSS2725FTL250','C346493',E_,20.1902,'Current measurement. No Basic part found.',jp+'C346493'),
(['R126','R127','R128'],'66.5 kOhm 0.1%','0805','TNPW080566K5BEEA','C2088938',E_,12.1780,'Can reach 0.1 W and must hold the battery voltage. Basic 0805 parts are 0.125 W, too close.',jp+'C2088938'),
(['R%d'%i for i in range(129,135)],'Gate-on 33 Ohm 1% 0.5 W, pulse type','0805','ERJP06F33R0V','C441971',E_,1.1687,'Pulse rated, 0.25 W or more. 33 Ohm C17634 is only 0.125 W. If it fails, a MOSFET can fail with it.',lc+'C441971.html'),
(['R%d'%i for i in range(136,142)],'Gate-off 10 Ohm 1% 0.5 W','0805','CRCW080510R0FKEAHP','C844598',E_,1.7457,'Same reason. 10 Ohm C17415 is only 0.125 W.',lc+'C844598.html'),
(['R180','R181','R182'],'2 kOhm 1%','0402','0402WGF2001TCE','C4109',B_,None,'Replaces the 0.1% part. Phase voltage readings can differ by about 1% between phases. Current readings are not affected.',lc+'C4109.html'),
(['C%d'%i for i in range(141,147)],'Ceramic 10 nF 50 V X7R','0805','CL21B103KBANNNC','C1710',B_,None,'Gate to source, right at each MOSFET gate. Was 0402 on the MOSFET side.',jp+'C1710'),
(['R118','R183','R184','R185','R186','R187'],'10 kOhm 1%','0603','0603WAF1002T5E','C25804',B_,None,'Holds each gate off. Was 0402 on the MOSFET side.',jp+'C25804'),
(['R%d'%i for i in range(188,194)],'10 kOhm 1%','0402','0402WGF1002TCE','C25744',B_,0.0582,'Already Basic.',lc+'C25744.html'),
(['R201','R202','R203'],'1.5 Ohm 5% 3 W','2512','35221R5JT','C4268786',E_,18.7771,'Spike damping, 3 W, not wirewound. No Basic part found.',jp+'C4268786'),
(['TH101'],'NTC 10 kOhm B3380','0603','NCP18XH103F03RB','C13564',E_,0.4259,'The firmware expects this temperature curve. No Basic match found.',lc+'C13564.html'),
]
HAND=[(M,['Q%d'%i for i in range(1,13)],'MOSFET 135 V, top-cooled','IPTC020N13NM6ATMA1','Newark 08AM2270, sold in fives. Not the VBsemi copy (LCSC C52742238).'),
(H,['F101'],'Fuse 1.5 A 125 V, 1206','TR/3216LV1.5-R','DigiKey 283-5282-1-ND, about $1.51. JLCPCB has none; its sourcing service adds a $20 inspection fee for fuses. The other 1206 fuses found are 63 V DC or less, too low for 84 V.'),
(H,['JM'],'20 pin socket, 2 mm','SQW-110-01-L-D-VS','Samtec.'),
(H,['JP'],'6 pin socket, 2 mm','SQW-103-01-L-D-VS','Samtec.'),
(H,['C26','C29','C207','C208','C209','C210'],'Large capacitor 220 uF 100 V','100ZLJ220M12.5X25','DigiKey 1189-1040-ND. Hold until the recess measurement.')]
CORR={**{f'Q{i}':270 for i in range(1,13)},'IC103':270,'IC104':270,'IC105':270,**{f'D{i}':90 for i in range(120,126)}}
refs=[r for t in T for r in t[0]];hand=[r for h in HAND for r in h[1]]
assert len(refs)==len(set(refs)) and set(refs)|set(hand)==set(P),(set(P)^(set(refs)|set(hand)))
key=lambda r:(''.join(c for c in r if c.isalpha()),int(''.join(c for c in r if c.isdigit()) or 0))
assert all(P[r]['side']=='Bottom' for r in refs),'JLCPCB places the component side only'
assert {r for r in P if P[r]['side']=='Top'}=={r for h in HAND if h[0]==M for r in h[1]}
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
with open(O+'BBSHD-Power-R14 JLCPCB placement.csv','w',newline='') as f:
    c=csv.writer(f);c.writerow(['Designator','Mid X','Mid Y','Layer','Rotation']);c.writerows([[a,f'{b}mm',f'{q}mm',s,R] for a,b,q,s,R in rows])
with open(O+'BBSHD-Power-R14 JLCPCB parts list.csv','w',newline='') as f:
    c=csv.writer(f);c.writerow(['Comment','Designator','Footprint','JLCPCB Part #'])
    for t in T:c.writerow([t[3],','.join(t[0]),t[2],t[4]])
wb=Workbook();w=wb.active;w.title='JLCPCB places these';A=lambda **k:Font(name='Arial',size=10,**k);wr=Alignment(wrap_text=True,vertical='top')
def head(w,t,sub,H,W):
    w['A1']=t;w['A1'].font=Font(name='Arial',size=14,bold=True);w['A2']=sub;w['A2'].font=A()
    for i,h in enumerate(H,1):c=w.cell(4,i,h);c.font=A(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='1F3A5F');c.alignment=wr
    for i,x in enumerate(W):w.column_dimensions['ABCDEFGHI'[i]].width=x
    w.freeze_panes='A5';w.page_setup.orientation='landscape';w.page_setup.fitToWidth=1;w.page_setup.fitToHeight=0;w.sheet_properties.pageSetUpPr.fitToPage=True
head(w,'BBSHD power board R14, component side, placed by JLCPCB','Not cleared to order. Costs are Canadian dollars for 5 boards, from the 30 Dec 2026 quote. New Basic parts have no quote yet.',['Library','Per board','Part','Reference','Order part','JLCPCB number','C$ for 5 boards','Why'],[12,10,32,38,24,16,14,80])
n=5
for t in sorted(T,key=lambda t:t[5]!=B_):
    for i,v in enumerate([t[5],len(t[0]),t[1],', '.join(t[0]),t[3],t[4],t[6],t[7]],1):c=w.cell(n,i,v);c.font=A();c.alignment=wr
    w.cell(n,1).fill=PatternFill('solid',fgColor='E2EFDA' if t[5]==B_ else 'FCE4D6');w.cell(n,7).number_format='0.00';w.cell(n,5).hyperlink=t[8];w.cell(n,5).font=A(color='0563C1',underline='single');n+=1
w.cell(n,3,'Quoted parts total').font=A(bold=True);c=w.cell(n,7,f'=SUM(G5:G{n-1})');c.font=A(bold=True);c.number_format='0.00'
w=wb.create_sheet('You solder these');head(w,'BBSHD power board R14, parts to buy and solder yourself','Change the yellow cell for the number of boards.',['Side','Per board','Needed','Part','Reference','Order part','Where, and notes'],[34,10,10,34,38,26,80])
w['F2']='Boards';w['F2'].font=A(bold=True);w['G2']=5;w['G2'].font=A(bold=True,color='0000FF');w['G2'].fill=PatternFill('solid',fgColor='FFF2CC');w['G2'].alignment=Alignment(horizontal='left')
for n,h in enumerate(HAND,5):
    for i,v in enumerate([h[0],len(h[1]),f'=B{n}*$G$2',h[2],', '.join(h[1]),h[3],h[4]],1):c=w.cell(n,i,v);c.font=A();c.alignment=wr
wb.save(O+'BBSHD-Power-R14 who supplies what.xlsx')
q=sum(t[6] or 0 for t in T);print('types',len(T),'basic',sum(t[5]==B_ for t in T),'placed',len(rows),'quoted C$',round(q,2))
