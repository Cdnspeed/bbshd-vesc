import alt2,hb,math
from drive import go
import numpy as np
C=alt2.C;P={'135V':'IPTC020N13 135V x2','120V':'IPTC017N12 120V x2'}
for k in P.values():C[k]=C[k][:6]+(0,)     # loop figure already includes the package height
LL={'3':(1.9e-9,1.1e-9),'4.5':(3.0e-9,1.5e-9),'7':(5.0e-9,2.0e-9)}
def cond(nm,I):M,N,bv,vt,r,k,_=C[nm];return 3*I*I/2*r*1e-3*k/N
for n,nm in P.items():
  for Ron,Roff in((33,10),(39,12),(47,12),(47,15)):
    s=[];
    for l,L in LL.items():
        r=alt2.one(nm,Ron=Ron,Roff=Roff,snub=1.5,L=L,dt=600);s.append(f'{l}nH: up {r["VdsH_pk"]:.0f} low {r["VdsL_pk"]:.0f}')
        if l=='4.5':q=r
    W=[]
    for I in(60,150):
        r=alt2.one(nm,I=I,Ron=Ron,Roff=Roff,snub=1.5,L=LL['4.5'],dt=600);sw=3*(r['Eon_mJ']+r['Eoff_mJ']+r['Els_on_mJ'])*25*2/math.pi;W.append(f'{I}A sw {sw:.0f}+cond {cond(nm,I):.0f}={sw+cond(nm,I):.0f}W')
    g=[]
    for d in(460,600,700):
        r=alt2.one(nm,Ron=Ron,Roff=Roff,snub=1.5,L=LL['4.5'],dt=d);g.append(f'{d}:{r["LSgate>2V_ns"]-r["HSgate<2V_ns"]:.0f}')
    print(n,Ron,Roff,'|',' ; '.join(s),'|',W,'| gap ns',g,'bump %.1f'%q['Vgl_bump'])
r=alt2.one(P['135V'],Ron=33,Roff=10,snub=None,L=LL['4.5'],dt=600);print('no snub',r['VdsH_pk'],r['VdsL_pk'])
print('caps')
for n,kw,rate in(('R11 6x220uF 47m',dict(Cel=1320e-6,Resr=.047/6),13.3),('EMHS 6x150uF 130m',dict(Cel=900e-6,Resr=.130/6),6.18),('SXV 6x22uF 30m',dict(Cel=132e-6,Resr=.03/6),18)):
    for I in(60,100,150):
        o,a=go(T=.03,w_erpm=8000,Iq=I,rec=1000,**kw);o2,b=go(T=.06,w_erpm=8000,Iq=I,rec=5,**kw);h=o2[len(o2)//2:]
        f=lambda i:math.sqrt((b[i]**2*.06-a[i]**2*.03)/.03)
        print(n,I,'A: large caps %.1f A rms (rated %.1f), ceramics %.1f A, bus ripple pp %.1f V, max %.1f, batt pp %.0f A, heat/can %.2f W'%(f(3),rate,f(4),np.ptp(h[:,8]),h[:,8].max(),np.ptp(h[:,9]),f(3)**2*kw['Resr']/6))
    for w,t in((8000,'KEY off'),(8000,'battery cut'),(13000,'battery cut')):
        o,a=go(T=.045,toff=.04,w_erpm=w,rec=1,tbatt=.04 if 'cut' in t else 1e9,**kw);print('   ',t,w,'bus max after %.1f'%o[o[:,0]>=.04][:,8].max())
