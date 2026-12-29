import ezdxf;from base import *
D=ezdxf.readfile('/mnt/project-files/BBSHD CAD/Controller footprint.dxf');G={}
from ezdxf.path import make_path
for e in D.modelspace():
    if e.dxftype()=='LWPOLYLINE':
        G[e.dxf.layer]=Polygon([(v.x+259.86,302.21-v.y) for v in make_path(e).flattening(.02)]).buffer(0)
    if e.dxftype()=='ARC':print('arc c',e.dxf.center.x+259.86,302.21-e.dxf.center.y,e.dxf.radius)
if __name__=='__main__':
    for n,p in G.items():
        print(n,round(p.area),'board outside',round(B.difference(p).area,2),[round(x,1) for x in p.bounds])
        print({a:[tuple(round(math.dist(H,c),1) for c in s.coords) for s in getattr(q,'geoms',[q]) if not s.is_empty] for a in range(-20,220,20) for q in [LineString([H,H+70*np.array([math.cos(math.radians(a)),-math.sin(math.radians(a))])]).intersection(p)]})
