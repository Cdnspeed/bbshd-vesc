from place import *
import pickle
rg=np.random.default_rng(3);BI=B.buffer(-.15)
cer=[(n,q) for n,q in part.items()]
ch=Polygon([(-6.5,-6.5),(6.5,-6.5),(6.5,4.0),(4.0,6.5),(-4.0,6.5),(-6.5,4.0)]) # chamfers on the + side
def cp(x,y,k):return translate(rotate(ch,k,origin=(0,0)),x,y)
out={}
for n1,n2 in(('C208','C209'),('C29','C207'),('C26','C210')):
    o=[d['capacitors'][n]['center'] for n in(n1,n2)]
    near=unary_union([q for n,q in cer if q.distance(Point(o[0]))<20 or q.distance(Point(o[1]))<20])
    scr=[Point(h).buffer(2.3) for h in SC]
    def f(v):
        a,b=cp(*v[:3]),cp(*v[3:]);c=5*(a.difference(BI).area+b.difference(BI).area)+5*a.buffer(.1).intersection(b.buffer(.1)).area
        for q in(a,b):c+=5*q.buffer(.1).intersection(near).area+5*sum(q.intersection(s).area for s in scr)
        for (x,y) in(v[:2],v[3:5]):
            g=LG.distance(Point(x,y))-6.5;c+=.6*max(0,.7-g)**2
        return c+.02*(math.dist(v[:2],o[0])+math.dist(v[3:5],o[1]))
    best=(9e9,)
    for t in range(12):
        v=np.array([*o[0],rg.uniform(0,360),*o[1],rg.uniform(0,360)]);c=f(v);s=1.
        for k in range(1600):
            w=v+rg.normal(size=6)*[.6,.6,25,.6,.6,25]*s*(rg.random(6)<.5);cw=f(w)
            if cw<c:v,c=w,cw
            s=max(.02,s*.9965)
        if c<best[0]:best=(c,v)
    c,v=best
    for i,n in enumerate((n1,n2)):
        out[n]=v[3*i:3*i+3];q=cp(*out[n]);p=Point(v[3*i],v[3*i+1]);print(n,'cost %.3f'%c,'moved %.2f'%p.distance(Point(o[i])),'V7 gap %.2f'%(LG.distance(p)-6.5),'outside',round(q.difference(B).area,2),'cer',round(q.intersection(near).area,2),'r %.1f'%math.dist(H,v[3*i:3*i+2]),flush=True)
    print('  pair overlap',round(cp(*v[:3]).intersection(cp(*v[3:])).area,2))
pickle.dump(out,open('cans.pkl','wb'))
