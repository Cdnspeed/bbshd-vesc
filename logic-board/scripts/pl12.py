import json,copy,math
import pl11
from pl11 import P,g,ins,pad,pic
import shapely
from shapely.geometry import Point,box
from cfg9 import HN
D=json.load(open('/root/w/pl1102.json'))
P['U104']=copy.deepcopy(P['U103']);P['D202']=dict(side='B',cy=[[-3.3,-1.42],[3.3,-1.42],[3.3,1.42],[-3.3,1.42]],pads=[dict(n='1',net='',c=[-2,0],box=[-3.25,-.9,-.75,.9]),dict(n='2',net='',c=[2,0],box=[.75,-.9,3.25,.9])]);P['R211']=copy.deepcopy(P['R201']);P['R212']=copy.deepcopy(P['R35'])
P['D203']=copy.deepcopy(P['D115']);P['R213']=copy.deepcopy(P['R35'])
P['C206']=copy.deepcopy(P['C5']);P['C207']=copy.deepcopy(P['C107'])
P['SJ7']=copy.deepcopy(P['SJ3']);P['SJ6']=copy.deepcopy(P['SJ4'])
fix=shapely.union_all([Point(v).buffer(1.35) for v in HN.values()]+[Point(pl11.k2f(*p['c'])).buffer(1.2) for p in json.load(open('/root/w/g1102.json'))['pads'] if p['r'] in('JM','JM1','JP','JP1')])
def go(n,t,R,sds=(0,),c=.35,k=4,step=.25,angs=(0,90,180,270)):
    o=[]
    for s in sds:
        O=shapely.union_all([g(m,*D[m]) for m in D if m[0]!='H' and D[m][3]==s and m!=n]+[fix])
        for a in angs:
            for i in range(-int(R/step),int(R/step)+1):
                for j in range(-int(R/step),int(R/step)+1):
                    x,y=t[0]+i*step,t[1]+j*step;q=g(n,x,y,a,s)
                    if n[:2]=='SJ':q=q.buffer(.3)
                    if ins.contains(q) and q.distance(O)>=c:o.append((round(math.dist((x,y),t),2),x,y,a,s))
    o.sort();print(n,len(o),o[:k]);return o

if __name__=='__main__':
    for n,t,sd,an in(('U104',(147.4,64.0),0,(0,)),('C206',(144.6,63.6),0,(90,270)),('D203',(150.4,62.8),0,(90,270)),('R212',(150.2,65.1),0,(270,90)),('R213',(150.9,68.4),0,(90,270)),('D202',(147.8,63.6),1,(0,180)),('C207',(150.3,68.4),1,(90,)),('SJ7',(127.25,72.25),1,(0,180)),('R211',(155,87.5),1,(0,180)),('SJ6',(155,90.0),1,(0,180))):
        o=go(n,t,6 if n!='D202' else 2.5,(sd,),angs=an,k=1,c=.3 if n!='D202' else .25,step=.25 if n!='D202' else .05);D[n]=list(o[0][1:]);print({q['n']:[round(v,2) for v in pad(n,*D[n],q['n'])] for q in P[n]['pads']})
    json.dump(D,open('/root/w/pl1203.json','w'));pic(D,'/root/w/r9.png',(138,166),(60,100))
