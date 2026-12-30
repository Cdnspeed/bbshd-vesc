import sys;sys.path.insert(0,'/tmp/w13');from cu import *
import pickle
FL,TR,VI,Z=pickle.load(open('/tmp/w13/fill.pkl','rb'))
NEW='R118 R183 R184 R185 R186 R187 C141 C142 C143 C144 C145 C146'.split()
# courts on B
CB=[(n,court(f)) for n,f in F.items() if g(f,'layer')[0][1]=='B.Cu']
B='B.Cu'
def near(x,y,r):
    q=Point(x,y).buffer(r)
    print('at',x,y);print('  courts',[(n,round(c.distance(Point(x,y)),2)) for n,c in CB if c.intersects(q)])
    print('  Bpads',[(p[0],p[1],p[2],round(p[4].distance(Point(x,y)),2)) for p in PADS if B in p[3] and p[4].intersects(q)][:14])
    print('  Btr',[(t[0],round(LineString([t[2],t[3]]).distance(Point(x,y)),2)) for t in TR if t[1]==B and LineString([t[2],t[3]]).intersects(q)][:10])
    print('  vias',[(v[0],round(math.dist(v[1:],(x,y)),2)) for v in VI if math.dist(v[1:],(x,y))<r][:20])
    print('  pours',{l:[n for n,p in FL[l] if p.buffer(.3).contains(Point(x,y))] for l in LY})
for v in VI:
    if v[0][:2] in('GH','GL') and v[2]<100.8:print(v[0]);near(v[1],v[2],2.2)
