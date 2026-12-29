from base import *
for a in range(-60,200,10):
    r=[];u=np.array([math.cos(math.radians(a)),-math.sin(math.radians(a))])
    seg=LineString([H,H+u*70]).intersection(B);print(a,[tuple(round(math.dist(H,c),1) for c in s.coords) for s in getattr(seg,'geoms',[seg])] if not seg.is_empty else None,end=' ')
v7=json.load(open('/mnt/project-files/BBSHD-Logic-V7/Logic board interface V7.json'));print(v7.keys())
