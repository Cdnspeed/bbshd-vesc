# hand-laid parallel trace groups: every lane follows the MOSFET rows at a constant distance, all lanes of a group bend on the same line
import math,numpy as np
from pg import W,POL,PC,PCO,PER
from shapely.geometry import *
from shapely.ops import unary_union
I2,I3='In2.Cu','In3.Cu';A,B,C=PC;P_=.8
u=lambda a:(np.array([-math.cos(math.radians(a)),math.sin(math.radians(a))]))
def corner(a1,y1,a2,y2):   # where line y1 of phase a1 meets line y2 of phase a2
    p,q=np.array(W(a1,0,y1)),np.array(W(a2,0,y2));d,e=u(a1),u(a2);t=np.linalg.solve(np.array([d,-e]).T,q-p);return tuple(p+t[0]*d)
def isect(p,d,q,e):t=np.linalg.solve(np.array([d,-np.array(e)]).T,np.array(q)-np.array(p));return tuple(np.array(p)+t[0]*np.array(d))
GHY,GLY,R1Y,R2Y=39.1,31.35,34.75,35.55
s2=math.sqrt(2);BUS={};K1=88.35;  # 45 degree leg of the GH group clears screw H1
def add(net,l,pts,w,vias):BUS[net]=dict(l=l,w=w,pts=[tuple(map(float,p)) for p in pts],vias=[tuple(map(float,v)) for v in vias])
G1,G2,GLV=1.21,-9.61,23.8;tapH=lambda a:[W(a,-3.3,GHY),W(a,3.3,GHY),W(a,3.3,46.48)];G2V={A:(G2,28.8),B:(G2,28.8),C:(G2,31.0)};tapL=lambda a:[W(a,G1,GLV),W(a,*G2V[a])]
dropH=lambda a:[('In4.Cu',[W(a,3.3,46.48),W(a,3.3,GHY)])];dropL=lambda a:[(I2,[W(a,G1,GLY),W(a,G1,GLV)]),(I2,[W(a,G2V[a][0],GLY),W(a,*G2V[a])])]
# ---- high-side gates
base=14.75                      # y - x of the 45 degree leg of GH_A
def leg(y,k):                   # end of the row line, then 45 degrees
    return isect(W(A,0,y),u(A),(0,base+k*P_*s2),(1,1))
def at45x(k,x):return (x,x+base+k*P_*s2)
def at45y(k,y):return (y-base-k*P_*s2,y)
add('GH_A',I2,[W(A,-3.3,GHY),leg(GHY,0),at45y(0,109.2),(106.5,109.2)],.4,tapH(A)+[(106.5,109.2)])
add('GH_B',I2,[W(B,-3.3,GHY),corner(B,GHY,A,GHY+P_),leg(GHY+P_,1),at45y(1,114.0),(99.95,114.0)],.4,tapH(B)+[(99.95,114.0)])
add('GH_C',I2,[W(C,-3.3,GHY),corner(C,GHY,B,GHY+P_),corner(B,GHY+P_,A,GHY+2*P_),leg(GHY+2*P_,2),at45x(2,92.65),(92.65,116.75)],.4,tapH(C)+[(92.65,116.75)])
# ---- low-side gates
up=lambda a,y1:[W(a,G2,GLY),W(a,8.4,GLY),W(a,8.4+y1-GLY,y1)]
add('GL_A',I2,[W(A,G2,GLY),W(A,8.3,GLY)],.4,[W(A,8.3,GLY)]+tapL(A))
add('GL_B',I2,up(B,R1Y)+[corner(B,R1Y,A,R1Y),W(A,11.7,R1Y)],.4,tapL(B)+[W(A,11.7,R1Y)])
for _p,_a in zip('AB',(A,B)):BUS['GL_'+_p]['more']=dropL(_a)
add('GL_C',I2,up(C,R2Y)+[corner(C,R2Y,B,R2Y),corner(B,R2Y,A,R2Y),W(A,11.9,R2Y)],.4,tapL(C)+[W(A,11.9,R2Y)])
BUS['GL_C']['more']=dropL(C)
for _p,_a in zip('ABC',PC):BUS['GH_'+_p]['more']=dropH(_a)
# ---- current sense: HIGH on In2 straight above LOW on In3
RS=dict(A=21.28,B=21.88,C=22.48)
def arc(r,a0,a1):n=max(2,int(abs(a1-a0)/4.5)+1);return [POL(a,r) for a in np.linspace(a0,a1,n)]
SENSE={}   # via positions at the shunts, filled by gr.py
def sense(esc):
    for k,p in enumerate('ABC'):
        r=RS[p];x=130-r
        for h,l in(('HIGH',I2),('LOW',I3)):
            n=f'SHUNT {h} {p}';v=esc[n][1];av=math.degrees(math.atan2(130-v[0],100-v[1]))
            hx,hy=((106.75,119.45),(104.95,120.472),(103.25,121.394))[k] if h=='HIGH' else ((107.65,121.35),(105.85,122.372),(104.05,123.394))[k]
            s=hx+hy;P=[(hx,hy),(x,s-x)]
            if p=='C':P+=arc(r,90,-49)+([POL(av+3.2,math.dist(v,(130,100))-.7),POL(av+1.2,math.dist(v,(130,100))-.7)] if h=='LOW' else [])+[v]
            elif h=='HIGH':P+=arc(r,90,av+2)+[v]
            else:P+=arc(r,90,av+7.5)+arc({'A':20.71,'B':20.83}[p],av+5.2,av+.6)+[v]
            add(n,l,P,.2,[(hx,hy),v])
# ---- 12 V supply: same arc as the sense group, then parallel to the MOSFET rows of phase C
def supply():
    r=22.48;x=130-r;a_end=math.degrees(math.atan2(*[(130-W(C,6.4,22.5)[0]),(100-W(C,6.4,22.5)[1])]))
    v0=(x-1.9,106.6);v1=W(C,6.4,22.5);v2=W(C,6.4,31.8);v3=W(PCO[2],-21.55,38.1)
    BUS['+12V']=dict(l='In4.Cu',w=.4,pts=[v0,(x,104.7)]+arc(r,90,a_end+1.5)+[v1,v2,W(C,-10.4,31.8),W(PCO[2],-13.0,31.8),W(PCO[2],-19.3,38.1),v3],vias=[v0,v3])
supply()
def segs(net):b=BUS[net];return [(l,tuple(p),tuple(q),b['w']) for l,P in [(b['l'],b['pts'])]+b.get('more',[]) for p,q in zip(P,P[1:]) if math.dist(p,q)>.01]
SW=.58
RET=lambda n:'SH_'+n[-1] if n[:2]=='GH' else 'GND'
def copper():
    o=[]
    for n,b in BUS.items():
        for l_,P in b.get('more',[]):o.append((n,[l_],LineString(P).buffer(b['w']/2)))
        L=LineString(b['pts']);o.append((n,[b['l']],L.buffer(b['w']/2)));o+=[(n,None,Point(v).buffer(.25)) for v in b['vias']]
        if n[:2] in('GH','GL'):o.append((RET(n),[I3],unary_union([L]+[LineString(P) for l_,P in b.get('more',[]) if l_==I2]).buffer(SW/2)))
    return o
