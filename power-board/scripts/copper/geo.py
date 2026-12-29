import sys;sys.path.insert(0,'/tmp/w13');from lib import *
import math
from shapely.geometry import *
from shapely.ops import polygonize,unary_union
from shapely import affinity as af
def load(p):return parse(open(p,encoding='utf8').read())
def arc(a,m,b,n=40):
    (x1,y1),(x2,y2),(x3,y3)=a,m,b
    d=2*(x1*(y2-y3)+x2*(y3-y1)+x3*(y1-y2))
    if abs(d)<1e-9:return [a,b]
    ux=((x1*x1+y1*y1)*(y2-y3)+(x2*x2+y2*y2)*(y3-y1)+(x3*x3+y3*y3)*(y1-y2))/d
    uy=((x1*x1+y1*y1)*(x3-x2)+(x2*x2+y2*y2)*(x1-x3)+(x3*x3+y3*y3)*(x2-x1))/d
    r=math.hypot(x1-ux,y1-uy);A,M,B=[math.atan2(y-uy,x-ux) for x,y in(a,m,b)]
    s=(B-A)%(2*math.pi)
    if (M-A)%(2*math.pi)>s:s-=2*math.pi
    return [a]+[(ux+r*math.cos(A+s*i/n),uy+r*math.sin(A+s*i/n)) for i in range(1,n)]+[b]
def outline(t,layer='Edge.Cuts',snap=2):
    L=[];C=[]
    def p(l,k):return tuple(round(float(v),snap) for v in g(l,k)[0][1:3])
    for l in g(t,'gr_line'):
        if g(l,'layer')[0][1]==layer:L.append(LineString([p(l,'start'),p(l,'end')])) if p(l,'start')!=p(l,'end') else 0
    for l in g(t,'gr_arc'):
        if g(l,'layer')[0][1]==layer:
            q=arc(p(l,'start'),p(l,'mid'),p(l,'end'));L.append(LineString(q))
    for l in g(t,'gr_circle'):
        if g(l,'layer')[0][1]==layer:
            c=p(l,'center');e=p(l,'end');C.append(Point(c).buffer(math.dist(c,e)))
    P=sorted(polygonize(unary_union(L)),key=lambda x:-x.area)
    return (P[0] if P else None),P,C
def xf(at,u,v):
    th=math.radians(at[2]);return at[0]+u*math.cos(th)+v*math.sin(th),at[1]-u*math.sin(th)+v*math.cos(th)
def at(f):
    a=[float(v) for v in g(f,'at')[0][1:]];return a if len(a)>2 else a+[0]
def court(f):
    a=at(f);L=[]
    for l in g(f,'fp_line')+g(f,'fp_arc')+g(f,'fp_circle')+g(f,'fp_poly')+g(f,'fp_rect'):
        if 'CrtYd' in g(l,'layer')[0][1]:
            for k in('start','mid','end'):
                for q in g(l,k):L.append(xf(a,float(q[1]),float(q[2])))
            for q in g(l,'pts'):
                for z in g(q,'xy'):L.append(xf(a,float(z[1]),float(z[2])))
            if l[0]=='fp_circle':
                c=[float(z) for z in g(l,'center')[0][1:]];e=[float(z) for z in g(l,'end')[0][1:]]
                return Point(xf(a,*c)).buffer(math.dist(c,e))
    return MultiPoint(L).convex_hull if L else Point(a[:2]).buffer(.01)
def pads(f):
    a=at(f);return {p[1]:xf(a,float(g(p,'at')[0][1]),float(g(p,'at')[0][2])) for p in g(f,'pad')}
S='reference folder/VESC Shrimp/'
AMP=S+'VESC Shrimp_AMPLIFIER/VESC Shrimp_AMPLIFIER.kicad_pcb';BR=S+'VESC Shrimp_BRAIN/VESC Shrimp_BRAIN.kicad_pcb';MY='BBSHD-Power-M600/BBSHD-Power-M600.kicad_pcb'
