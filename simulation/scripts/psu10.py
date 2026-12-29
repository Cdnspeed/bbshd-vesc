# V10 supplies: LM5163 constant on-time 12 V + SCT2330 peak-current-mode 5 V, switch level, run together
import numpy as np,numba as nb
@nb.njit(cache=True)
def sim(T,Vin,L1,C12,Ipk,Ival,tss1,I12,L2,C5,GMP,slope,I5a,I5b,tstep,trel,tslew,rec,Cx,Icurlim5,tEn):
    dt=5e-9;n=int(T/dt);out=np.zeros((n//rec+2,8));no=0
    i1=0.;v12=0.;vx=0.;fb=0.;hs1=False;tl1=0.;ton1=0.;lim=False
    i2=0.;v5=0.;vc=0.;hs2=False;tclk=0.;t2on=0.;ss2=-1.;skip=False;ncl=0
    Rt,Rb=442e3,49.9e3;Gfb=1/Rt+1/Rb;CB=56e-12;CA=3.3e-9;RA=357e3;vcb=0.
    ton_nom=400e-9*100/Vin
    for k in range(n):
        t=k*dt;ref=1.2*min(1.,max(0,t)/tss1) if t<tEn else 0.
        # --- 12 V
        if hs1:
            if t-tl1>=ton_nom or i1>Ipk:
                if i1>Ipk: ncl+=1
                hs1=False;tl1=t
        else:
            if t<tEn and t-tl1>250e-9 and fb<ref and i1<Ival: hs1=True;tl1=t
        if hs1:sw=Vin-i1*.725
        elif i1>0:sw=-i1*.33
        else:sw=v12
        i1+=dt*(sw-v12-i1*.18)/L1
        if not hs1 and i1<0:i1=0.
        # --- 5 V
        if v12>3.4 and ss2<0 and t<tEn:ss2=t
        if v12<3.1:ss2=-1.;vc=0.;hs2=False
        r2=.8*min(1.,(t-ss2)/4e-3) if ss2>=0 else 0.
        f2=v5*10/62.3
        e=120e-6*(r2-f2);
        # comp: series R 72k, C 1n; vc = cap + R*e
        vcb+=dt*e/1e-9
        if vcb<-.0:vcb=0.
        if vcb>1.0:vcb=1.0
        if ss2<0:vcb=0.
        ic=GMP*(vcb+72e3*e);low=ic<.48
        if ic<.48:ic=.48
        if ic>Icurlim5:ic=Icurlim5
        if k%500==0:   # 400 kHz clock
            if ss2>=0 and not(low and f2>=r2) and not hs2:hs2=True;t2on=t
        if hs2 and ((i2>=ic-slope*(t-t2on) and t-t2on>80e-9) or (k%500)*dt>2.38e-6):hs2=False
        iin=0.
        if hs2:s2=v12-.08*i2;iin=i2
        elif i2>0:s2=-.042*i2
        else:s2=v5
        i2+=dt*(s2-v5-.068*i2)/L2
        if not hs2 and i2<0:i2=0.
        if t<tstep:i5=I5a
        elif t<trel:i5=min(I5b,I5a+(I5b-I5a)*(t-tstep)/tslew)
        else:i5=max(I5a,I5b-(I5b-I5a)*(t-trel)/tslew)
        i5*=min(1.,v5/3.)
        v5+=dt*(i2-i5)/C5
        if v5<0:v5=0.
        i12=I12*min(1.,v12/8.)
        dv=dt*(i1-i12-iin)/C12;v12+=dv
        if v12<0:dv-=v12;v12=0.
        dx=dt*(sw-vx)/RA/CA+dv;vx+=dx;fb+=dx+dt*(v12/Rt-fb*Gfb)/CB
        if k%rec==0:
            out[no]=(t,v12,i1,v5,i2,fb,ic,float(ncl));no+=1
    return out[:no]
D=dict(T=16e-3,Vin=84.,L1=68e-6,C12=48e-6,Ipk=.75,Ival=.6,tss1=3e-3,I12=.08,L2=10e-6,C5=50e-6,GMP=6.7,slope=.2e6,I5a=.25,I5b=.25,tstep=1.,trel=2.,tslew=1e-6,rec=20,Cx=0.,Icurlim5=4.5,tEn=1.)
def run(**k):return sim(**{**D,**k})
if __name__=='__main__':
    print('START-UP: 12 V load .08 A, 5 V load .25 A')
    for Vin in(84.,60.,42.):
      for nm,k in(('typical',{}),('worst: low limits, 47.6 uH, full 85 uF, 1.75 ms ramp',dict(L1=47.6e-6,Ipk=.63,Ival=.5,C12=85e-6,tss1=1.75e-3,C5=70e-6,I12=.1,I5a=.4,I5b=.4))):
        o=run(Vin=Vin,**k);e=o[o[:,0]>13e-3];t=o[:,0]*1e3
        print(' %.0f V %s: 12V at 95%% %.1f ms peak %.2f; 5V at 95%% %.1f ms peak %.3f; coil peaks %.2f / %.2f A; dips after start: min12 %.2f; ends %.2f / %.3f V; limited pulses %d; ripple12 %.0f mV ripple5 %.0f mV'%(Vin,nm,t[np.argmax(o[:,1]>11.24)],o[:,1].max(),t[np.argmax(o[:,3]>4.73)],o[:,3].max(),o[:,2].max(),o[:,4].max(),o[o[:,0]>8e-3][:,1].min(),e[:,1].mean(),e[:,3].mean(),o[-1,7],1e3*np.ptp(e[:,1]),1e3*np.ptp(e[:,3])))
    print('5 V ripple vs load');
    for I in(.02,.1,.25,.5,1.):
        o=run(I5a=I,I5b=I,Ipk=2.,Ival=1.8,T=14e-3,rec=4);e=o[o[:,0]>12e-3];print('  %.2f A: %.1f mV pp, mean %.3f, coil peak %.2f; 12 V ripple %.0f mV'%(I,1e3*np.ptp(e[:,3]),e[:,3].mean(),e[:,4].max(),1e3*np.ptp(e[:,1])))
    print('LOAD STEPS on 5 V (12 V typical)')
    for a,b in((.1,.4),(.25,.6)):
      for C5 in(30e-6,50e-6,70e-6):
        for sl in(.0,.2e6,.5e6):
          o=run(I5a=a,I5b=b,tstep=12e-3,trel=14e-3,C5=C5,slope=sl,rec=4,T=16e-3);q=o[(o[:,0]>10e-3)];p=q[(q[:,0]>11e-3)&(q[:,0]<12e-3)];m=q[(q[:,0]>=12e-3)&(q[:,0]<14e-3)];r=q[q[:,0]>=14e-3]
          print('  %.2f to %.2f A, C %.0f uF, slope %.1f: dip %.0f mV, overshoot %.0f mV, 12V min %.2f'%(a,b,C5*1e6,sl/1e6,1e3*(p[:,3].mean()-m[:,3].min()),1e3*(r[:,3].max()-p[:,3].mean()),m[:,1].min()))
    print('HOW MUCH 5 V LOAD the 12 V side carries (12 V gate load .08 A), steady')
    for Vin in(84.,60.):
      for nm,k in(('typical',{}),('worst',dict(L1=47.6e-6,Ipk=.63,Ival=.5))):
        r=[]
        for I in(.4,.6,.8,1.,1.2,1.5):
            o=run(Vin=Vin,I5a=.2,I5b=I,tstep=10e-3,trel=1.,T=26e-3,**k);e=o[o[:,0]>24e-3];r.append((I,round(e[:,1].min(),2),round(e[:,3].min(),2),round(e[:,2].max(),2)))
        print(' ',Vin,nm,'(5V load, 12V min, 5V min, coil peak)',r)
