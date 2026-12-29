from pg import *
b=load(R9+'pcb');OUTL,_,_=outline(b,snap=4);inn=OUTL.buffer(-2)
I={};fets=[]
for j,a in enumerate(PC):
    for s in(1,0,-1):
        fets.append((j,rec(a,s*PI_-3.55,s*PI_+3.55,YI-4.55,YI+4.55)));fets.append((j,rec(a,s*PO-4.55,s*PO+4.55,YO-3.55,YO+3.55)))
print('edge margin',round(min(OUTL.exterior.distance(p) if OUTL.contains(p) else -1 for _,p in fets),2),'phase gap',round(min(p.distance(q) for i,p in fets for k,q in fets if i!=k),2))
sc=[POL(PC[2]-PER/2,SCR),POL(PC[1]-PER/2,SCR),POL(PC[0]-PER/2,SCR),POL(PC[0]+PER/2,SCR)];print('screws',[tuple(round(v,1) for v in p) for p in sc],'to fet',[round(min(Point(p).distance(q) for _,q in fets),2) for p in sc],'edge',[round(OUTL.exterior.distance(Point(p)),1) for p in sc])
cans=[Point(W(a,s*6.45,CANY)) for a in PC for s in(1,-1)];print('cans',[(round(c.x,1),round(c.y,1)) for c in cans],'edge',[round(OUTL.exterior.distance(c)-6.25,2) if OUTL.contains(c) else -9 for c in cans],'screw-can',round(min(Point(p).distance(c) for p in sc for c in cans)-6.25,2))
for a in PC:
    pp=rec(a,-5.7,5.7,20.85,26.95);print('pad edge',round(OUTL.exterior.distance(pp),2) if OUTL.contains(pp) else OUTL.exterior.distance(pp))
