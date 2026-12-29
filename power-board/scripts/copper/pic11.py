import os
exec(open('/tmp/w13/w11.py').read().split("if __name__=='__main__' or")[0])
_t=parse(open('/mnt/project-files/Shrimp-12FET-R12/VESC Shrimp_AMPLIFIER_12FET/VESC Shrimp_AMPLIFIER.kicad_pcb').read())
for _f in g(_t,'footprint'):
    _r=[p[2] for p in g(_f,'property') if p[1]=='Reference'][0]
    if _r in('R201','R202','R203','C211','C212','C213'):F[_r]=_f
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
plt.rcParams['font.family']=['Inter','DejaVu Sans'];OUT='/mnt/project-files/Shrimp-18FET-R11/'
M=lambda q:(130-q[0],-(q[1]-100))
def dr(a,g_,fc,ec='#333',z=2,al=1,lw=.8,ls='-'):
    for h in getattr(g_,'geoms',[g_]):a.fill(*zip(*[M(q) for q in h.exterior.coords]),fc=fc,ec=ec,zorder=z,alpha=al,lw=lw,ls=ls)
def bd_(n,w,h,dx=0,dy=0):
    a=at(F[n]);p=box(-w/2+dx,-h/2+dy,w/2+dx,h/2+dy);p=af.rotate(p,-a[2],origin=(0,0));return af.translate(p,a[0],a[1])
WC=dict(H10='#2f9e44',H9='#2456c7',H8='#e3b50f')
def scene(a,small=True):
    dr(a,OUTL,'#eef1ec','#4a5a4a',0,lw=1.6)
    for n in F:
        c=court(F[n])
        if n[0]=='Q':dr(a,bd_(n,9.1,7.1),'#d0d0d0','#8d8d8d',1,lw=.8)
        elif n in WC:dr(a,c,WC[n],z=3)
        elif n=='H11':dr(a,c,'#e8590c',z=3)
        elif n=='H12':dr(a,c,'#222',z=3)
        elif n in('H1','H2','H3','H4'):dr(a,Point(at(F[n])[:2]).buffer(2.0),'white',z=6)
        elif n in('JM','JP'):dr(a,c,'#7b3fb5','#3f1d63',4)
        elif c.area>100:dr(a,Point(np.mean(list(pads(F[n]).values()),0)).buffer(6.25),'#a9c4e6','#4a6f9f',2,al=.92)
        elif n in SETS['U']:dr(a,c,'#d6336c','#6b1a38',5)
        elif n in DP:dr(a,c,'#f6b3c8' if DP[n][0] not in('RS','RD') else '#cfd8dc','#6b1a38',5)
        elif n in('R201','R202','R203','C211','C212','C213'):dr(a,c,'#37e06b','#0b5a25',6)
        elif n[0]=='C' and c.area>5:dr(a,c,'#c9b79c','#8b7a5e',3)
        elif n in('R119','R121','R123','D110','F101'):dr(a,c,'#6f6f78',z=3)
        elif n=='TH101':dr(a,c,'#ff9f1c',z=5)
f=plt.figure(figsize=(18,11.4),dpi=120);f.patch.set_facecolor('white')
f.text(.03,.955,"Power board R11: spike-damping parts added",fontsize=23,weight='bold')
f.text(.03,.925,'Seen from the motor side. New: one resistor and one capacitor per phase (bright green). Everything else stays where it was.',fontsize=13.5,color='#444')
a=f.add_axes([.01,.03,.68,.88]);scene(a)
LU=dict(ri=28.27,ro=39.21,pi=7.23,po=9.78,ph=(73.05,19.37,-34.2))
for p in LU['ph']:
    for s in(1,0,-1):
        dr(a,rec(p,s*LU['pi']-3.55,s*LU['pi']+3.55,LU['ri']-4.55,LU['ri']+4.55),'none','#c92a2a',8,lw=1.1,ls=':');dr(a,rec(p,s*LU['po']-4.55,s*LU['po']+4.55,LU['ro']-3.55,LU['ro']+3.55),'none','#c92a2a',8,lw=1.1,ls=':')
