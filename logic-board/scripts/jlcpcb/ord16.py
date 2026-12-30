import json,math
d=json.load(open('ord13.json'));F={f['ref']:f for f in json.load(open('cen15.json'))}
src=open('ord14.py').read();exec([l for l in src.split('\n') if l.startswith('D={')][0]);exec([l for l in src.split('\n') if l.startswith('stock=')][0])
N={r:t[2] for t in d['tab'] for r in t[1]};M={r:t[3] for t in d['tab'] for r in t[1]};WHY={}
def s(refs,c,why=''):
    for r in refs.split():N[r]=c;WHY[r]=why
s('C4 C5 C9 C10 C11 C12 C36 C131 C132','C12530','2.2 uF 6.3 V instead of 25 V: these see 3.3 V or less')
s('C201','C52923','1 uF 25 V instead of 2.2 uF: KEY turn-off delay is shorter (simulated)')
s('C104','C1671','47 pF instead of 56 pF, simulated');s('C106 C108','C12891','22 uF 25 V X5R instead of X7S: rated to 85 C, C106 is 5 mm from the coil. C107 stays X7S')
s('C2 C8','C1562','33 pF to suit the new crystal');s('R104','C23137','330 k instead of 360 k, simulated');s('R106','C23178','470 k 1% instead of 442 k 0.1%: 12 V supply is now about 12.4 V');s('R105 R110 R112','C23196','51 k instead of 49.9 k, simulated')
s('R109','C25771','27 k with R108 5.1 k: 5 V supply is 5.04 V, within about 0.1 V');s('R108','C25905','See R109');s('R178 R179 R149 R151 R153 R164 R168','C4109','1% instead of 0.1%: pull-ups, current zero point (the firmware calibrates it) and the throttle divider')
s('R111','C17629','330 k instead of 360 k, simulated');s('R116 R201 R211','C17797','680 k 150 V. R116 was 360 k, simulated');s('R117','C22827','180 k instead of 100 k, keeps the KEY reading in the same range (5% higher)');s('R202','C25768','22 k instead of 12 k, goes with R116')
s('R144 R145','C25196','56 ohm 1/10 W instead of 60.4 ohm 1/3 W: CAN end resistance 112 ohm (standard allows 100 to 130)')
s('D104 D105 D109 D119 D201','C64898','1000 V 1 A rectifier instead of 200 V diode');s('D106 D107 D111 D112 D113 D114 D116 D117 D118 D126','C19077497','Same 5 V clamp, 200 W instead of 400 W')
s('D108','C22395525','3.9 V 1 W from another maker');s('D115 D203','C7420329','20 V 1 A Schottky, SOD-323 on the old pads');s('Q101','C28646274','P-channel 30 V, gate rated 20 V, 1.0 to 2.2 V threshold, simulated');s('Q102 Q103 Q104 Q105','C7420338','Same 100 V BSS123 in the larger SOT-23 package')
s('Y1','C115962','8 MHz in a 5.0 x 3.2 mm case')
def big(refs,c8,c6,why='Larger package, same value: easier to solder by hand'):
    for r in refs.split():s(r,c6 if '0603' in F[r]['fp'] else c8,why)
big('C119 C120 C121 C122 C123','C49678','C14663');big('C124','C1710','C57112');big('C36','C377773','');big('R146','C17477','C21189');big('R147 R160 R165 R8','C17513','C21190');big('R148 R203 R204 R37','C17557','C22962');big('R164 R168','C17604','C22975');big('R171','C17414','C25804');big('R202','C17560','C31850');big('R207 R208 R209 R210','','C22859');big('R142','C17561','C23345');big('R145','C17757','C25196');big('R117','C17501','C22827')
big('D2','C84256','');big('D3','C2297','')
s('R172','C417117','0.1% in the larger 0805 package');M['R172']='ERA-6AEB202V'
C={l.split('\t')[0]:l.split('\t')[1] for l in open('jcls.tsv')}
cp={c[0]:c for c in d['cpl']};ox,oy=json.load(open('pan2.json'))['P'][0],json.load(open('pan2.json'))['P'][3]
def cpl(r):
    f=F[r];p=f['pads'];xs=[z[1]-z[3]/2 for z in p]+[z[1]+z[3]/2 for z in p];ys=[z[2]-z[4]/2 for z in p]+[z[2]+z[4]/2 for z in p];cx,cy=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
    if r=='U2':cx,cy=5.65,2.55
    if abs(cx)<.03:cx=0
    if abs(cy)<.03:cy=0
    a=math.radians(f['rot']);X=f['x']+cx*math.cos(a)+cy*math.sin(a);Y=f['y']-cx*math.sin(a)+cy*math.cos(a)
    return [r,f'{X-ox:.4f}mm',f'{oy-Y:.4f}mm','Bottom' if f['bot'] else 'Top',f'{((180-f["rot"] if f["bot"] else f["rot"])+D.get(f["fp"],0))%360:.2f}']
chg=[]
P=[cpl(r) for r in N]
for q in P:
    o=cp[q[0]]
    if any(abs(float(a.replace('mm',''))-float(b.replace('mm','')))>.02 for a,b in((q[1],o[1]),(q[2],o[2]),(q[4],o[4]))):chg.append(q[0])
print('moved in CPL',chg)
a_=[r for r in N if N[r]=='' and r not in('R172','U2')];assert not a_,a_
HAND=set('F1 C101 C102 R125 U103 U104'.split())
def group(refs):
    G={}
    for r in refs:G.setdefault(N[r],[]).append(r)
    return G
name=lambda c,r:stock[c][0] if c in stock else M[r]
top=[r for r in N if not F[r]['bot'] and r not in HAND];hand=[r for r in N if r not in top]
def bom(refs):return [[name(c,g[0]),','.join(g),F[g[0]]['fp'].replace('_REDUCED','').replace('_MODIFIED 2',''),c] for c,g in group(refs).items()]
json.dump(dict(bomA=bom(top),cplA=[q for q in P if q[0] in top],bomB=bom(list(N)),cplB=P,hand=[[c,g,name(c,g[0]),C.get(c,'Extended')] for c,g in group(hand).items()],why=WHY,N=N),open('ord16v.json','w'))
print('top',len(top),'types',len(group(top)),'ext',[ (c,g) for c,g in group(top).items() if c not in C]);print('hand',len(hand),'types',len(group(hand)))
for c in {**group(top)}:
    if c in stock and stock[c][1]<2000:print('low',c,stock[c])
a=group(list(N));print('all types',len(a),'ext',sum(c not in C for c in a),'loads',sum(len({F[r]['bot'] for r in g}) for g in a.values()))
