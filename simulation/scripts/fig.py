import numpy as np,pickle,hb,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as p
from drive import go
p.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.25,'font.family':'DejaVu Sans'})
R=pickle.load(open('cases.pkl','rb'));B,O,G,X='#2a6fbb','#d9661f','#2e8b57','#777'
f,a=p.subplots(3,2,figsize=(15,14))
o,_=R['launch'];t=o[:,0];s=lambda y,n=200:np.convolve(np.pad(y,(n//2,n-n//2-1),'edge'),np.ones(n)/n,'valid')
x=a[0,0];x.plot(t,s(np.hypot(o[:,4],o[:,5])),color=B,lw=2,label='Phase current, peak (A)');x.plot(t,s(o[:,9]),color=O,lw=2,label='Battery current (A)');x.plot(t,s(o[:,8]),color=G,lw=2,label='Board voltage (V)');x.set_title('Full-throttle launch, 125 kg bike and rider',loc='left',weight='bold');x.set_xlabel('Seconds');x.set_ylim(0,175);x.legend(loc='lower right')
o,_=go(T=.034,w_erpm=8000,Iq=150,rec=5);b=o[o[:,0]>.024];x=a[0,1]
for k,c,n in((1,B,'A'),(2,O,'B'),(3,G,'C')):x.plot((b[:,0]-.024)*1e3,b[:,k],color=c,lw=1.2,label='Phase '+n)
x.set_title('Motor phase currents at 150 A peak, 2,000 motor rpm',loc='left',weight='bold');x.set_xlabel('Milliseconds');x.set_ylabel('Amps');x.set_ylim(-160,215);x.legend(loc='upper right',ncol=3)
w=hb.run(I=150)
for x,(s0,ti) in zip(a[1],((1e-6,'Upper MOSFETs switching on, 150 A'),(6e-6,'Upper MOSFETs switching off, 150 A'))):
    tt=(w['t']-s0)*1e9;m=(tt>-50)&(tt<1300)
    x.plot(tt[m],w['vdsh'][m],color=B,label='Voltage across upper MOSFETs');x.plot(tt[m],w['vdsl'][m],color=O,label='Voltage across lower MOSFETs');x.axhline(100,color='#b00020',ls='--',lw=1.2);x.text(1290,101.5,'100 V MOSFET rating',ha='right',color='#b00020')
    x.set_title(ti,loc='left',weight='bold');x.set_xlabel('Nanoseconds after the command');x.set_ylabel('Volts');x.set_ylim(-5,118);x.legend(loc='lower right',bbox_to_anchor=(1,.12))
x=a[2,0];I=[30,60,100,150];import json;pt=json.load(open('pts.json'));y=[max(q['ic'] for q in pt if q['Iq']==i) for i in I]
q=x.bar([f'{i} A' for i in I],y,color=B,width=.55);x.axhline(13.3,color='#b00020',ls='--');x.text(-.42,55,'Dashed: 13.3 A, continuous\nrating of all six together',color='#b00020',ha='left')
for r,v in zip(q,y):x.text(r.get_x()+r.get_width()/2,v+1.2,f'{v:.0f}',ha='center')
x.set_title('Ripple current in the six large capacitors (A rms)',loc='left',weight='bold');x.set_xlabel('Peak phase current');x.grid(axis='x',visible=False)
x=a[2,1]
for n,c,l in(('KEY off at 150 A, 8000 erpm, battery on',B,'KEY off, battery still connected'),('battery cut + gates off, 150 A 8000 erpm',O,'Battery cut at the same moment')):
    b=R[n][0];x.plot((b[:,0]-.04)*1e6,b[:,8],color=c,lw=2,label=l)
x.axhline(100,color='#b00020',ls='--');x.text(590,100.4,'100 V MOSFET rating',ha='right',color='#b00020');x.set_xlim(-50,600);x.set_ylim(78,103);x.set_title('Board voltage when the drive shuts off at 150 A',loc='left',weight='bold');x.set_xlabel('Microseconds after shutoff');x.set_ylabel('Volts');x.legend(loc='center right')
f.suptitle('Virtual bench test: power board R10 driving a simulated BBSHD motor at 84 V',x=.01,ha='left',fontsize=16,weight='bold');f.tight_layout(rect=(0,0,1,.98));f.savefig('fig.png',dpi=110)
