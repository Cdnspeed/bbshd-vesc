import json,csv,zipfile,glob,os,shutil,math,openpyxl,warnings
from openpyxl.styles import Font,PatternFill,Alignment
S='/root/w/jout15/';shutil.rmtree(S,ignore_errors=True)
A=S+'1 JLCPCB solders the power board side (NOT CLEARED TO ORDER)/';B=S+'2 JLCPCB solders both sides (NOT CLEARED TO ORDER)/';os.makedirs(A);os.makedirs(B)
d=json.load(open('ord16v.json'));cen={f['ref']:f for f in json.load(open('cen15.json'))};j=json.load(open('pan2.json'));ox,oy=j['P'][0],j['P'][3]
for G in(A,B):
    z=zipfile.ZipFile(G+'BBSHD Logic V15 panel - Gerbers and drills.zip','w',zipfile.ZIP_DEFLATED)
    for f in sorted(glob.glob('gbp15/*')):
        if 'map' in f or f.endswith('gbrjob'):continue
        z.write(f,os.path.basename(f).replace('gbp15-in','BBSHD-Logic-V15-panel'))
    z.close();k='A' if G==A else 'B'
    with open(G+'BBSHD Logic V15 - parts list (BOM).csv','w',newline='') as h:w=csv.writer(h);w.writerow(['Comment','Designator','Footprint','JLCPCB Part #']);w.writerows(d['bom'+k])
    with open(G+'BBSHD Logic V15 panel - placement (CPL).csv','w',newline='') as h:w=csv.writer(h);w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation']);w.writerows(d['cpl'+k])
src=open('ord14.py').read();exec([l for l in src.split('\n') if l.startswith('D={')][0])
r2=lambda x,y,a:(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a));bad=0
for r,x,y,l,rot in d['cplB']:
    f=cen[r];x,y,rot=float(x[:-2]),float(y[:-2]),float(rot);p=f['pads'][0];X,Y=p[1],p[2]
    if r=='U2':X-=5.65;Y-=2.55
    if r=='J101':Y+=.4775
    if not f['bot']:Y=-Y
    lz=r2(X,Y,math.radians(-D.get(f['fp'],0)));px,py=r2(*lz,math.radians(rot))
    if f['bot']:px=-px
    a=math.radians(f['rot']);bx=f['x']+p[1]*math.cos(a)+p[2]*math.sin(a)-ox;by=oy-(f['y']-p[1]*math.sin(a)+p[2]*math.cos(a));e=math.hypot(x+px-bx,y+py-by)
    if e>.06:bad+=1;print('off',r,e)
    if r in('Q103','D115','D104','Y1','D108','Q101'):print(r,'pad1 in library view',[round(v,2) for v in lz])
print('pin 1 check',len(d['cplB']),'bad',bad)
C={l.split('\t')[0]:l.split('\t')[1] for l in open('jcls.tsv')}
exec(open('cost15.py').read().split("d=json.load")[0].replace('print(','(lambda *a:0)('))
wb=openpyxl.Workbook();ws=wb.active;ws.title='Parts to solder by hand'
ws.append(['BBSHD logic board V15: parts JLCPCB does not fit when it solders one side']);ws.append(['Prices are from the JLCPCB match of 30 Dec 2026, or its parts data of 22 Dec. Small parts are rounded up to spare quantities. Recheck before buying.'])
ws.append(['Side','Reference','Per board','Buy for 5 boards','Part','LCSC number','Unit price, USD','Cost for 5, USD','Soldering'])
hard={'U1':'Hard: 64 pins at 0.5 mm. Paste and hot air, or drag soldering with flux','U2':'Hard: pads under the module. Preheat, paste and hot air. Not at LCSC: DigiKey 865-EJ2832AA2CT-ND, about $15.21','U101':'Medium: 8 pins plus a heat pad underneath that must be soldered. Preheat, paste and hot air','IC101':'Medium: 20 pins at 0.65 mm','J101':'Medium: small antenna socket','L101':'Easy, but needs a hot iron. JLCPCB has 0: DigiKey SRR1050A-680YCT-ND. No other coil, the voltage limit matters','L102':'Easy, needs a hot iron','U102':'Easy','U103':'Medium: 6 pins at 0.95 mm','U104':'Medium: 6 pins at 0.95 mm','F1':'Easy','C101':'Easy','R125':'Easy. Must be this 0.1% part: it measures the battery','D202':'Easy','C107':'Easy','SW101':'Optional: bridging its two pads with tweezers does the same job (BOOT)','D2':'Easy, 0805 size. White bar is the cathode (green mark)','D3':'Easy, 0805 size. White bar is the cathode (green mark)','R172':'Easy. Must be 0.1%: it measures the battery'}
tot=0;rows=[]
for c,g,n,cl in d['hand']:
    for sd in('Power board side','Motor side'):
        h=[r for r in g if ('Motor side' if cen[r]['bot'] else 'Power board side')==sd]
        if not h:continue
        u=J[c][1]/J[c][0] if c in J else P.get(c);u=15.21 if h==['U2'] else u;q=5*len(h) if u>.05 else max(5*len(h)+5,20);tot+=u*q
        fp=cen[h[0]]['fp'];rows.append([sd,', '.join(h),len(h),q,n,c or 'not at LCSC',round(u,3),round(u*q,2),next((hard[r] for r in h if r in hard),'Easy, 0603 size' if '0603' in fp else 'Easy, 0805 size' if '0805' in fp else 'Easy')])
