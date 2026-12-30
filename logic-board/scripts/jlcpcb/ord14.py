import json,csv,math,re,os,zipfile
O='/mnt/project-files/BBSHD-Logic-V12/Parts list/';W={}
for f in('DigiKey','LCSC','Mouser'):
    for r in csv.reader(open(O+f+' upload, one board.csv')):
        if r[0]=='Quantity' or 'Spare' in r[3]:continue
        W[r[2]]=[f,r[1],[x for x in re.split('[ ,]+',r[3]) if x]]

AL={'TJA1050T/CM,118':'C6952'}
def mergeto(dst,src,only=None):
    r=[x for x in W[src][2] if only is None or x in only];W[src][2]=[x for x in W[src][2] if x not in r];W.setdefault(dst,['new','',[]])[2].extend(r)
    if not W[src][2]:del W[src]
W0=json.loads(json.dumps(W))
mergeto('SMF4L5.0A','SMF5.0A');mergeto('BAV21W-7-F','1N4148W-7-F');mergeto('TNPW04022K00BEED','0402WGF2001TCE');mergeto('0402WGF1001TCE','TNPW04021K50BEED')
stock={l.split('\t')[0]:(l.split('\t')[1],int(l.split('\t')[4])) for l in open('jall.tsv') if l.count('\t')>=5 and l.split('\t')[4].isdigit()}
# JLC number for the exact part, or swap (number, why)
ex={'STM32F405RGT6':'C15742'}
res=json.load(open('jl.json'))
for k,v in res.items():
    if v and k not in ex:v.sort(key=lambda z:-(z[2] or 0));ex[k]=v[0][0]
ex['AO3407A']='C15155';ex['SMF5.0A']='C193402';ex['SMF4L5.0A']='C1976930'
swap={'C3E-8.000-12-1020-R':('C2973805','Same 8 MHz, 12 pF, 3.2 x 2.5 mm, 20 ppm; from the maker the footprint was drawn for'),
'TR/3216LV1-R':('C182974','Same 1 A, 125 V DC, 50 A breaking, 1206 (Lanson). Slow or fast behaviour not compared'),
'RSX051VYM30FHTR':('C559345','Same Rohm diode, 30 V 0.5 A, in the TUMD2 package; Rohm lists TUMD2 and TUMD2M together for the same land pattern'),
'KDZVTFTR3.9B':('C209587','Same Rohm diode without the automotive grade'),
'BSS123WQ-7-F':('C21714181','Same 100 V BSS123W type from another maker (CBI). The Diodes one is out of stock'),
'CGA2B2X8R2A102K050BA':('C883557','1 nF 100 V 0402 from Murata, C0G, more stable than the original'),
'CL05C150JC51PNC':('C1548','15 pF C0G 0402, 50 V instead of 100 V; sits on the 3.3 V crystal'),
'GRT31CC71E226ME13K':('C20044576','Same Murata part, other reel size'),
'CGA3E2X7R2A332K080AA':('C710621','3.3 nF 100 V X7R 0603 from Murata'),
'GA0603A560JXAAC31G':('C39148','56 pF 50 V C0G 0603 from Samsung'),
'TNPW080520R0BEEA':('C865294','20 ohm 0.1% 0805 from Yageo, motor temperature input, tiny power'),
'TNPW060322R0BEEA':('C861239','22 ohm 0.1% 0603 from Yageo, USB lines, tiny power'),
'RC0805FR-07360KL':('C17645','360 kohm 1% 0805, 150 V, other maker'),
'RN73H1JTTD4423B25':('C861407','442 kohm 0.1% 25 ppm 0603 from Yageo'),
'RN73H1ETTP5232B25':('C852832','52.3 kohm 0.1% 25 ppm 0402 from Yageo'),
'SG73P1JTTD60R4F':('C2086358','60.4 ohm 1% 0603, same 1/3 W rating, Vishay'),
'RG1608P-4992-B-T5':('C705780','49.9 kohm 0.1% 25 ppm 0603 from Yageo'),
'MMSZ5243B-TP':('C173428','13 V 0.5 W SOD-123 zener from MDD, 12.35 to 13.65 V')}

