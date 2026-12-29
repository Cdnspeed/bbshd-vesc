"""Switch-level simulation: battery + bus capacitors + 3 half bridges + BBSHD motor + VESC-style FOC on halls.
Motor values: Luna's BBSHD profile in the VESC firmware (R 32.6 mohm, L 123.74 uH, Lq-Ld 30 uH, flux 20.798 mWb, 4 pole pairs)."""
import numpy as np,numba as nb,math
R3=math.sqrt(3)
HALL=np.array([5,35,68,102,135,171])/200*2*math.pi   # Luna hall table, sector centres
@nb.njit(cache=True,fastmath=True)
def sim(T,w0,Iq_set,ramp,J,Tload_k,Tload_c,Voc,Rb,Lb,Cel,Resr,Ccer,Tpwm,dead,Ibat_lim,erpm_max,Idfw,fw_start,maxduty,toff,tbatt,Rs25,Ld0,Lq0,lam,pp,sat,kp,ki,div_ok,Tcu0,rec,seed,fixspeed,tvs):
    np.random.seed(seed);dt=1e-7;N=int(T/dt);nT=int(round(Tpwm/dt))
    out=np.zeros((N//rec+1,16));no=0
    id_=0.;iq=0.;th=0.3;w=w0;vel=Voc;vb=Voc;ib=0.;nodes=np.zeros(3);du=np.array([.5,.5,.5]);dn=du.copy()
    xi_d=0.;xi_q=0.;ia_m=np.zeros(3);iset=0.
    lasth=-1;tl=0.;hdt=1.;thh=0.;wh=0.;sdir=1.
    E_sw=0.;E_c=0.;E_d=0.;Icap2=0.;Icer2=0.;Ib2=0.;Em=0.;Ebat=0.;Tcu=Tcu0;vbmax=0.;i2=np.zeros(3);faults=0.;vabs=0.;vpkline=0.
    Rds=2.8e-3/3*1.45
    ca=np.zeros(3);s=np.zeros(3)
    Coss=8e-9;Etvs=0.;ipkmax=0.
    for n in range(N):
        t=n*dt;k=n%nT
        we=w*pp
        c=math.cos(th);si=math.sin(th)
        al=c*id_-si*iq;be=si*id_+c*iq
        ca[0]=al;ca[1]=-.5*al+R3/2*be;ca[2]=-.5*al-R3/2*be
        im=math.sqrt(id_*id_+iq*iq);ipkmax=max(ipkmax,im)
        off=t>=toff
        # hall sensors -> angle
        h=int(((th%(2*math.pi))/(2*math.pi))*6)
        if h!=lasth:
            if lasth>=0:
                hdt=max(t-tl,1e-5);wh=(math.pi/3)/hdt
            tl=t;lasth=h
        if k==0 and not off:
            # sample currents at the centre of the low-side-on window: shunt, amplifier (gain 20), 12 bit ADC
            for p in range(3):
                v=1.65+ca[p]*.25e-3*20+np.random.normal(0,1.5e-3)
                q=math.floor(min(max(v,0.),3.3)/3.3*4095+.5);ia_m[p]=(q*3.3/4095-1.65)/5e-3
            # angle from halls, interpolated above 500 erpm
            if wh*60/(2*math.pi)>500 and (t-tl)<2*hdt:
                thm=lasth*math.pi/3+min(wh*(t-tl),math.pi/3)
            else: thm=(lasth+.5)*math.pi/3
            if wh*60/(2*math.pi)>8000 or w*pp*60/(2*math.pi)>8000: thm=th+np.random.normal(0,.01)  # observer region
            am=ia_m[0];bm=(ia_m[1]-ia_m[2])/R3
            cm=math.cos(thm);sm=math.sin(thm)
            idm=cm*am+sm*bm;iqm=-sm*am+cm*bm
            iset=min(Iq_set,iset+ramp*Tpwm)
            vmax=maxduty*vb/R3
            vq_now=xi_q
            iqs=iset
            # battery limit
            ibm=1.5*(max(vq_now,0.)*iqm+xi_d*idm)/vb
            if vq_now>1.: iqs=min(iqs,Ibat_lim*vb/(1.5*vq_now))
            rpm=we*60/(2*math.pi)
            iqs=iqs*min(1.,max(0.,(erpm_max-rpm)/(.15*erpm_max)))
            duty=math.sqrt(xi_d*xi_d+xi_q*xi_q)/(vb/R3)
            ids=0.
            if Idfw>0 and duty>fw_start: ids=-Idfw*min(1.,(duty-fw_start)/(maxduty-fw_start))
            ed=ids-idm;eq=iqs-iqm
            xi_d+=ed*ki*Tpwm;xi_q+=eq*ki*Tpwm
            xi_d=min(max(xi_d,-vmax),vmax);lq=math.sqrt(max(vmax*vmax-xi_d*xi_d,0.));xi_q=min(max(xi_q,-lq),lq)
            vd=xi_d+kp*ed;vq=xi_q+kp*eq
            vd=min(max(vd,-vmax),vmax);lq=math.sqrt(max(vmax*vmax-vd*vd,0.));vq=min(max(vq,-lq),lq)
            tha=thm+wh*1.5*Tpwm if rpm>500 else thm
            if rpm>8000: tha=thm+we*1.5*Tpwm
            ca_=math.cos(tha);sa_=math.sin(tha)
            va=ca_*vd-sa_*vq;vbe=sa_*vd+ca_*vq
            v3=(va,-.5*va+R3/2*vbe,-.5*va-R3/2*vbe);mx=max(v3);mn=min(v3);mid=.5*(mx+mn)
            for p in range(3):
                du[p]=dn[p]
                dtc=0.
                if abs(ia_m[p])>1.: dtc=(dead-.40e-6*min(1.,abs(ia_m[p])/20))/Tpwm*(1 if ia_m[p]>0 else -1)
                dn[p]=min(max(.5+(v3[p]-mid)/vb+dtc*.8,0.02),.98)
            for p in range(3):
                a=abs(ca[p]);E_sw+=(1e-3*(0.05+a*0.0155)*(vb/84)**1.3)       # from the circuit simulation, on + off
        # switch states, centre aligned, high side on in the middle of the period
        x=(k+.5)*dt;ihs=0.
        for p in range(3):
            i=ca[p]
            if not off:
                ton=.5*Tpwm*(1-du[p]);tof=.5*Tpwm*(1+du[p])
                a=min(1.,abs(i)/20)
                if i>=0: r=ton+dead+.13e-6;f=tof+(.45e-6*a+.46e-6*(1-a))
                else: r=ton+(.45e-6*a+.46e-6*(1-a));f=tof+dead+.13e-6
                g=min(max((x-r)/dt+.5,0.),1.)*min(max((f-x)/dt+.5,0.),1.)
                nodes[p]=g*(vb-i*Rds)+(1-g)*(-i*(Rds+.25e-3))
                ihs+=g*i;E_c+=i*i*Rds*dt
                # dead time body diode, 2 x dead per period
                E_d+=abs(i)*.75*(2*.35e-6/Tpwm)*dt
            else:
                nodes[p]-=i*dt/Coss
                if nodes[p]>vb+.9: nodes[p]=vb+.9;ihs+=i;E_d+=abs(i)*.9*dt
                elif nodes[p]<-.9: nodes[p]=-.9;E_d+=abs(i)*.9*dt
        # motor
        u0=nodes[0];u1=nodes[1];u2=nodes[2];ual=(2*u0-u1-u2)/3;ube=(u1-u2)/R3
        ud=c*ual+si*ube;uq=-si*ual+c*ube
        fs=max(.6,1-sat*im/160);Ld=Ld0*fs;Lq=Lq0*fs
        Rs=Rs25*(1+.00393*(Tcu-25))
        nid=id_+dt*(ud-Rs*id_+we*Lq*iq)/Ld;niq=iq+dt*(uq-Rs*iq-we*(Ld*id_+lam))/Lq
        id_=nid;iq=niq
        Te=1.5*pp*(lam*iq+(Ld-Lq)*id_*iq)
        if fixspeed==0: w+=dt*(Te-Tload_c*(1 if w>1 else 0)-Tload_k*w*w)/J
        th+=w*pp*dt
        if th>6.283185307: th-=6.283185307
        # bus: electrolytic (Cel,Resr) and ceramic Ccer in parallel, battery through Rb Lb. implicit in vb
        if t<tbatt: ib+=dt*(Voc-Rb*ib-vb)/Lb
        else: ib=0.
        itv=0.
        if tvs>0 and vb>tvs: itv=(vb-tvs)/.45
        G=1/Resr;vb=(vb+dt/Ccer*(ib-ihs-itv+vel*G))/(1+dt/Ccer*G)
        iel=(vb-vel)*G;vel+=iel*dt/Cel;ic=ib-ihs-itv-iel
        Etvs+=itv*vb*dt
        Icap2+=iel*iel*dt;Icer2+=ic*ic*dt;Ebat+=Voc*ib*dt;Em+=Te*w*dt;Tcu+=1.5*Rs*im*im*dt/190.
        vbmax=max(vbmax,vb)
        if n%rec==0:
            o=out[no];no+=1
            o[0]=t;o[1]=ca[0];o[2]=ca[1];o[3]=ca[2];o[4]=id_;o[5]=iq;o[6]=we*60/(2*math.pi);o[7]=Te;o[8]=vb;o[9]=ib;o[10]=Tcu;o[11]=E_sw+E_c+E_d;o[12]=math.sqrt(xi_d**2+xi_q**2)/(vb/R3);o[13]=iset;o[14]=nodes[0];o[15]=Icap2
    return out[:no],np.array([E_sw,E_c,E_d,math.sqrt(Icap2/T),math.sqrt(Icer2/T),Ebat/T,Em/T,vbmax,Etvs,ipkmax,Tcu])
def go(T=.05,w_erpm=5000,Iq=150,ramp=1e6,J=.173,kload=0,cload=0,Voc=84.,Rb=.055,Lb=1.5e-6,Cel=1320e-6,Resr=.047/6,Ccer=30e-6,f=25e3,dead=460e-9,Ib=100,erpm=22000,fw=0.,fws=.9,maxduty=.95,toff=1e9,tbatt=1e9,Tcu=40,rec=10,fix=1,sat=.2,tvs=0,seed=1):
    return sim(T,w_erpm/60*2*math.pi/4,Iq,ramp,J,kload,cload,Voc,Rb,Lb,Cel,Resr,Ccer,1/f,dead,Ib,erpm,fw,fws,maxduty,toff,tbatt,.0326,108.74e-6,138.74e-6,.020798,4,sat,.1437,32.6,1,Tcu,rec,seed,fix,tvs)
if __name__=='__main__':
    import json
    print('steady points, last half of run')
    print('  Iq set  erpm |   iq  ripple | Vbus  Ibat  duty | FETs W (sw/cond/diode) | elec cap A rms, ceramic | battery W  shaft W  copper W | bus rip pp')
    res=[]
    for Iq,e in((30,8000),(60,8000),(60,14000),(100,6000),(100,14000),(150,300),(150,3000),(150,8000),(150,13000),(150,16000)):
        o1,a1=go(T=.06,w_erpm=e,Iq=Iq,rec=1);o2,a2=go(T=.03,w_erpm=e,Iq=Iq,rec=1000)
        Th=.03;P=(a1[:3]-a2[:3])/Th;ic=math.sqrt((a1[3]**2*.06-a2[3]**2*.03)/Th);ice=math.sqrt((a1[4]**2*.06-a2[4]**2*.03)/Th)
        b=o1[len(o1)//2:];iq=b[:,5].mean();im=np.hypot(b[:,4],b[:,5]);cu=1.5*.0326*1.06*(im**2).mean()
        pb=(a1[5]*.06-a2[5]*.03)/Th;pm=(a1[6]*.06-a2[6]*.03)/Th
        r=dict(Iq=Iq,erpm=e,iq=iq,rip=im.std()*2.8,vb=b[:,8].mean(),ib=b[:,9].mean(),duty=b[:,12].mean(),sw=P[0],co=P[1],di=P[2],ic=ic,ice=ice,pb=pb,pm=pm,cu=cu,rpp=b[:,8].max()-b[:,8].min(),ipk=im.max());res.append(r)
        print('%7d %6d | %5.1f %5.1f | %5.1f %5.1f %5.2f | %5.0f (%4.0f/%4.0f/%3.0f) | %5.1f %5.1f | %6.0f %6.0f %5.0f | %.1f  pk %.0f'%(Iq,e,iq,r['rip'],r['vb'],r['ib'],r['duty'],sum(P),*P,ic,ice,pb,pm,cu,r['rpp'],r['ipk']))
    json.dump(res,open('pts.json','w'))