rows+=[['Power board side','JM1, JP1',2,10,'Samtec MTMM-110-09-L-D-350 and MTMM-103-09-L-D-350','',None,None,'Confirm the fit with Samtec first'],['Power board side','P7',1,5,'2.54 mm pin header, 4 + 3 pins','',None,None,'Optional']]
rows.sort(key=lambda r:(r[0]!='Power board side',-(r[7] or 0)))
for r in rows:ws.append(r)
ws.append(['Total without the headers','',None,None,'','',None,round(tot,2),''])
w2=wb.create_sheet('Every Extended part');w2.append(['Extended part on V13','What V15 does','JLCPCB number now','Why, or what changes'])
X=[('Replaced or merged',r,w) for r,w in d['why'].items()]
v=json.load(open('ord13.json'));seen=set()
for n,refs,fp,c in v['bom']:
    if c in C:continue
    refs=refs.split(',');new={}
    for r in refs:new.setdefault(d['N'][r],[]).append(r)
    for m,rs in new.items():
        if m!=c and rs!=['R172']:w2.append([n+': '+', '.join(rs),'Replaced: '+C.get(m,'')+' part',m,d['why'][rs[0]]])
        else:
            side='motor side' if cen[rs[0]]['bot'] else 'power board side'
            why={'U1':'The firmware runs on this processor. No Basic equivalent','U2':'Bluetooth module','U101':'84 V supply. No Basic converter above 40 V','U102':'Works with ceramic capacitors; the Basic AMS1117 asks for a tantalum','U103':'The Basic TPS5430 needs a new coil, diode and layout','U104':'Protects the 5 V supply from a shorted display. No Basic equivalent','IC101':'Three phase current amplifiers. No Basic equivalent','L101':'High voltage coil','L102':'No Basic power coils','J101':'Antenna socket','F1':'No Basic fuses','C101':'No Basic capacitor above 1 uF is rated 100 V','C107':'Kept heat resistant, X7S','D202':'Basic and Preferred ones drop more voltage','D3':'Green light','R125':'0.1%, measures the battery','R172':'0.1%, measures the battery','SW101':'Can be left empty'}.get(rs[0],'')
            w2.append([n+': '+', '.join(rs),'Stays Extended, solder by hand ('+side+')',c or 'none',why])
for s,wd in((ws,(18,30,9,11,34,14,11,11,70)),(w2,(52,40,18,90))):
    for l,q in zip('ABCDEFGHI',wd):s.column_dimensions[l].width=q
    for r in s.iter_rows():
        for c in r:c.alignment=Alignment(wrap_text=r[0].row>2,vertical='top')
for c in ws[3]:c.font=Font(bold=True)
for c in w2[1]:c.font=Font(bold=True)
ws['A1'].font=Font(bold=True,size=14);ws.freeze_panes='A4';w2.freeze_panes='A2'
wb.save(S+'Parts to solder by hand.xlsx');print('hand total',round(tot,2),len(rows))
for r in w2.iter_rows(values_only=True):print(r[0][:50],'|',r[1],'|',r[2])

z=zipfile.ZipFile(S+'Motor side paste stencil (Gerber).zip','w',zipfile.ZIP_DEFLATED)
for a,b in(('B_Paste.gbp','B_Paste.gbp'),('Edge_Cuts.gm1','Edge_Cuts.gm1')):z.write('gbp15/gbp15-in-'+a,'BBSHD-Logic-V15-motor-side-stencil-'+b)
z.close()
