import json,math
from cfg9 import *;from fit9 import g
import shapely
from pl12 import P,g
d=json.load(open('pl1203.json'));R=json.load(open('g1203.json'))
T=dict(H7='KEY',H25='L/RX',H19='P+',H24='H/TX',H28='GND',H20='D-',H21='D+',H29='GND',H4='BRK',H30='GND',H3='THR',H31='5V',H32='5V',H6='SPD',H15='5V',H13='GND',H16='HU',H17='HV',H18='HW',H1='TMP',H26='5V',H27='GND',H22='PA',H23='PB',H2='TQ',H10='MOSI',H12='SCK',H11='MISO',H9='CSN',H14='AUX1',H5='AUX2',H8='3V3')
C={r:HN[r] for r in T}
O=shapely.union_all([g(n,*d[n][:3],1) for n in d if d[n][3]==1 and n[0]!='H']+[Polygon([k2f(*q) for q in p['polys']['B.Cu']]).buffer(.15) for p in R['pads'] if 'B.Cu' in p['polys']]+[Point(v).buffer(1.6) for v in ST.values()])
ins=OUT.buffer(-.3);out=[]
BIG={k for k in T if T[k] in('5V','GND')}
rowof={h:n for n,L in GROUPS.items() for h in L}
def pref(r):return {'USB':-45,'SPEED':135,'MAIN':-45 if r in GROUPS['MAIN'][:4] else 135}.get(rowof[r],0)
# one outline per cable group, plus the group's name
LN=[];TT=[]
from shapely.ops import unary_union
for n,L in GROUPS.items():
    q=__import__('shapely').MultiPoint([C[h] for h in L]).convex_hull.buffer(1.05);LN.append((n,q));O=O.union(q.exterior.buffer(.1))
O=O.union(unary_union([q for _,q in LN]))
for t,(x,y),a in(('PAS',(84.3,101.65),0),):
    q=affinity.rotate(box(x-len(t)*.36,y-.4,x+len(t)*.36,y+.4),a);print(t,ins.contains(q),round(q.distance(O),2));O=O.union(q);TT.append((t,x,y,a))
from fit9 import pad
def near(t,r,k,ks=(1,.875,.8,.75)):
    global O
    c=pad(r,*d[r],k);oth=[pad(q,*d[q],z) for q in('SJ1','SJ2','SJ3','SJ7') for z in '123' if (q,z)!=(r,k)];b=None
    for kk in ks:
        L=(len(t)*.76+.1)*kk
        for a in(0,90):
            for i in range(-45,46):
                for j in range(-45,46):
                    x,y=c[0]+i*.1,c[1]+j*.1;q=affinity.translate(affinity.rotate(box(-L/2,-.45*kk,L/2,.45*kk),a,origin=(0,0)),x,y)
                    own=q.distance(Point(c))
                    if b and own+(1-kk)*2>=b[0]:continue
                    if min(q.distance(Point(z)) for z in oth)-own<.35 or not ins.contains(q) or q.distance(O)<.18:continue
                    b=(own+(1-kk)*2,x,y,a,kk,q)
    print(t,r,k,b and [round(v,2) for v in b[:5]])
    if b:O=O.union(b[5]);SJL.append((t,*f2k(b[1],b[2]),b[3]-19.5,1,.8*b[4]))
SJL=[]
for r,h_ in(('SJ1',2.2),('SJ2',2.2),('SJ3',2.1),('SJ4',1.45),('SJ5',1.45)):x,y=d[r][:2];O=O.union(box(x-1.1,y-h_,x+1.1,y+h_))
O=O.union(box(127.25-2.2,72.25-1.1,127.25+2.2,72.25+1.1));O=O.union(box(155-1.45,90-1.1,155+1.45,90+1.1))
near('BAT','SJ7','1');near('5V','SJ7','3')
near('CAN','SJ2','1');near('UART','SJ2','3');
for t,x,y in(('HELD',141.65,70.27),('BTN',143,77.55),('KEY',142.95,78.75)):
    q=box(x-len(t)*.76*.875/2,y-.35,x+len(t)*.76*.875/2,y+.35);print(t,ins.contains(q),round(q.distance(O),2));O=O.union(q);SJL.append((t,*f2k(x,y),-19.5,1,.62 if t=='HELD' else .7))
