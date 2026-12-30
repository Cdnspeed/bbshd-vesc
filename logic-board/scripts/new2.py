# V11 supplies: LM5164 12 V + SCT2330 5 V (own datasheet: GM 300 uS, 18k + 7.6 nF, 5 A/V) + AP2553 limiter + D202 + cable + display
import numpy as np,numba as nb,sys
@nb.njit(cache=False)
def sim(T,Vin,L1,C12,Ipk,Ival,tss1,I12,C5,slope,I5,Id0,Id1,tstep,trel,tshort,tunshort,Rs,Ilim,Rcab,Lcab,Cdisp,Vd0,rec,L2,Cout4,clamp):
    dt=2.5e-9;n=int(T/dt);out=np.zeros((n//rec+2,10));no=0
    i1=0.;v12=0.;vx=0.;fb=0.;hs1=False;tl1=0.;ncl=0
    i2=0.;v5=0.;vcb=0.;hs2=False;t2on=0.;ss2=-1.;vo=0.;il=0.;vdi=0.;t4=-1.;over=0.;lim=False;under=0.
    Rt,Rb=470e3,51e3;Gfb=1/Rt+1/Rb;ton=400e-9*100/Vin;hv=False;sk=1.
    for k in range(n):
        t=k*dt;ref=1.2*min(1.,t/tss1)
        if hs1:
            if t-tl1>=ton or i1>Ipk:
                if i1>Ipk:ncl+=1;hv=True
                hs1=False;tl1=t
        elif t-tl1>250e-9 and fb<ref and (not hv or i1<Ival):
            hs1=True;tl1=t;hv=False
        sw=Vin-i1*.725 if hs1 else (-i1*.33 if i1>0 else v12)
        i1+=dt*(sw-v12-i1*.18)/L1
        if not hs1 and i1<0:i1=0.
        if v12>3.6 and ss2<0:ss2=t
        if v12<3.2:ss2=-1.;vcb=0.;hs2=False
        r2=.8*min(1.,(t-ss2)/4e-3) if ss2>=0 else 0.
        e=300e-6*(r2-v5*5.1/32.1);vcb=min(1.2,max(0.,vcb+dt*e/7.6e-9))
        if ss2<0:vcb=0.
        ic=5*(vcb+18e3*e);low=ic<.48;ic=min(4.,max(.48,ic))
        if k%1000==0 and ss2>=0 and not(low and v5*5.1/32.1>=r2) and not hs2:hs2=True;t2on=t
        if hs2 and ((i2>=ic-slope*(t-t2on) and t-t2on>80e-9) or (k%1000)*dt>2.38e-6):hs2=False
        iin=i2 if hs2 else 0.
        s2=v12-.08*i2 if hs2 else (-.042*i2 if i2>0 else v5)
        i2+=dt*(s2-v5-.068*i2)/L2
        if not hs2 and i2<0:i2=0.
        # AP2553: on 2 ms after 5 V > 2.5 V, output ramp by limited conductance
        if v5>2.6 and t4<0:t4=t
        if v5<2.4:t4=-1.
        isw=0.
        if t4>=0 and t-t4>1.5e-3:
            isw=(v5-vo)/Rs
            if isw>Ilim:over+=dt
            else:
                over=0.
                if isw<Ilim*.9:
                    under+=dt
                    if under>1e-3:lim=False
                else:under=0.
            if over>2e-6:lim=True
            if lim and isw>Ilim:isw=Ilim
            if t-t4<2.6e-3:isw=min(isw,Ilim)
            if isw<0 and vo-v5>.135:isw=0.
        # diode into cable inductance, display capacitor and load, short at far end
        vd=Vd0+.049*il
        sh=tshort<=t<tunshort
        vend=0. if sh else vdi
        # C207 0.1 uF at limiter output, solved implicitly with Rs
        if isw>=Ilim and lim: vo+=dt*(isw-il-vo/1e3)/Cout4
        else:
            g=(1/Rs if (t4>=0 and t-t4>1.5e-3) else 0.);vo=(vo+dt/Cout4*(v5*g-il-vo/1e3))/(1+dt/Cout4*g);isw=(v5-vo)*g
        if vo<-clamp:vo=-clamp
        il+=dt*(vo-vd-Rcab*il-vend)/Lcab
        if il<0:il=0.
        Id=Id0 if (t<tstep or t>=trel) else Id1
        vdi+=dt*(il*(0. if sh else 1.)-Id*min(1.,max(0.,(vdi-2.)/1.)))/Cdisp
        if sh:vdi=0.
        if vdi<0:vdi=0.
        v5+=dt*(i2-I5*min(1.,v5/3)-isw)/C5
        if v5<0:v5=0.
        dv=dt*(i1-I12*min(1.,v12/8.)-iin)/C12;v12+=dv
        if v12<0:dv-=v12;v12=0.
        dx=dt*(sw-vx)/330e3/3.3e-9+dv;vx+=dx;fb+=dx+dt*(v12/Rt-fb*Gfb)/47e-12
        if k%rec==0:out[no]=(t,v12,i1,v5,i2,vo,il,vdi,isw,float(ncl));no+=1
    return out[:no]
TYP=dict(T=20e-3,Vin=84.,L1=68e-6,C12=48e-6,Ipk=1.5,Ival=1.2,tss1=3e-3,I12=.08,C5=50e-6,slope=.2e6,I5=.25,Id0=1.,Id1=1.,tstep=1.,trel=2.,tshort=1.,tunshort=2.,Rs=.08,Ilim=1.25,Rcab=.25,Lcab=1e-6,Cdisp=30e-6,Vd0=.40,rec=40,L2=10e-6,Cout4=15e-6,clamp=1e3)
WC=dict(TYP,L1=47.6e-6,C12=85e-6,Ipk=1.25,Ival=.95,tss1=1.75e-3,C5=70e-6,Ilim=1.34,Rs=.135,Vd0=.49,L2=8e-6)
WC2=dict(WC,C5=30e-6,C12=35e-6)
def run(b,**k):return sim(**{**b,**k})

def rep(TYP,WC,WC2):
  for Vin in(84.,60.,42.):
    for nm,b in(('typ',TYP),('worst',WC),('small caps',WC2)):
        o=run(b,Vin=Vin,rec=8);t=o[:,0]*1e3;e=o[t>17];v=e[:,1]
        sw=np.sum(np.diff((np.diff(e[:,2])>0).astype(int))==1)/((e[-1,0]-e[0,0]))/1e3
        s=run(b,Vin=Vin,Id0=0.,Id1=1.,tstep=12e-3,trel=16e-3,rec=8);ts=s[:,0]*1e3;p=s[(ts>11)&(ts<12)];m=s[(ts>=12)&(ts<16)];r=s[ts>=16]
        h=run(b,Vin=Vin,tshort=12e-3,tunshort=17e-3,Rcab=.25,Lcab=1e-6,rec=8,T=22e-3);th=h[:,0]*1e3;q=h[(th>=12)&(th<17)];z=h[th>=17]
        print(f'{Vin:.0f} {nm:10s} start 5V {t[np.argmax(o[:,3]>4.73)]:.1f}ms pk12 {o[:,1].max():.2f} pk5 {o[:,3].max():.3f} | 12V {v.mean():.2f} ripple {1e3*(v.max()-v.min()):.0f}mV 5V {e[:,3].mean():.3f} rip {1e3*(e[:,3].max()-e[:,3].min()):.0f}mV disp {e[:,7].mean():.2f} coil {e[:,2].mean():.2f}/{e[:,2].max():.2f} ~{sw:.0f}kHz | step 12V {m[:,1].min():.2f}..{r[:,1].max():.2f} 5V {m[:,3].min():.2f}..{r[:,3].max():.2f} | short 12V min {q[:,1].min():.2f} max {z[:,1].max():.2f} 5V min {q[:,3].min():.2f} end {z[-1,3]:.2f}')

for n,c in (('2x4.7 X7R + 1x22 X7S',(23e-6,30e-6,17e-6)),('3x22 X5R',(33e-6,50e-6,20e-6)),('3x10 50V X5R',(20e-6,27e-6,13e-6))):
    print(n);rep(dict(TYP,C12=c[0]),dict(WC,C12=c[1]),dict(WC2,C12=c[2]))
