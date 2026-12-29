import json,sys,math
f='/root/w/'+sys.argv[1];R=json.load(open(f))
c=(104.58,105.82);dx,dy=.0015,.003;pts=[]
for t in R['tracks']:
    if t[0]=='THROTTLE SIGNAL' and t[1]=='B.Cu' and abs(math.dist(t[3],t[4])-1.1314)<.002 and min(math.dist(t[3],c),math.dist(t[4],c))<1.2:pts+=[tuple(t[3]),tuple(t[4])]
n=0
for t in R['tracks']:
    if t[0]!='THROTTLE SIGNAL':continue
    for i in(3,4):
        if any(math.dist(t[i],p)<1e-4 for p in pts):t[i]=[t[i][0]+dx,t[i][1]+dy];n+=1
print('nudge2',len(pts),n);json.dump(R,open(f,'w'))
