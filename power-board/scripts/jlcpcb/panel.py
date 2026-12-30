# R12 board -> JLCPCB assembly panel: rails, marks, tooling holes, mouse-bite tabs. Board itself unchanged.
import sys;sys.path.append("/work/pylib")
import pcbnew as p,json,math,sys
from shapely.geometry import Polygon,Point,LineString,MultiPoint,box
from shapely.ops import unary_union
S='/work/jlc13/r13.kicad_pcb';D='/work/jlc13/panel.kicad_pcb'
b=p.LoadBoard(S);c=p.VECTOR2I_MM(130,100)
def outline(b):
    s=p.SHAPE_POLY_SET();b.GetBoardPolygonOutlines(s,False);o=s.Outline(0)
    return Polygon([(o.CPoint(i).x/1e6,o.CPoint(i).y/1e6) for i in range(o.PointCount())])
A=float(sys.argv[1]);a=p.EDA_ANGLE(A,p.DEGREES_T)
for L in(b.GetFootprints(),b.GetTracks(),b.GetDrawings(),b.Zones()):
    for i in list(L):i.Rotate(c,a)
P=outline(b);x0,y0,x1,y1=P.bounds;print('board',x1-x0,y1-y0)
G=2.;R=5.;E=0.
X0,X1,Y0,Y1=x0-G-R,x1+G+R,y0-E,y1+E
rect=box(X0,Y0,X1,Y1);ch=P.buffer(G,quad_segs=32)
waste=rect.difference(ch);waste=unary_union([g for g in getattr(waste,'geoms',[waste]) if g.area>30])
print('panel %.2f x %.2f, waste pieces %s'%(X1-X0,Y1-Y0,[round(g.area) for g in getattr(waste,'geoms',[waste])]))
hull={}
for f in b.GetFootprints():
    pts=[]
    for q in f.Pads():
        bb=q.GetEffectivePolygon(p.F_Cu if not f.IsFlipped() else p.B_Cu,p.ERROR_INSIDE)
        o=bb.Outline(0);pts+=[(o.CPoint(i).x/1e6,o.CPoint(i).y/1e6) for i in range(o.PointCount())]
    if f.GetReference()[0]=='Q':
        o=f.GetPosition();r=math.radians(-f.GetOrientationDegrees())
        pts+=[(o.x/1e6+u*math.cos(r)-v*math.sin(r),o.y/1e6+u*math.sin(r)+v*math.cos(r)) for u in(-5.15,5.15) for v in(-5.05,5.05)]
    if len(pts)>2:hull[f.GetReference()]=MultiPoint(pts).convex_hull
    if f.GetReference()[0]=='C' and 'CP_' in f.GetFPIDAsString():hull.pop(f.GetReference(),None)
parts={k:g for k,g in hull.items() if k[0]!='H'}
print('parts nearest a railless end',sorted((round(min(g.bounds[1]-Y0,Y1-g.bounds[3]),2),k) for k,g in parts.items())[:5])
L=P.exterior;N=int(L.length*2);cand=[]
for i in range(N):
    t=i/2;q=L.interpolate(t);
    if q.distance(waste)>G+.15:continue
    seg=[L.interpolate((t+d)%L.length) for d in(-2.5,2.5)]
    if max(s.distance(waste) for s in seg)>G+.4:continue
    w=[L.interpolate((t+d)%L.length) for d in(-3.6,-2.6,2.6,3.6)]
    if q.y<Y0+5 or q.y>Y1-5:continue
    an=[math.atan2(v.y-u.y,v.x-u.x) for u,v in(w[:2],w[2:])]
    if abs((an[1]-an[0]+math.pi)%(2*math.pi)-math.pi)>math.radians(24):continue
    d,k=min((g.distance(q),k) for k,g in parts.items());cand.append((round(d,2),t,k,round(q.x,1),round(q.y,1)))
sel=[]
for z in sorted(cand,reverse=True):
    if all(min(abs(z[1]-s[1]),L.length-abs(z[1]-s[1]))>float(sys.argv[2]) for s in sel):sel.append(z)
print(L.length,sel)
json.dump(dict(sel=sel),open('/work/jlc13/sel.json','w'))
if len(sys.argv)<4:sys.exit()
use=[s for s in sel if s[0]>=float(sys.argv[3])]
tabs=[];holes=[]
for d,t,*_ in use:
    line=LineString([L.interpolate((t+k/4)%L.length) for k in range(-10,11)])
    q=L.interpolate(t);e=L.interpolate((t+.1)%L.length);nx,ny=(e.y-q.y)*10,-(e.x-q.x)*10
    if P.contains(Point(q.x+nx*.3,q.y+ny*.3)):nx,ny=-nx,-ny
    # square tab reaching from inside the board to the waste
    u=(e.x-q.x)*10,(e.y-q.y)*10
    tabs.append(Polygon([(q.x+u[0]*s+nx*r,q.y+u[1]*s+ny*r) for s,r in((-2.5,-1.0),(2.5,-1.0),(2.5,G+.6),(-2.5,G+.6))]).difference(P.buffer(-.01)))
    holes+=[L.interpolate((t+k*.8)%L.length) for k in range(-3,4)]
