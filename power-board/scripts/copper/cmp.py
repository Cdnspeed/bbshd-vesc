import re,glob,json,math,numpy as np
from collections import Counter
from scipy.spatial import cKDTree as T
W='/tmp/kc/root/work/fab/'
for n in('orig','turned'):
    d=json.load(open(W+n+'.json'));print(n,'unconnected',len(d['unconnected_items']),Counter((v['severity'],v['type']) for v in d['violations']))
t=math.radians(-61)
def rot(a,s):  # gerber y up; centre (130,-100)
    d=a-[130,-100];return np.c_[d[:,0]*math.cos(s)-d[:,1]*math.sin(s),d[:,0]*math.sin(s)+d[:,1]*math.cos(s)]+[130,-100]
def pts(f):
    s=open(f).read();dr=f.endswith('.drl');x=[];X=Y=0
    for m in re.finditer(r'^(?:G0[123])?(?:X(-?[\d.]+))?(?:Y(-?[\d.]+))?(?:I-?\d+J-?\d+)?(D0[123]\*)?$',s,re.M):
        if not(m[1] or m[2]):continue
        k=1 if dr else 1e-6
        X=float(m[1])*k if m[1] else X;Y=float(m[2])*k if m[2] else Y;x.append((X,Y))
    return np.array(x) if x else np.zeros((0,2))
for f in sorted(glob.glob(W+'out/*.g*')+glob.glob(W+'out/*.drl')):
    if 'gbrjob' in f:continue
    a=pts(f.replace('/out/turned','/ref/orig'));b=pts(f)
    if not len(a) or not len(b):print(f.split('/')[-1],'points',len(a),len(b));continue
    r=min((max(T(b).query(rot(a,s))[0].max(),T(rot(a,s)).query(b)[0].max()),s) for s in(t,-t))
    print(f.split('/')[-1],'points',len(a),len(b),'worst mm',round(r[0],4),'size',np.ptp(b,0).round(2))