todo=sorted(T,key=lambda r:(T[r]!='P+',T[r]=='5V'))
for r in todo:
    t=T[r];c=C[r];best=None
    for k in(1,.875,.8,.75):
        L=(len(t)*(.84 if '/' in t else .76)+.1)*k;h=.9*k;rad=1.05
        for a in [pref(r)]+list(range(0,360,15)):
            for gp in(.32,.27,.35,.5,.8,1.2):
                for rot in(0,90):
                    m=rad+gp+(L/2 if rot==0 else h/2);x=c[0]+m*math.cos(math.radians(a));y=c[1]+m*math.sin(math.radians(a))
                    q=affinity.translate(affinity.rotate(box(-L/2,-h/2,L/2,h/2),a+rot,origin=(0,0)),x,y)
                    if not ins.contains(q) or q.distance(O)<.2:continue
                    own=q.distance(Point(c));oth=min(q.distance(Point(v)) for z,v in C.items() if z!=r);mid=math.dist((x,y),c);mo=min(math.dist((x,y),v) for z,v in C.items() if z!=r)
                    mg=min(oth-own,mo-mid)
                    if mg<(.3 if k>.85 else .15):continue
                    s=(0 if a==pref(r) and rot==0 else 5)+gp-min(mg,1)+(1-k)*8
                    if best is None or s<best[0]:best=(s,x,y,a+rot,q,k,mg)
    if not best:
        b=None;L=(len(t)*.76+.1)*.75
        for i in range(-30,31):
            for j in range(-30,31):
                for a in range(0,180,15):
                    x,y=c[0]+i*.1,c[1]+j*.1;q=affinity.translate(affinity.rotate(box(-L/2,-.34,L/2,.34),a,origin=(0,0)),x,y);own=q.distance(Point(c));oth=min(q.distance(Point(v)) for z,v in C.items() if z!=r)
                    if OUT.buffer(-.2).contains(q) and q.distance(O)>.17 and oth-own>.3 and (b is None or own<b[0]):b=(own,x,y,a,q,.75,oth-own)
        best=b
    if not best and t=='P+':
        for i in range(-28,29):
            for j in range(-28,29):
                x,y=c[0]+i*.1,c[1]+j*.1;q=box(x-.62,y-.36,x+.62,y+.36);own=q.distance(Point(c));oth=min(q.distance(Point(v)) for z,v in C.items() if z!=r)
                if OUT.buffer(-.2).contains(q) and q.distance(O)>.12 and oth>own+.2 and (best is None or own<best[0]):best=(own,x,y,0,q,.75,oth-own)
    if not best:print('NONE',t,r);continue
    O=O.union(best[4]);x,y=f2k(best[1],best[2]);out.append((t,x,y,best[3]-19.5,1,.8*best[5]));print(t,round(best[3]),best[5],round(best[6],2),end=' | ')

def seek(t,cx,cy,R):
    b=None;L=len(t)*.76+.1
    for a in(0,-45,45,90):
        for i in range(-60,61):
            for j in range(-60,61):
                x,y=cx+i*.2,cy+j*.2;e=math.dist((x,y),(cx,cy))
                if e>R or(b and e>=b[0]):continue
                q=affinity.translate(affinity.rotate(box(-L/2,-.4,L/2,.4),a,origin=(0,0)),x,y)
                if ins.contains(q) and q.distance(O)>=.22:b=(e,x,y,a,q)
    return b
for t,p,R_ in(('DATA',(121.5,74.4),6),('ALWAYS ON',(155,91.8),4),('KEY BYPASS',(155,93),5)):
    b=seek(t,*p,R_);print(t,b and b[:4])
    if b:O=O.union(b[4]);TT.append((t,b[1],b[2],b[3]))
out+=SJL
b=seek('HALL',86.6,86,5);print('hall',b and b[:4])
if b:O=O.union(b[4]);TT.append(('HALL',b[1],b[2],b[3]))
O=shapely.union_all([g(n,*d[n][:3],0) for n in d if d[n][3]==0 and n[0]!='H']+[Point(v).buffer(1.3) for v in HN.values()]+[Point(v).buffer(2.) for v in ST.values()]+[Polygon([k2f(*q) for q in p['polys']['F.Cu']]).buffer(.15) for p in R['pads'] if 'F.Cu' in p['polys']])
b=seek('BBSHD LOGIC V11',98,100,30);print('title',b and b[:4]);FT=['BBSHD LOGIC V11',*f2k(b[1],b[2]),b[3]-19.5,0,.8]
json.dump(dict(f=FT,t=out+[(t,*f2k(x,y),a-19.5,1,.8) for t,x,y,a in TT],l=[[f2k(*p) for p in q.simplify(.01).exterior.coords] for _,q in LN]),open('lab12.json','w'));print(len(out))
