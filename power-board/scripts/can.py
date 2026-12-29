from base import *
import pickle,sys
b=pickle.load(open('sq.pkl','rb'))[1]
th=[b[0],b[0]-b[1],b[0]-b[1]-b[2]];tin,ri,to,ro=b[3:]
def fr(a,t,r):
    A=math.radians(a);return (130+t*math.sin(A)+r*math.cos(A),100+t*math.cos(A)-r*math.sin(A))
def rec(a,t,r,wt,wr):return Polygon([fr(a,t+x*wt/2,r+y*wr/2) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))])
def fets(L=L,W=WD):return [rec(a,s*tin,ri,W,L) for a in th for s in(-1,1)]+[rec(a,s*to,ro,L,W) for a in th for s in(-1,1)]
if __name__=='__main__':
    sys.path.insert(0,'/tmp/w12');from cu import F as FP,court,at
    print(th,b[3:])
    ang=lambda n:(math.degrees(math.atan2(100-at(FP[n])[1],at(FP[n])[0]-130))%360,math.dist(H,at(FP[n])[:2]))
    fix=[n for n in FP if (n in('JP','JM','H11','H12','F101','D110') or (n[0] in 'RCIUD' and court(FP[n]).area<60 and 187<ang(n)[0]<300))]
    ob=unary_union([court(FP[n]) for n in fix]);print(len(fix))
    M=unary_union(fets()).buffer(.3)
    pr=1.1
    res=[]
    for soft in(0,1):
      o=ob if soft==0 else unary_union([court(FP[n]) for n in('JP','JM','H11','H12')])
      pts=[]
      for x in np.arange(78,184,.75):
        for y in np.arange(48,136,.75):
          r=math.dist(H,(x,y))
          if r>44.5:continue
          c=Point(x,y)
          if min(math.hypot(*(SC[i]-[x,y])) for i in range(4))<6.25+2.0:continue
          if B.boundary.distance(c)<4.0 or not B.contains(c) or c.buffer(6.4).intersection(o).area>.05:continue
          for k in range(0,180,15):
            u=2.5*np.array([math.cos(math.radians(k)),math.sin(math.radians(k))])
            q=[Point(x+u[0],y+u[1]),Point(x-u[0],y-u[1])]
            if all(B.boundary.distance(z)>pr+.6 and M.distance(z)>pr for z in q):pts.append((x,y,k));break
      # greedy max set
      best=[]
      rg=np.random.default_rng(1);P_=np.array(pts)
      if len(P_):
       for t in range(300):
        s=[]
        for i in rg.permutation(len(P_)):
            if all(math.hypot(*(P_[i,:2]-P_[j,:2]))>12.9 for j in s):s.append(i)
        if len(s)>len(best):best=s
      print('driver parts',('stay','move')[soft],'spots',len(P_),'max cans',len(best),[(P_[i].tolist(),round(math.degrees(math.atan2(100-P_[i,1],P_[i,0]-130))%360),round(math.dist(H,P_[i,:2]),1)) for i in best])