ex['SMF4L5.0A']='C18723423'
B={'RK73Z1ETTP':('C17168','0 ohm 0402'),'RC0402FR-0710RL':('C25077','10 ohm 1% 0402, same tolerance'),'MCS0402PD1003DE500':('C25741','100 kohm 1% instead of 0.5%, a pull-down on a logic input'),
'TNPW0603100KBEEA':('C25803','100 kohm 1% instead of 0.1%: 12 V converter timing and KEY circuit, not used for measuring'),'RG1608P-4992-B-T5':('C23184','49.9 kohm 1% instead of 0.1%: 12 V may move by about 1%'),
'TNPW080520R0BEEA':('C17544','20 ohm 1%, in series with the motor temperature input'),'TNPW060322R0BEEA':('C23345','22 ohm 1%, USB lines'),'RC0402FR-0720KL':('C25765','20 kohm 1% 0402, same rating'),
'RC0402FR-073K6L':('C25890','R167 is now 3.3 kohm (was 3.6)'),'RC0402FR-0711KL':('C25752','R202 is now 12 kohm (was 11)'),'RC0805FR-07680KL':('C17797','680 kohm 1% 0805, same 150 V rating'),'AC0603FR-07357KL':('C23146','360 kohm instead of 357'),
'CGA2B2X8R2A102K050BA':('C1523','1 nF X7R, 50 V instead of 100 V, on signals of 3.3 V'),'C0402C103K1RACAUTO':('C15195','10 nF X7R, 50 V instead of 100 V: one sees under 3 V, the other is held to 12 V'),
'GCM188R72A222KA37D':('C1604','2.2 nF X7R, 50 V instead of 100 V: sees about 5 V'),'CGA3E2X7R2A332K080AA':('C1613','3.3 nF X7R, 50 V instead of 100 V: sees 12 V'),
'GRM21BZ71H475KE15L':('C1779','4.7 uF 25 V X5R 0805 instead of 50 V X7R, on 3.3 V'),'GRM31CR61E226KE15L':('C12891','22 uF 25 V X5R 1206 from Samsung, same rating'),
'BLM18KG601SN1D':('C1002','600 ohm bead, 200 mA instead of 1.3 A: only feeds the analog supply pin, a few mA'),'MMSZ5243B-TP':('C22379459','D103 is now 12 V (was 13): simulated, slightly safer against false starts'),
'LTST-C191KRKT':('C2286','Red 0603 LED from another maker'),'SN65HVD1050DR':('C6952','NXP TJA1050, the chip the SN65HVD1050 was made to replace: same pins and 5 V supply'),
}
for k in B:ex.pop(k,None);swap[k]=B[k]
swap['SMF4L5.0A']=('C18723423','400 W version for all ten places, as in the original schematic (Fuxin)')
swap['BAV21W-7-F']=('C155214','Now also D109, D119 and D201 (were 1N4148W): 200 V instead of 100 V')
swap['TNPW04022K00BEED']=('C844262','Now all eight 2 kohm places')
swap['0402WGF1001TCE']=('C11702','Now also R166 (was 1.5 kohm)')
ex['STM32F405RGT6']='C15742'
for k in swap:ex.pop(k,None)
F={f['ref']:f for f in json.load(open('cen13.json'))}
D={'LQFP-64_10x10mm_P0.5mm_REDUCED':270,'INA4181A1IPWR':270,'LM5164QDDARQ1_MODIFIED 2':270,'SN65HVD1050AQDRQ1':270,'SOT-223-3_TabPin2_REDUCED':180,'SOT-23':180,'BSS123W-7-F':180,'SCT2330TVBR':180,'AP2553W6':180,'RSX051VYM30FHTR':90,'7447714680':90}
ox,oy=json.load(open('pan2.json'))['P'][0],json.load(open('pan2.json'))['P'][3]
bom=[];cpl=[];tab=[]
fit={r['ref'] for r in (lambda b:b if isinstance(b,list) else list(b.values()))(json.load(open('bomx13.json'))) if not r['dnp'] and not r['xbom']}
seen=[]
for k,(src,num,refs) in W.items():
    c=ex.get(k) or swap.get(k,('',))[0]
    refs=[r for r in refs if r in F and r not in('R156','R158','R162','R107')];seen+=refs
    if k.startswith('MTMM'):continue
    mpn=stock[c][0] if c in stock else k
    bom.append([mpn,','.join(refs),F[refs[0]]['fp'].replace('_REDUCED','').replace('_MODIFIED 2',''),c])
    tab.append([k,refs,c,mpn,stock.get(c,('',None))[1],swap.get(k,('',''))[1],src])
    for r in refs:
        f=F[r];p=f['pads'];
        xs=[z[1]-z[3]/2 for z in p]+[z[1]+z[3]/2 for z in p];ys=[z[2]-z[4]/2 for z in p]+[z[2]+z[4]/2 for z in p]
        cx,cy=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
        if r=='U2':cx,cy=5.65,2.55
        if abs(cx)<.03:cx=0
        if abs(cy)<.03:cy=0
        a=math.radians(f['rot']);X=f['x']+cx*math.cos(a)+cy*math.sin(a);Y=f['y']-cx*math.sin(a)+cy*math.cos(a)
        d=D.get(f['fp'],0);rot=((180-f['rot'] if f['bot'] else f['rot'])+d)%360
        cpl.append([r,f'{X-ox:.4f}mm',f'{oy-Y:.4f}mm','Bottom' if f['bot'] else 'Top',f'{rot:.2f}'.rstrip('0').rstrip('.')])
print('fitted',len(fit),'in lists',len(seen),'diff',fit^set(seen),'dups',len(seen)-len(set(seen)),'cpl',len(cpl),'lines',len(bom),'top',sum(c[3]=='Top' for c in cpl))
json.dump(dict(bom=bom,cpl=cpl,tab=tab),open('ord13.json','w'))
for t in tab:
    if t[4] is None or t[4]<300:print(t)
print(bom[:3],cpl[:3])

C={l.split('\t')[0]:l.split('\t')[1] for l in open('jcls.tsv')};S={c[0]:c[3] for c in cpl}
def cnt(tab):
    n=t_=e=es=0
    for k,refs,c,*_ in tab:
        s={S[r] for r in refs};x=C.get(c,'Extended')=='Extended';n+=1;t_+=len(s);e+=x;es+=x*len(s)
    return dict(types=n,loads=t_,ext=e,extloads=es)
old=json.load(open('ord.json'))['tab'];print('V12',cnt(old));print('V13',cnt(tab))
for t in tab:
    if C.get(t[2],'Extended')=='Extended':print('EXT',t[3],','.join(t[1]),t[4])
