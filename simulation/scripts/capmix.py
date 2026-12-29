"""Bus ripple shared between several capacitor types: take the inverter's bus current from drive.go
(one ideal stiff bank), then split it in the frequency domain; battery through Rb+Lb is one more branch."""
from drive import go,HALL
import numpy as np,math,sys
def cur(I,f=25e3):
    # record at 0.1 us: total capacitor bank current with known bank; reconstruct inverter current = ib - C dv/dt - iel
    C=1320e-6;R=.047/6;Cc=30e-6
    o,a=go(T=.02,w_erpm=8000,Iq=I,rec=1,f=f,Cel=C,Resr=R,Ccer=Cc)
    n=len(o)//2;v=o[n:,8];ib=o[n:,9];q=o[n:,15]
    F=np.fft.rfftfreq(len(v),1e-7)[1:];w=2j*np.pi*F
    Vf=np.fft.rfft(v-v.mean())[1:]/len(v)*np.sqrt(2)
    Y=1/(R+1/(w*C))+w*Cc+1/(.055+w*1.5e-6)
    return F,Vf*Y         # rms phasors of inverter ripple current
def split(F,Iinv,banks,Ccer=30e-6):
    w=2j*np.pi*F;Y=[n/(esr+1/(w*c)+w*L) for n,c,esr,L,_ in banks]
    Yt=sum(Y)+1/(1/(w*Ccer)+.0003+w*.3e-9)+1/(.055+w*1.5e-6);V=Iinv/Yt
    ok=F<2e6
    return [math.sqrt((abs(V*y)[ok]**2).sum()) for y in Y],math.sqrt((abs(Iinv)[ok]**2).sum())
# n, C, ESR, ESL, rated A each at 100 kHz
Z=lambda n:(n,220e-6,.047,12e-9,2.21)
K=lambda n:(n,330e-6,.037,12e-9,2.82)
V=lambda n:(n,150e-6,.040,8e-9,3.9)
H=lambda n:(n,47e-6,.025,5e-9,3.5)
h=lambda n:(n,33e-6,.035,5e-9,3.3)
Y82=lambda n:(n,82e-6,.040,6e-9,3.1)
N=lambda n:(n,100e-6,.050,6e-9,2.65)
B={'6 ZLJ220 (R11)':[Z(6)],'6 KYC330':[K(6)],'6 KYC330 half ESR':[(6,330e-6,.0185,12e-9,2.82)],'6 VPX150':[V(6)],'6 VPX150 half ESR':[(6,150e-6,.02,8e-9,3.9)],'8 VPX82':[Y82(8)],'12 VPX82':[Y82(12)],'6 NPL100':[N(6)],
'6 A782-47':[H(6)],'8 A782-47':[H(8)],'12 A782-47':[H(12)],'6 ZLJ + 6 A782-47':[Z(6),H(6)],'6 KYC + 6 A782-47':[K(6),H(6)],'6 KYC + 4 A782-33':[K(6),h(4)],'3 KYC + 3 VPX':[K(3),V(3)],'6 KYC330 (two 16mm 560) ':[K(6),(2,560e-6,.031,14e-9,3.24)]}
if __name__=='__main__':
    for f in(25e3,40e3):
        D={I:cur(I,f) for I in(60,150)}
        print('PWM',f)
        for n,b in B.items():
            s=f'{n:28s} C {sum(x[0]*x[1] for x in b)*1e6:5.0f} |'
            for I in(60,150):
                i,t=split(*D[I],b);s+=f' {I}A tot {t:.1f}: '+' + '.join(f'{x:.1f}/{y[0]*y[4]:.1f} ({x/(y[0]*y[4]):.2f}x, {x*x*y[2]/y[0]**2:.2f}W ea)' for x,y in zip(i,b))+' |'
            print(s)
