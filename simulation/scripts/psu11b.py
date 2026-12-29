# V11 supplies: LM5164 12 V + SCT2330 5 V (own datasheet: GM 300 uS, 18k + 7.6 nF, 5 A/V) + AP2553 limiter + D202 + cable + display
import numpy as np,numba as nb,sys
@nb.njit(cache=True)
def sim(T,Vin,L1,C12,Ipk,Ival,tss1,I12,C5,slope,I5,Id0,Id1,tstep,trel,tshort,tunshort,Rs,Ilim,Rcab,Lcab,Cdisp,Vd0,rec,L2,Cout4,clamp):
    dt=2.5e-9;n=int(T/dt);out=np.zeros((n//rec+2,10));no=0
    i1=0.;v12=0.;vx=0.;fb=0.;hs1=False;tl1=0.;ncl=0
    i2=0.;v5=0.;vcb=0.;hs2=False;t2on=0.;ss2=-1.;vo=0.;il=0.;vdi=0.;t4=-1.;over=0.;lim=False;under=0.
    Rt,Rb=442e3,49.9e3;Gfb=1/Rt+1/Rb;ton=400e-9*100/Vin;hv=False;sk=1.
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
        e=300e-6*(r2-v5*10/62.3);vcb=min(1.2,max(0.,vcb+dt*e/7.6e-9))
        if ss2<0:vcb=0.
        ic=5*(vcb+18e3*e);low=ic<.48;ic=min(4.,max(.48,ic))
        if k%1000==0 and ss2>=0 and not(low and v5*10/62.3>=r2) and not hs2:hs2=True;t2on=t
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
        dx=dt*(sw-vx)/357e3/3.3e-9+dv;vx+=dx;fb+=dx+dt*(v12/Rt-fb*Gfb)/56e-12
        if k%rec==0:out[no]=(t,v12,i1,v5,i2,vo,il,vdi,isw,float(ncl));no+=1
    return out[:no]
TYP=dict(T=20e-3,Vin=84.,L1=68e-6,C12=48e-6,Ipk=1.5,Ival=1.2,tss1=3e-3,I12=.08,C5=50e-6,slope=.2e6,I5=.25,Id0=1.,Id1=1.,tstep=1.,trel=2.,tshort=1.,tunshort=2.,Rs=.08,Ilim=1.25,Rcab=.25,Lcab=1e-6,Cdisp=30e-6,Vd0=.40,rec=40,L2=10e-6,Cout4=15e-6,clamp=1e3)
WC=dict(TYP,L1=47.6e-6,C12=85e-6,Ipk=1.25,Ival=.95,tss1=1.75e-3,C5=70e-6,Ilim=1.34,Rs=.135,Vd0=.49,L2=8e-6)
WC2=dict(WC,C5=30e-6,C12=35e-6)
def run(b,**k):return sim(**{**b,**k})
# rerun with R213 1k, C207 22 uF (10 to 22 effective), D203 added; D203 left out of the first table to see if C207 alone holds
if __name__=='__main__':
    print('START-UP and steady, 0.25 A board + 1 A display')
    for Vin in(84.,60.,42.):
        for nm,b in(('typ',TYP),('worst',WC),('worst small caps',WC2)):
            for C in(10e-6,22e-6):
                o=run(b,Vin=Vin,Cout4=C);t=o[:,0]*1e3;e=o[t>17];a=o[(t>4.8)]
                print(' %2.0f V %-16s C207 %.0f: 12V %.1f ms, 5V %.1f ms, display %.1f ms | peaks %.2f / %.3f V | 5V min after start %.2f | steady %.2f / %.3f V, display %.2f V, coil %.2f avg %.2f pk'%(Vin,nm,C*1e6,t[np.argmax(o[:,1]>11.24)],t[np.argmax(o[:,3]>4.73)],t[np.argmax(o[:,7]>3.9)],o[:,1].max(),o[:,3].max(),a[:,3].min(),e[:,1].mean(),e[:,3].mean(),e[:,7].mean(),e[:,2].mean(),e[:,2].max()))
    print('SHORTS: lowest limiter output without D203 / with D203 (0.3 V clamp)')
    for Vin in(84.,42.):
      for nm,b in(('typ',TYP),('worst',WC),('worst small caps',WC2)):
        for C in(10e-6,22e-6):
          for sn,R,L in(('board',.02,30e-9),('0.3uH',.1,.3e-6),('1uH',.25,1e-6),('2uH',.25,2e-6),('4uH',.3,4e-6)):
            o=run(b,Vin=Vin,tshort=12e-3,tunshort=17e-3,Rcab=R,Lcab=L,rec=4,T=22e-3,Cout4=C);t=o[:,0]*1e3;m=o[(t>=12)&(t<17)];q=m[m[:,0]>15e-3];a=o[t>=17]
            o2=run(b,Vin=Vin,tshort=12e-3,tunshort=17e-3,Rcab=R,Lcab=L,rec=4,T=13e-3,Cout4=C,clamp=.3);m2=o2[o2[:,0]>12e-3]
            print(' %2.0f V %-16s C207 %2.0f %-6s OUT min %.2f / %.2f V | 5V min %.2f 12V min %.2f | held 5V %.3f 12V %.2f coil %.2f | cable pk %.0f A limiter pk %.0f A | after: 5V max %.2f end %.2f display %.2f'%(Vin,nm,C*1e6,sn,m[:,5].min(),m2[:,5].min(),m[:,3].min(),m[:,1].min(),q[:,3].mean(),q[:,1].mean(),q[:,2].mean(),m[:,6].max(),m[:,8].max(),a[:,3].max(),a[-1,3],a[-1,7]))
    print('SJ7 BRIDGED, controller off: leakage x 1k, limit 6.5 V')
    for T in(25,40,60,85,95):
        ty=.015*200**((T-25)/100);mx=.5*40**((T-25)/100);print('  %d C typ %.2f V, datasheet max at 100 V %.2f V; D202 heat at max %.2f W'%(T,ty,mx,mx*84e-3))
    print('  plug-in kick from D202 capacitance: %.4f V on 10 uF'%(440e-12*2*math.sqrt(4*84)/1e-5) if 0 else '  plug-in kick from D202 capacitance: %.4f V on 10 uF'%(440e-12*2*(4*84)**.5/1e-5))
    print('  controller on: 20 mA (125 C max) into U104 at 0.135 ohm lifts OUT %.1f mV over 5 V (reverse trip 95 mV); 5 V load is 250 mA, more than the leakage'%(20*.135))
