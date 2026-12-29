import json,math,collections
from cfg9 import OUT,ST,k2f
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection,PolyCollection,PatchCollection
from matplotlib.path import Path;from matplotlib.patches import PathPatch
R=json.load(open('ly.json'));M=lambda x,y:(-(k2f(x,y)[0]),k2f(x,y)[1])
L=[('B.Cu','Motor side (outer)'),('In4.Cu','Inner 4: 3.3 V plane, ground under the 12 V converter'),('In3.Cu','Inner 3'),('In2.Cu','Inner 2'),('In1.Cu','Inner 1: ground plane'),('F.Cu','Power board side (outer)')]
def col(n):
    if n=='GND':return '#5f6b7a'
    if n.startswith('+3.3V'):return '#7b3fb5'
    if n.startswith(('+12V','+5V','SUPPLY','KEY','DISPLAY B','DISPLAY S','DISPLAY 5')) and n!='KEY SIGNAL':return '#d62f2f'
    if 'U101-SW' in n or 'U103-SW' in n:return '#d62f2f'
    return '#1f5fd0'
S=collections.Counter()
for l,a,b,c,d,w,n in R['tr']:S[l]+=math.dist((a,b),(c,d))
o=[M(*__import__('frame').f2k(*p)) for p in OUT.exterior.coords]
def draw(ax,l,t,ppm,fs,i):
    ax.fill(*zip(*o),fc='#fbfbf8',ec='#222',lw=1.6,zorder=1)
    for z in R['zone']:
        if z[0]!=l:continue
        v=[];c=[]
        for r in [z[2]]+z[3]:
            q=[M(*p) for p in r];v+=q+[q[0]];c+=[Path.MOVETO]+[Path.LINETO]*(len(q)-1)+[Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(v,c),fc='#d9c8ec' if z[1].startswith('+3.3') else '#dfe5e0',ec='none',zorder=2))
    ax.add_collection(PolyCollection([[M(*q) for q in p[1]] for p in R['pad'] if p[0]==l],facecolors='#d9a520',edgecolors='none',zorder=4))
    T=[t_ for t_ in R['tr'] if t_[0]==l]
    ax.add_collection(LineCollection([[M(t_[1],t_[2]),M(t_[3],t_[4])] for t_ in T],colors=[col(t_[6]) for t_ in T],linewidths=[t_[5]*ppm for t_ in T],capstyle='round',zorder=5))
    from matplotlib.patches import Circle
    ax.add_collection(PatchCollection([Circle(M(v[0],v[1]),.225) for v in R['via']],fc='#444',ec='none',zorder=6))
    ax.add_collection(PatchCollection([Circle(M(p[4],p[5]),p[3]/2) for p in R['pad'] if p[0]==l and p[3]],fc='#fff',ec='none',zorder=6))
    for v in ST.values():ax.add_patch(Circle((-v[0],v[1]),1.1,fc='#fff',ec='#444',zorder=6))
    ax.set_xlim(-181.5,-81);ax.set_ylim(119,51.5);ax.set_aspect('equal');ax.axis('off')
    ax.set_title(f'{i}. {t}',fontsize=fs,weight='bold',loc='left');ax.text(-181,117,f'{S[l]:.0f} mm of traces' if S[l]>.5 else 'No traces',fontsize=fs*.8,color='#444')
from matplotlib.lines import Line2D
H=[Line2D([],[],color=c,lw=5,label=t) for c,t in(('#1f5fd0','Signals'),('#d62f2f','12 V, 5 V, battery and key'),('#7b3fb5','3.3 V'),('#5f6b7a','Ground trace'),('#dfe5e0','Ground copper'),('#d9c8ec','3.3 V copper'),('#d9a520','Pads'),('#444','Vias'))]
W=100.5;Hh=67.5
fig,ax=plt.subplots(3,2,figsize=(20,22.3));fig.subplots_adjust(.01,.045,.99,.955,.02,.07)
for i,((l,t),a) in enumerate(zip(L,ax.flat)):draw(a,l,t,20*.485*72/W,19,i+1)
fig.text(.012,.978,'Logic board V11: every copper layer, all seen from the motor side',fontsize=28,weight='bold');fig.legend(handles=H,loc='lower center',ncol=4,fontsize=18,frameon=False)
fig.savefig('ly_all.png',dpi=100)
for i,(l,t) in enumerate(L):
    f,a=plt.subplots(figsize=(16,12.2));f.subplots_adjust(.01,.07,.99,.95);draw(a,l,t,15.68*72/W,24,i+1);f.legend(handles=H,loc='lower center',ncol=4,fontsize=14,frameon=False);f.savefig(f'ly_{i+1}.png',dpi=150);plt.close(f)
print({l:round(S[l]) for l,_ in L},len(R['via']))
