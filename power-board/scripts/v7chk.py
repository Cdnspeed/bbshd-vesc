from canopt_ import *
import glob;sys.path.insert(0,'/tmp/w12')
from geo import load,court,at,pads,g
f=[x for x in glob.glob('/mnt/project-files/BBSHD-Logic-V7/KiCad/**/*.kicad_pcb',recursive=True)][0];t=load(f)
Z=unary_union([Point(v[0],v[1]).buffer(6.5+.7) for v in cans.values()]);cut=Z.intersection(LG)
print('trim area',round(cut.area,1),[ (n,round(6.5+.7-LG.distance(Point(v[0],v[1])),2)) for n,v in cans.items()])
E_=Z.buffer(.6)
for x in g(t,'footprint'):
    q=court(x)
    if q.area>.1 and q.intersection(E_).area>.02:print('part',[p[2] for p in g(x,'property') if p[1]=='Reference'],round(q.intersection(E_).area,2))
from collections import Counter
c=Counter()
for s in g(t,'segment'):
    l=LineString([tuple(map(float,g(s,k)[0][1:3])) for k in('start','end')]).buffer(float(g(s,'width')[0][1])/2)
    if l.intersects(E_):c[(g(s,'net')[0][-1],g(s,'layer')[0][1])]+=1
for s in g(t,'via'):
    if Point(*map(float,g(s,'at')[0][1:3])).buffer(.3).intersects(E_):c['via '+str(g(s,'net')[0][-1])]+=1
print(dict(c))
