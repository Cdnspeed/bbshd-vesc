from loc import *
AL=dict(A=163.85,B=109.35,C=54.85)
sq=lambda a,t,r,wt,wr:rec(a,t,r,wt,wr)
v7=json.load(open('/mnt/project-files/BBSHD-Logic-V7/Logic board interface V7.json'));LG=Polygon(v7['logic_outline'])
part={}      # B side
moved=set()
for n,f in FP.items():
    if n[0]in'Q' or n in('H1','H2','H3','H4') or n[:4]=='C211'[:4]:continue
    q=court(f)
    if q.area>100 and n[0]=='C':continue
    if n in('R201','R202','R203','C211','C212','C213','H8','H9','H10'):continue
    part[n]=q
WC={'A':'H8','B':'H9','C':'H10'};new={}
for i,(p,a) in enumerate(AL.items()):
    s=-1 if p=='C' else 1
    new[WC[p]]=sq(a,-s*1.0,27.55,9.5,6.1)
    new['R20%d'%(i+1)]=sq(a,s*7.75,29.55,7.8,3.8)
    new['C21%d'%(i+1)]=sq(a,s*12.8,29.5,2.1,4.4)
cans={}
CA=sorted(((math.degrees(math.atan2(100-v['center'][1],v['center'][0]-130))%360,n) for n,v in d['capacitors'].items()),reverse=True)
for (a1,n1),(a2,n2) in zip(CA[::2],CA[1::2]):
    m=(a1+a2)/2;h=max((a1-a2)/2,math.degrees(math.asin(13.4/2/43.9))) # body bases side by side
    for n,a in((n1,m+h),(n2,m-h)):cans[n]=(a,sq(a,0,43.9,13.0,13.0))
Q=fets();S_=[]; # pads on F: leads
T=[]
names=[p+'L%d'%k for p in'ABC' for k in(1,2)]+[p+'U%d'%k for p in'ABC' for k in(1,2)]
if __name__=='__main__':
    print('cans',{n:(round(a,1),round(B.exterior.distance(q) if B.contains(q) else -q.difference(B).area,2)) for n,(a,q) in cans.items()})
    al={**part,**new,**{n:q for n,(a,q) in cans.items()}}
    K=list(al)
    for i,x in enumerate(K):
        for y in K[i+1:]:
            if (x in new or x in cans or y in new or y in cans) and al[x].intersection(al[y]).area>.02:print('B clash',x,y,round(al[x].intersection(al[y]).area,2))
        if x in new or x in cans:
            for h in SC:
                if al[x].distance(Point(h))<2.2:print('screw close',x,round(al[x].distance(Point(h)),2))
    for n,(a,q) in cans.items():
        c=Point(fr(a,0,43.9));o=Point(d['capacitors'][n]['center']);print(n,'moved %.2f'%c.distance(o),'body gap to V7 now %.2f, was %.2f'%(LG.distance(c)-6.5,LG.distance(o)-6.5),'pair',min(round(q.distance(p),2) for m,(b_,p) in cans.items() if m!=n))
    # lower source pads vs phase pad on B
    for k,p in enumerate('ABC'):
        for s in(-1,1):
            sp=rec(th[k],s*tin,ri-8+1.2,9.2,2.4);print(p,s,'S pad to phase pad',round(sp.distance(new[WC[p]]),2),'edge pad',round(min(B.exterior.distance(Point(c)) for c in Q[2*k+(s>0)].exterior.coords),2))
    tip=[min(B.exterior.distance(Point(c)) for c in q.exterior.coords) for q in fets(15.2,9.2)];bod=[min(B.exterior.distance(Point(c)) for c in q.exterior.coords) for q in fets(10.6,10.3)]
    print('lead tip to edge',np.round(tip,2),'body to edge',np.round(bod,2))
    print('upper row screw etc',[round(min(q.distance(Point(h)) for q in Q),2) for h in SC])
