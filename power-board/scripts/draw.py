from canopt_ import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
plt.rcParams['font.family']=['Inter','DejaVu Sans']
M=lambda x,y:(130-x,100-y)
def dr(a,p,fc,ec='#333',z=2,al=1,lw=.8,ls='-'):
    for q in getattr(p,'geoms',[p]):a.fill(*zip(*[M(*c) for c in q.exterior.coords]),fc=fc,ec=ec,zorder=z,alpha=al,lw=lw,ls=ls)
f,ax=plt.subplots(1,2,figsize=(20,10.4),dpi=110);f.patch.set_facecolor('white')
f.text(.02,.955,'R11-TOLT: twelve 135 V MOSFETs, placement study',fontsize=24,weight='bold')
f.text(.02,.922,'Both views are from the motor side. No copper is routed yet. R11 is unchanged.',fontsize=14,color='#444')
VC,SHC,LSC='#e4572e','#5b8fd6','#d6a400'
def body(a,p,col,sD,axis,ghost=False):pass
def fet(a,phi,t,r,long_r,dsign,up):
    # long axis radial or tangential, dsign = direction of the drain end
    def R(u,v,wu,wv):return rec(phi,t+v,r+u,wv,wu) if long_r else rec(phi,t+u,r+v,wu,wv)
    dr(a,R(0,0,10.6,10.1),'#dcdcdc','#666',3)
    for k in range(8):
        v=(k-3.5)*1.2
        dr(a,R(dsign*6.7,v,2.4,.8),VC if up else SHC,'none',4)
        gate=(k==7);dr(a,R(-dsign*6.7,v*dsign*(1 if long_r else -1),2.4,.8),'#16a085' if gate else (SHC if up else LSC),'none',4)
    x,y=fr(phi,t,r);a.text(*M(x,y),'upper' if up else 'lower',ha='center',va='center',fontsize=9.5,zorder=6)
for a in ax:
    dr(a,B,'#eef1ec','#4a5a4a',0,lw=1.6)
    for h in SC:dr(a,Point(h).buffer(2),'white',z=9)
    a.set_xlim(-55,54);a.set_ylim(-40,53);a.set_aspect('equal');a.axis('off')
a=ax[0];a.set_title('MOSFET layer (on the cover side, seen through the board)',fontsize=15,loc='left')
for phi in th:
    for s in(-1,1):
        fet(a,phi,s*tin,ri,True,1,False);fet(a,phi,s*to,ro,False,s,True)
def lab(a,t,xy,to_):a.annotate(t,M(*xy),xytext=to_,fontsize=11.5,ha='center',va='center',zorder=20,bbox=dict(fc='white',ec='#888',boxstyle='round,pad=.35'),arrowprops=dict(arrowstyle='-',color='#333',lw=1.1))
lab(a,'Solder leads come to 1.3 mm\nfrom the inner edge',fr(th[1],-5,21.2),(-2,2))
lab(a,'Outer corners: body 1.7 mm,\nleads 1.5 mm from the edge',fr(th[0],-15.5,46),(43,-3) if 0 else (3,-14))
a.legend(handles=[Rectangle((0,0),1,1,fc=c,label=l) for c,l in((VC,'Battery +'),(SHC,'Phase'),(LSC,'Lower source, to the shunt'),('#16a085','Gate'))],loc='lower left',bbox_to_anchor=(0,.0),fontsize=11.5,frameon=False)
a=ax[1];a.set_title('Component side (facing the logic board)',fontsize=15,loc='left')
for q in fets(10.6,10.1):dr(a,q,'#e4e4e4','#b5b5b5',1)
WCOL=dict(H8='#e3b50f',H9='#2456c7',H10='#2f9e44')
for n,q in part.items():
    if n in('H11',):c='#e8590c'
    elif n=='H12':c='#222'
    elif n in('JM','JP'):c='#7b3fb5'
    elif n[0]=='C' and q.area>5 and n[1:].isdigit() and math.dist(H,q.centroid.coords[0])<36.5 and 20<math.degrees(math.atan2(100-q.centroid.y,q.centroid.x-130))%360<187:c='#c9b79c'
    elif n in('R119','R121','R123','D110','F101'):c='#6f6f78'
    elif n=='TH101':c='#ff9f1c'
    elif n[:2]=='IC':c='#d6336c'
    else:c='#f6b3c8'
    dr(a,q,c,z=4)
for n,q in new.items():dr(a,q,WCOL.get(n,'#37e06b'),z=5)
TH=pickle.load(open('/tmp/tolt/th.pkl','rb'))[1]
for n,b_ in TH.items():
    c=d['capacitors'][n]['center'];dr(a,Point(c).buffer(6.25),'#a9c4e6','#4a6f9f',6,al=.95)
    p,q=map(np.array,b_[1:3]);k=(p-q)/np.hypot(*(p-q))
    for h,sg in((p,1),(q,-1)):
        e_=np.array(c)+2.5*sg*k;a.plot(*zip(M(*e_),M(*h)),color='#333',lw=2,zorder=8)
        dr(a,Point(h).buffer(.8),'#f1c232','#333',9)
lab(a,'Large capacitors stay where they are in R11.\nTheir leads bend outward to new holes',d['capacitors']['C29']['center'],(4,-3))
lab(a,'Phase wire pads: 3.8 mm outward',new['H9'].centroid.coords[0],(-4,8.5))
lab(a,'Connectors, drivers, shunts, battery pads\nand screws stay where they are in R11',at(FP['JM'])[:2],(-2,-33))
a.legend(handles=[Rectangle((0,0),1,1,fc=c,ec='#444',label=l) for c,l in(('#37e06b','Damping resistor and capacitor, moved'),('#c9b79c','Ceramic capacitors, unchanged'),('#6f6f78','Shunts, fuse, surge diode'),('#d6336c','Gate drivers'))],loc='lower left',bbox_to_anchor=(0,0),fontsize=11.5,frameon=False)
f.subplots_adjust(.01,.0,.99,.87,.02);O='/mnt/project-files/Shrimp-18FET-R11-TOLT/';import os;os.makedirs(O+'scripts',exist_ok=True);f.savefig(O+'R11-TOLT placement.png')