full=unary_union([P,waste]+[z.buffer(.01) for z in tabs]).buffer(0)
cut=rect.difference(full);ex=cut.difference(cut.buffer(-.98,quad_segs=32).buffer(.981,quad_segs=32))
near=unary_union([L.interpolate(t).buffer(4.6) for d,t,*_ in use])
full=unary_union([full,ex.intersection(near).buffer(.003)]).buffer(0)
if full.geom_type!='Polygon':full=max(full.geoms,key=lambda g:g.area)
assert abs(full.difference(rect.buffer(.01)).area)<.01
assert full.geom_type=='Polygon',full.geom_type
print('tabs',len(use),'cutouts',len(full.interiors),'mass box',full.bounds)
for d in list(b.GetDrawings()):
    if d.GetLayer()==p.Edge_Cuts:b.Delete(d)
for r in[full.exterior,*full.interiors]:
    q=list(Polygon(r).simplify(.004).exterior.coords)
    for u,v in zip(q,q[1:]):
        s=p.PCB_SHAPE(b);s.SetShape(p.SHAPE_T_SEGMENT);s.SetLayer(p.Edge_Cuts);s.SetWidth(p.FromMM(.05));s.SetStart(p.VECTOR2I_MM(*u));s.SetEnd(p.VECTOR2I_MM(*v));b.Add(s)
def fp(ref,x,y,kind):
    f=p.FOOTPRINT(b);f.SetReference(ref);f.Reference().SetVisible(False);f.Value().SetVisible(False);f.SetPosition(p.VECTOR2I_MM(x,y))
    f.SetAttributes(p.FP_BOARD_ONLY|p.FP_EXCLUDE_FROM_POS_FILES|p.FP_EXCLUDE_FROM_BOM)
    q=p.PAD(f);f.Add(q);q.SetPosition(p.VECTOR2I_MM(x,y));q.SetShape(p.PAD_SHAPE_CIRCLE)
    if kind in('F','B'):
        q.SetAttribute(p.PAD_ATTRIB_SMD);q.SetSize(p.VECTOR2I_MM(1,1));l=p.LSET();l.AddLayer(p.F_Cu if kind=='F' else p.B_Cu);l.AddLayer(p.F_Mask if kind=='F' else p.B_Mask);q.SetLayerSet(l);q.SetLocalSolderMaskMargin(p.FromMM(.5))
    else:
        q.SetAttribute(p.PAD_ATTRIB_NPTH);q.SetSize(p.VECTOR2I_MM(kind,kind));q.SetDrillSize(p.VECTOR2I_MM(kind,kind));l=p.LSET.AllCuMask();l.AddLayer(p.F_Mask);l.AddLayer(p.B_Mask);q.SetLayerSet(l)
    b.Add(f)
marks=[(X0+3.85,Y0+12),(X1-3.85,Y0+12),(X0+3.85,Y1-12),(X1-3.85,Y1-20)]
tool=[(X0+3,Y0+5),(X1-3,Y0+5),(X0+3,Y1-5),(X1-3,Y1-5)]
for i,(x,y) in enumerate(marks,1):
    assert full.contains(Point(x,y).buffer(1.0)),(i,'mark off rail')
    fp(f'FT{i}',x,y,'F');fp(f'FB{i}',x,y,'B')
for i,(x,y) in enumerate(tool,1):
    assert full.buffer(-1).contains(Point(x,y).buffer(.99)),(i,'hole too near an edge');fp(f'TH{i}0',x,y,2.0)
for i,h in enumerate(holes):fp(f'MB{i}',h.x,h.y,.5)
def txt(s,x,y,l):
    t=p.PCB_TEXT(b);t.SetText(s);t.SetLayer(l);t.SetTextSize(p.VECTOR2I_MM(1.2,1.2));t.SetTextThickness(p.FromMM(.18));t.SetPosition(p.VECTOR2I_MM(x,y));t.SetTextAngle(p.EDA_ANGLE(90,p.DEGREES_T));t.SetMirrored(l==p.B_SilkS);b.Add(t)
ym=(Y0+Y1)/2
txt('BBSHD POWER R13 PANEL',X0+2.2,ym,p.F_SilkS);txt('BBSHD POWER R13 PANEL',X0+2.2,ym,p.B_SilkS);txt('JLCJLCJLCJLC',X1-2.2,ym,p.F_SilkS)
b.GetDesignSettings().SetAuxOrigin(p.VECTOR2I_MM(X0,Y1))
p.SaveBoard(D,b,True)
json.dump(dict(full=[list(full.exterior.coords)]+[list(r.coords) for r in full.interiors],use=use,X=(X0,Y0,X1,Y1),marks=marks,tool=tool,holes=[(h.x,h.y) for h in holes]),open('/work/jlc13/panel.json','w'))
