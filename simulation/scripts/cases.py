import numpy as np,json,math,pickle
from drive import go
R={}
# 1 launch: 125 kg bike+rider, motor turns 8.87x the wheel, 0.33 m wheel, flat ground + air drag
G=8.87;r=.33;J=125*(r/G)**2+2e-4
cl=125*9.81*.012*r/G/.95;kl=.5*1.2*.6*(r/G)**3/.95
o,a=go(T=6,w_erpm=0,Iq=150,ramp=150/.3,J=J,cload=cl,kload=kl,fix=0,rec=100,tbatt=1e9)
R['launch']=(o,a);E=o[:,11]
t=o[:,0];v=o[:,6]/60/4*2*math.pi/G*r*3.6
print('launch: peak phase',round(a[9],1),'Vbus min',round(o[:,8].min(),1),'max batt',round(np.convolve(o[:,9],np.ones(400)/400,'valid').max(),1),'speed at 1,2,3,5,6 s km/h',[round(v[np.searchsorted(t,x)-1]) for x in(1,2,3,5,6)],'erpm end',o[-1,6].round(),'motor winding C',round(a[10]))
print('  time at >=145 A:',round(((o[:,5]>143).mean()*6),2),'s; FET energy J',round(E[-1]),'max 1 s avg W',round(max(np.interp(x+1,t,E)-np.interp(x,t,E) for x in np.arange(0,5,.1))))
i5=(t>.01)
# torque ripple at crawl
m=(t>.32)&(t<.6);print('  torque ripple first 0.3 s: mean',o[m,7].mean().round(1),'min',o[m,7].min().round(1),'max',o[m,7].max().round(1))
# 2 gates off (KEY pulled / 12 V lost) with battery connected and with battery gone
def off(n,**k):
    o,a=go(T=.045,toff=.04,rec=1,**k);b=o[o[:,0]>.0399];R[n]=(b,a)
    print(f'{n:52s} bus max {a[7]:6.1f} V  batt min {b[:,9].min():7.1f} A  current gone after {1e6*(b[np.argmax(np.hypot(b[:,4],b[:,5])<2),0]-.04):.0f} us  TVS J {a[8]:.2f}')
off('KEY off at 150 A, 8000 erpm, battery on',w_erpm=8000)
off('KEY off at 150 A, 13000 erpm, battery on',w_erpm=13000)
off('KEY off, 100 A battery, long 3 uH leads',w_erpm=13000,Lb=3e-6)
off('battery cut + gates off, 150 A 8000 erpm',w_erpm=8000,tbatt=.04)
off('battery cut + gates off, 150 A 13000 erpm',w_erpm=13000,tbatt=.04)
off('same with 94 V surge diode',w_erpm=13000,tbatt=.04,tvs=94.4)
off('battery cut at 60 A',w_erpm=13000,Iq=60,tbatt=.04)
off('field weakening 30 A, 26000 erpm, battery on',w_erpm=26000,Iq=30,erpm=60000,fw=60)
off('field weakening 30 A, 26000 erpm, battery cut',w_erpm=26000,Iq=30,erpm=60000,fw=60,tbatt=.04)
for e in(18000,20000,22000,24000,26000):print('erpm',e,'back EMF line peak V',round(e/60*2*math.pi*.020798*math.sqrt(3),1))
# 3 plug-in
def plug(R_,L,V=84,C=1320e-6,resr=.0078):
    i=0.;v=0.;dt=2e-8;pk=0;ip=0
    for k in range(60000):
        i+=dt*(V-i*(R_+resr)-v)/L;i=max(i,0) if v>V else i;v+=dt*i/C;pk=max(pk,v+i*resr);ip=max(ip,i)
        if i==0 and v>1:break
    return pk,ip
for R_,L in((.055,1.5e-6),(.04,2e-6),(.07,1e-6),(.03,1.5e-6)):print('plug-in R',R_,'L',L,'peak V %.1f  peak A %.0f'%plug(R_,L))
pickle.dump(R,open('cases.pkl','wb'))
# 4 dead time and hall offsets
for d in(300e-9,460e-9,600e-9,800e-9):
    o,a=go(T=.05,w_erpm=1500,Iq=20,dead=d,rec=5);b=o[len(o)//2:];im=np.hypot(b[:,4],b[:,5]);print('dead',d,'20 A at 1500 erpm: current p-p',round(im.max()-im.min(),1))
