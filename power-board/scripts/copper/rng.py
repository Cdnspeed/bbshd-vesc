import sys;sys.path.insert(0,'/tmp/w13');sys.argv=['x','206','102.3,123.7']
from lob import *
fs=OUTL.buffer(-1).difference(unary_union([x.buffer(.5) for x in back+sc]))
for y in np.arange(3,28,1.):
    l=LineString([wo((x,y)) for x in(-25,25)]).intersection(fs);print(y,[[round(fr(q)[0],1) for q in z.coords] for z in getattr(l,'geoms',[l])])
