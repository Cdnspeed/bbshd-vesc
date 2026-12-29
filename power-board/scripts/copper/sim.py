# gate loop model: driver -> resistor -> trace L -> 3 MOSFETs in parallel (plus 10 nF across the gate, from the Shrimp circuit)
import numpy as np
mu=4e-7*np.pi
def lp(w,h):   # broadside pair, H/m, wide-plate with fringe
    return mu*h/(w+1.2*h)*1e0
w,h=.6e-3,.1e-3
for L_ in(30,90,125):print('len',L_,'mm  L pair ~%.1f nH'%(lp(w,h)*L_*1e-3*1e9),' if layers 0.39 apart %.1f nH'%(lp(w,.39e-3)*L_*1e-3*1e9))
Ciss=11.5e-9*3;Cx=10e-9
def sim(Ron,Roff,L,Rdrv_on=1.2,Rdrv_off=.9,V=12,Rg=.5,Cgdq=110e-9*3,Vp=5.,di=0):
    # turn-off: ringing/undershoot of Vgs after the plateau, RLC
    out={}
    for nm,R,v0,v1 in(('on',Ron+Rdrv_on+Rg,0,V),('off',Roff+Rdrv_off+Rg,V,0)):
        C=Ciss+Cx;dt=1e-11;v=v0;i=0;pk=v0;T=[]
        for k in range(60000):
            i+=dt*((v1-v)-R*i)/L;v+=dt*i/C;T.append(v)
        T=np.array(T);over=(T.max()-v1) if nm=='on' else (v1-T.min());out[nm]=(round(over,2),round(R/2*np.sqrt(C/L),2))
    return out
def miller(Ron,Roff,L,tr_fets=3,Vdc=84,Rg=.5,Crss_lo=.35e-9):
    # HS turns on: dv/dt set by HS gate current, LS gate must stay below threshold
    Ig=(12-5.5)/(Ron+1.2+Rg)          # total for three
    Crss=Crss_lo*3;dvdt=Ig/Crss*1.0
    i=Crss*dvdt                         # same Crss on the low side
    C=Ciss+Cx;R=Roff+.9+Rg;dt=2e-11;t=Vdc/dvdt;v=0;iL=0;pk=0
    for k in range(int(min(t,400e-9)/dt)):
        iL+=dt*(v-R*iL-(.35 if iL>0 else 0))/L;v+=dt*(i-iL)/C;pk=max(pk,v)
    return round(dvdt/1e9,2),round(t*1e9),round(pk,2)
for Ron in(10,13,20):
    for Roff in(1,2.2,3.3):
        print('Ron',Ron,'Roff',Roff,'overshoot V, damping',sim(Ron,Roff,22e-9),'HS-on dv/dt V/ns, ns, LS gate bump V',miller(Ron,Roff,22e-9))
# switching loss at 150 Apk, 84 V, 25 kHz
f=25e3;Qsw=(110+9)*3e-9;Ip=150;Iav=2/np.pi*Ip;Irms2=Ip**2/2
for Ron in(10,13,20):
    ton=Qsw*(1)/((12-5.5)/(Ron+1.7));toff=Qsw/((5.5-.35)/(2.2+1.4))
    Psw=.5*84*Iav*(ton+toff)*f*3   # per half-cycle average, 3 phases
    Pc=3*Irms2*(2.8e-3*1.6/3)
    Qrr=3*110e-9*84*f*3
    print('Ron',Ron,'ton %.0f ns toff %.0f ns'%(ton*1e9,toff*1e9),'switch %.0f W cond %.0f W Qrr %.0f W total %.0f'%(Psw,Pc,Qrr,Psw+Pc+Qrr))
