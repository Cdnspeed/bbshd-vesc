from pl10 import *
import copy
def dup(n,o,**nets):
    P[n]=copy.deepcopy(P[o])
for i in range(205,211):P['R%d'%i]=copy.deepcopy(P['R35'])
for i in(202,203,204,205):P['C%d'%i]=copy.deepcopy(P['C5'])
P['R109']=copy.deepcopy(P['R109']);
P['L102']['cy']=[[-3.75,-3.4],[3.75,-3.4],[3.75,3.4],[-3.75,3.4]]
for q,s in zip(P['L102']['pads'],(-1,1)):q['c']=[s*2.85,0];q['box']=[s*2.85-1,-1.75,s*2.85+1,1.75]
D=json.load(open('pl1001.json'))
for r in('D101','D102'):D.pop(r)
if __name__=='__main__':
    for a in(0,90,180,270):print('U103',a,[(k,[round(v,2) for v in pad('U103',0,0,a,0,k)]) for k in '123456'])
    for n in('R35','C5','C108','L102'):
        for a in(0,90,180,270):print(n,a,D.get(n,[0,0,0,0])[3],[(k,[round(v,2) for v in pad(n,0,0,a,D.get(n,[0,0,0,0])[3],k)]) for k in '12'])
