from pj import *
import se3
R=run('A','GL');As,Ag=R['As'],R['Ag'];hp,pw,ph,cw,ch=SZ8;C=crt.buffer(.05).union(KO);B0=[]
gv=(106.58,95.61);oth=forb('GL_A',B,0)
print('=====')
for x in np.arange(107,110.5,.1):
    for y in np.arange(93,98,.1):
        for a in range(0,360,10):
            u=(math.cos(math.radians(a)),math.sin(math.radians(a)));c=(x,y);pg=(x-hp*u[0],y-hp*u[1]);ps=(x+hp*u[0],y+hp*u[1])
            if math.dist(pg,gv)>2.4:continue
            P=rect(ps,pw,ph,a);G=rect(pg,pw,ph,a);e=min(OUTL.exterior.distance(P),OUTL.exterior.distance(G))
            if e<.68 or C.intersects(rect(c,cw,ch,a)) or not As.contains(P) or not Ag.contains(G):continue
            if not R['SB'].contains(Point(ps)):continue
            L=LineString([gv,pg]).buffer(.2);t=min([q.distance(L) for q in oth])
            if t<.22:continue
            q=rect(c,2.8,1.4,a);g=gap('A',q);B0.append((min(min(g),9),g,round(e,2),round(t,2),(round(x,2),round(y,2)),a,round(math.dist(pg,gv),2)))
B0.sort(key=lambda t:-t[0]+.2*t[6]);print(len(B0));[print(t) for t in B0[:14]]
gvs=gv
