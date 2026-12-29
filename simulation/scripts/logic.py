import numpy as np,math
# --- 12 V converter: LM5164 constant on time, type 1 ripple injection, SPICE-free time stepping
def buck(vin,load,T=8e-3,en_off=None,Cout=38e-6,L=68e-6,Rl=.132):
    Ron=100e3;fs=12*2500/(Ron/1e3)*1e3 if 0 else 300e3
    dt=1e-8;i=0;v=0.;vr=0.;vfb=0.;ph=0;tl=0;R=[];t=0;Rt,Rb=442e3,49.9e3
    # nodes: x (between 357k and 3.3nF to Vout) , fb with 56 pF to x
    vx=0;ipk=0;tr=[]
    Cb,Ca=56e-12,3.3e-9
    n=int(T/dt);hs=False;vfbn=0
    for k in range(n):
        t=k*dt;ref=1.2*min(1,t/3e-3)
        on_ok=en_off is None or t<en_off
        ton=12/(vin*300e3)*1.0
        if hs and t-tl>ton: hs=False;tl=t
        if not hs and on_ok and vfbn<ref and t-tl>50e-9 and i<1.5: hs=True;tl=t
        sw=vin if hs else (0 if i>0 else v)
        i+=dt*(sw-v-i*Rl)/L;i=max(i,0) if not hs else i
        ld=load(t,v);v+=dt*(i-ld)/Cout;v=max(v,0)
        dx=((sw-vx)/357e3-(vx-v)*0)/Ca*dt+dt*(i-ld)/Cout
        vx+=dx-0;
        # fb: divider plus 56 pF from x
        vfbn+=dt*((v-vfbn)/Rt-vfbn/Rb)/Cb+dx;ipk=max(ipk,i)
        if k%20==0:tr.append((t,v,i))
    return np.array(tr),ipk
gate=.72e-6*6*25e3
def load(t,v): return (gate+.13)*min(1,v/6)          # gate drive + 5 V converter feeding 3.3 V, CAN, halls
if __name__=='__main__':
    print('gate drive current from 12 V: %.0f mA'%(gate*1e3))
    for vin in(84,60,30):
        a,ip=buck(vin,load);b=a[a[:,0]>6e-3];print('12 V rail at',vin,'V in: %.2f V, ripple %.0f mV, coil peak %.2f A (limit 1.5)'%(b[:,1].mean(),1e3*np.ptp(b[:,1]),ip))
    a,ip=buck(84,load,en_off=6e-3);t=a[:,0]-6e-3
    for x in(11,7,6.5): print('12 V rail falls below',x,'V',round(1e3*t[(t>0)&(a[:,1]<x)][0],2),'ms after the converter stops')
    # KEY
    R1,R2,C=680e3,49.9e3,1.7e-6
    for V in(84,60):
        ve=V*R2/(R1+R2);tau=C*R1*R2/(R1+R2)
        print('KEY',V,'V: EN %.2f V, on after %.0f ms'%(ve,-tau*math.log(1-1.5/ve)*1e3),' off after: KEY left open %.0f ms, KEY pulled to ground %.0f ms'%(C*R2*math.log(ve/1.4)*1e3,tau*math.log(ve/1.4)*1e3))
        vk=V*10/367;print('   processor KEY pin %.2f V, falls below half in %.1f ms (open)'%(vk,.7*1e-7*10e3*1e3))
    print('KEY turn on/off battery level %.1f / %.1f V'%(1.5*(R1+R2)/R2,1.4*(R1+R2)/R2))
    for r in(2e3,10e3):print('phase divider 66.5k /',r,': 84 V ->',round(84*r/(r+66.5e3),2),'V; pin reaches 3.3 V at',round(3.3*(r+66.5e3)/r,1),'V phase; into a 3.6 V clamp',round((84-3.6)/66.5-3.6/(r/1e3),2),'mA')
    print('battery sense 84 V ->',round(84*2/68.5,3),'V; full scale',round(3.3*68.5/2,1),'V')
    print('current sense: full scale +-%.0f A, one ADC step %.2f A, 150 A -> %.3f V'%(1.65/5e-3,3.3/4095/5e-3,1.65+.75))
    # current amp settle: 350 kHz single pole, 220R/1nF
    dt=1e-9;x=y=0
    ts=None;Y=[]
    for k in range(6000):
        x+=dt*(1-x)*2*math.pi*350e3;y+=dt*(x-y)/.22e-6;Y.append(y)
    Y=np.array(Y);tt=np.arange(6000)*1e-9
    print('current sense settles to 5%% in %.2f us, 1%% in %.2f us'%(tt[np.argmax(Y>.95)]*1e6,tt[np.argmax(Y>.99)]*1e6))
    for f in(25e3,18e3):print(' at',f,'highest duty with settled 1%% reading: %.0f %%'%(100*(1-2*f*(tt[np.argmax(Y>.99)]+.6e-6))))
    print('throttle 4.2 V ->',4.2*2/3,'; hall 5 V through 10k into 5 V tolerant pin; speed',round(5*2/4.5,2))
    print('bootstrap dip: typ %.1f V, max gate charge %.1f V (1 uF, 0.6 uF left at 11 V)'%(.72/.6,1.05/.6))
