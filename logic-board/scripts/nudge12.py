import json,math,sys;sys.path.insert(0,'/root/w');from frame import *
f=sys.argv[1];R=json.load(open(f));c=f2k(116.7,74.4);c1=f2k(116.703,74.397);k=w=v=0
for t in R['tracks']:
    if t[0]=='Net-(SJ1-B)' and t[1]=='F.Cu':
        for i in(3,4):
            if math.dist(t[i],c)<.003:t[i]=list(c1);k+=1
    if t[0]=='+5V' and t[1]=='B.Cu':
        a,b=k2f(*t[3]),k2f(*t[4])
        if min(a[0],b[0])>140.8 and max(a[1],b[1])<65.3:t[2]=.5;w+=1
o=(97.86,86.24)
q=min((z for z in R['vias'] if z[0]=='+3.3V VCC'),key=lambda z:math.dist(z[1:],o));print(q);n=(q[1]+0.0055,q[2]+-0.002);p=q[1:]
for t in R['tracks']:
    if t[0]=='+3.3V VCC':
        for i in(3,4):
            if math.dist(t[i],p)<1e-4:t[i]=list(n);v+=1
q[1],q[2]=n;print(k,w,v);json.dump(R,open(f,'w'))
