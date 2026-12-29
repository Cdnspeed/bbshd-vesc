from pc import *
import copy

for _n in('SJ4','SJ5'):P[_n]=dict(side='B',cy=[[-1.55,-.95],[1.55,-.95],[1.55,.95],[-1.55,.95]],pads=[dict(n=str(i+1),c=[1.3*(i-.5),0],net='') for i in range(2)])
P['D201']=copy.deepcopy(P['D109'])
for q in P['D201']['pads']:q['net']={'1':'+3.3V VCC','2':'KEY SIGNAL'}[q['n']]
if __name__=='__main__':
    D=json.load(open('pl901.json'));print(D['SJ3'],D['R116'],D['C107'],D['R202'],[P['D201']['pads']],D['D109'])
    def go(n,t,R,sds=(1,),c=.42,k=6,step=.25):
        o=[]
        for s in sds:
            O=shapely.union_all([g(m,*D[m]) for m in D if m[0]!='H' and D[m][3]==s]+[fix.buffer(-.0)])
            for a in(0,90,180,270):
                for i in range(-int(R/step),int(R/step)+1):
                    for j in range(-int(R/step),int(R/step)+1):
                        x,y=t[0]+i*step,t[1]+j*step;q=g(n,x,y,a,s)
                        if n[0]=='S':q=q.buffer(.3)
                        if ins.contains(q) and q.distance(O)>=c:o.append((round(math.dist((x,y),t),2),x,y,a,s))
        o.sort();print(n,len(o),o[:k]);return o
    a=go('SJ4',(143,75.75),14)
    if a:D['SJ4']=list(a[0][1:])
    go('D201',(116,79),24,(0,1))
    pic({k:v for k,v in D.items()},'r4.png',(124,150),(62,86))
