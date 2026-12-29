import pickle,sys;sys.path.insert(0,'/tmp/w13');import numpy as np
from shapely.geometry import *;from shapely.ops import unary_union
R1=pickle.load(open('/tmp/w13/r2.pkl','rb'))[0]
for a in 'ABC':
    h,l=[unary_union([LineString([s[1],s[2]]) for s in R1['SHUNT %s '%k+a][0]]) for k in('HIGH','LOW')]
    d=[l.distance(g_.interpolate(t,True)) for g_ in getattr(h,'geoms',[h]) for t in(0,.5,1)]
    print(a,'high',round(h.length),'low',round(l.length),'max apart',round(max(d),2),'loop area mm2 ~',round(sum(g_.length*l.distance(g_.interpolate(.5,True)) for g_ in getattr(h,'geoms',[h])),1))