L=json.load(open('/mnt/project-files/BBSHD-Logic-V3/Luna positions.json'))['points']
for i in range(1,7):dr(a,Point(L[f'Cap {i}']['kicad']).buffer(6.25),'none','#c92a2a',8,lw=1.1,ls=':')
ex=(181.9,100.6)
for n,c,en in(('H11','#e8590c',[(177.6,93.6),(182.4,96.1),(192,101)]),('H12','#222',[(178.6,99.6),ex,(192,107)])):
    a.plot(*zip(*[M(z) for z in [at(F[n])[:2]]+en]),color=c,lw=15,alpha=.4,zorder=3.5,solid_capstyle='butt',solid_joinstyle='round')
rise=dict(H10=(142.4,83.2),H9=(130.4,78.7),H8=(120.0,81.5))
for n,e in rise.items():
    s=at(F[n])[:2];a1=math.atan2(s[1]-100,s[0]-130)%(2*math.pi);a2=math.atan2(e[1]-100,e[0]-130)%(2*math.pi)
    a.plot(*zip(*[M((130+(24-1.7*u)*math.cos(a1+(a2-a1)*u),100+(24-1.7*u)*math.sin(a1+(a2-a1)*u))) for u in np.linspace(0,1,30)]),color=WC[n],lw=11,alpha=.45,zorder=6,solid_capstyle='round')
    dr(a,Point(e).buffer(3.5),'none','#111',9,lw=1.8,ls='--')
def lab(t,xy,to):a.annotate(t,M(xy),xytext=to,fontsize=11.5,ha='center',va='center',zorder=20,bbox=dict(fc='white',ec='#888',boxstyle='round,pad=.35'),arrowprops=dict(arrowstyle='-',color='#333',lw=1.1))
lab('Battery + and −',at(F['H11'])[:2],(-55,27));lab('Supply connector\n(6 pins)',at(F['JP'])[:2],(-54,41))
lab('Signal connector\n(20 pins)',at(F['JM'])[:2],(4,-27));lab('New damping parts\n(one pair per phase)',at(F['R202'])[:2],(15,-3.5));lab('3 gate drivers',at(F['IC104'])[:2],(6,-12))
lab('Dashed: each phase wire turns up\nthrough the logic board here',rise['H9'],(-3,3))
lab("Dotted red: Luna's MOSFETs\nand capacitors",M((-49,-0)) if 0 else (L['Cap 6']['kicad'][0]-5.6,L['Cap 6']['kicad'][1]-2.8),(43,41))
a.set_xlim(-65,57);a.set_ylim(-39,56);a.set_aspect('equal');a.axis('off')
b=f.add_axes([.69,.36,.3,.5]);scene(b);b.set_xlim(12,48);b.set_ylim(-36,0);b.set_xticks([]);b.set_yticks([]);b.set_aspect('equal');b.set_title('Gate driver group, enlarged',fontsize=13,loc='left')
for n in SETS['U']:b.text(*M(at(F[n])[:2]),'Driver\n'+'ABC'[SETS['U'].index(n)],fontsize=8.5,color='white',weight='bold',ha='center',va='center',zorder=30)
f.legend(handles=[Rectangle((0,0),1,1,fc=c,ec='#444',label=l) for c,l in(('#d6336c','Gate drivers'),('#f6b3c8','Gate driver parts'),('#cfd8dc','Phase voltage dividers'),('#a9c4e6','Large capacitors (6)'),('#c9b79c','Ceramic capacitors (24)'),('#37e06b','New: damping resistor and capacitor'),('#6f6f78','Shunts, fuse, surge diode'),('#ff9f1c','Temperature sensor'),('#d0d0d0','MOSFETs (on the far side)'),('#7b3fb5','Connectors to the logic board'))],loc='lower left',bbox_to_anchor=(.70,.035),fontsize=11.5,frameon=False,title='Key',title_fontsize=13,alignment='left')
os.makedirs(OUT,exist_ok=True);f.savefig(OUT+'Placement from the motor side.png')
