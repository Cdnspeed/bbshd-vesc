# R12 half bridge with the real driver supply: boot capacitor, boot diode, long gate strips, shunt sense node.
import numpy as np,subprocess,tempfile,sys
from alt2 import model
M=model(1.6e-3,150,'11n','1.6n','28p','20n','4n',.007,1.1)
def deck(I,V,T,Ld,Ls,Lsh,Lk,Lg,Lhs,Ron,Roff,snub,dt,vt,Rhs,Rb,dcl):
    v=vt-(T-25)*.007;s='* r12\n'+M('mq',v,T)
    s+=f'.model av D(is=1e-12 rs=1m bv=145 ibv=1m cjo=1p)\n.model ds D({DS})\n.model bd D(is=1e-9 rs=0.75 n=1.3 cjo=30p tt=10n)\n.model sc D(is=1e-6 rs=0.15 n=1.05 cjo=150p)\n'
    s+=f'Vb bat 0 {V}\nLb bat b1 200n\nRb b1 vin 5m\nCbk vin c1 1980u ic={V}\nRbk c1 c2 6m\nLbk c2 0 2.5n\nCc vin c3 30u ic={V}\nRc c3 0 1m\n'
    s+=f'Lh vin dh {Ld}\nRdh vin dh 20\nLl lsc shi {Ls}\nRdl lsc shi 20\nLsh shi shr {Lsh}\nRdsh shi shr 20\nRsh shr shg .25m\nLk shg 0 {Lk}\nRdk shg 0 20\n'
    for k in(0,1):
        s+=f'MH{k} dh gh{k} sw mq\nML{k} sw gl{k} lsc mq\nLgh{k} ghx gh{k}x 3n\nRgh{k} gh{k}x gh{k} .05\nLgl{k} glx gl{k}x 3n\nRgl{k} gl{k}x gl{k} .05\nDh{k} sw dh av\nDl{k} lsc sw av\n'
    s+=CX
    if snub:s+=f'Rsl sw n1 {snub}\nLsl n1 n2 1.5n\nCsl n2 lsc 4.7n\n'
    # high side driver sits on HS pin; strip Lhs and optional Rhs between SW node and HS pin
    s+=f'Lhs sw hsx {Lhs}\nRlhs sw hsx 40\nRhs hsx hs {Rhs}\nChs hs 0 50p\nCbt hb hs .62u ic={VG-.8}\nRbt vdd vdr {Rb}\nDbt vdr hb bd\nVdd vdd 0 {VG}\n'
    if dcl:s+='Dcl 0 hs sc\n'
    s+=f'Bho ho0 hs V=v(hb,hs)*v(hi)\nBlo lo0 0 V={VG}*v(li)\nRho ho0 ho 1.1\nRlo lo0 lo 1.1\n'
    s+=f'Rgon ho gha {Ron}\nDgo gha0 ho ds\nRgof gha gha0 {Roff}\nLgH gha ghx {Lg}\nRgon2 lo gla {Ron}\nDgo2 gla0 lo ds\nRgof2 gla gla0 {Roff}\nLgL gla glx {Lg}\n'
    P=20e-6;d=dt*1e-9
    hi=f'0 0';li='0 1'
    for n in range(3):
        a=2e-6+n*P
        li+=f' {a} 1 {a+5e-9} 0 {a+10e-6+d} 0 {a+10e-6+d+5e-9} 1';hi+=f' {a+d} 0 {a+d+5e-9} 1 {a+10e-6} 1 {a+10e-6+5e-9} 0'
    s+=f'Vhi hi 0 PWL({hi})\nVli li 0 PWL({li})\nIload sw 0 PWL(0 0 100n 0 1.5u {I})\n'
    s+=f'.options method=gear reltol=2e-3 abstol=1e-6 vntol=1e-4 itl4=200\n.ic v(sw)=0 v(vin)={V} v(dh)={V} v(glx)={VG} v(gl0)={VG} v(gl1)={VG}\n.control\ntran 1n 62u 0 2n uic\n'
    s+='let wa=v(dh)-v(sw)\nlet wb=v(sw)-v(lsc)\nlet wc=v(gh0)-v(sw)\nlet wd=v(gl0)-v(lsc)\nlet we=v(hs)\nlet wf=v(hb)-v(hs)\nlet wg=v(shi)-v(shg)\nlet wh=v(shi)\nlet wi=v(vin)\nlet wj=i(Lh)\nlet wk=v(sw)\nlet wl=v(hb)\nset wr_singlescale\nwrdata OUT wa wb wc wd we wf wg wh wi wj wk wl\nquit\n.endc\n.end\n';return s
VG=11.8
OLD='Lsa ghx cxa 10n\nRsa ghx cxa 60\nCxh cxa sw 10n\nLsb glx cxb 5n\nRsb glx cxb 40\nCxl cxb lsc 10n\n'
NEWC='Lsa gh0x cxa 1.5n\nRsa gh0x cxa 20\nCxh cxa sw 10n\nLsb gl0x cxb 1.5n\nRsb gl0x cxb 20\nCxl cxb lsc 10n\n'
CX=OLD
NEG=[]
DS='is=2e-6 rs=0.09 n=1.05 cjo=100p'
D=dict(I=150,V=84,T=100,Ld=1.8e-9,Ls=1.4e-9,Lsh=.6e-9,Lk=1e-9,Lg=20e-9,Lhs=12e-9,Ron=33,Roff=10,snub=1.5,dt=600,vt=3.5,Rhs=1e-3,Rb=.2,dcl=0)
def run(**k):
    p={**D,**k};d=tempfile.mkdtemp(dir='/tmp/kc/root/tmp/ng');open(d+'/a.cir','w').write(deck(**p).replace('OUT',d[len('/tmp/kc/root'):]+'/o'))
    r=subprocess.run(['chroot','/tmp/kc/root','/usr/bin/ngspice','-b',d[len('/tmp/kc/root'):]+'/a.cir'],capture_output=True,text=True)
    A=np.loadtxt(d+'/o');t=A[:,0]
    if t[-1]<61e-6:print('SHORT',t[-1])
    m=t>18e-6;o={n:A[:,i+1] for i,n in enumerate(['vdsh','vdsl','vgh','vgl','hs','boot','sns','shi','vin','idh','sw','hb'])}
    w=lambda x,y:np.interp(x,t,y)
    a=42e-6;c=52e-6;dd=p['dt']*1e-9;z=np.trapezoid
    on=(t>a)&(t<a+2.5e-6);of=(t>c)&(t<c+2.5e-6)
    g=o['vgh'][of];g2=o['vgl'][of];tt=t[of]
    toff=tt[len(g)-np.argmax(g[::-1]>2.5)-1]-c
    neg=(o['hs']<-1)&(t>c)&(t<c+2.5e-6)
    bump=o['vgl'][(t>a+dd)&(t<a+2.5e-6)].max();bh=o['vgh'][(t>c+dd)&(t<c+2.5e-6)].max()
    # low-side gate off versus high gate on at turn on
    gl=o['vgl'][on];gh=o['vgh'][on];t1=t[on]
    s1=t1[len(gl)-1-np.argmax((gl[::-1]>2.5)&(t1[::-1]<a+dd))]-a
    s2=t1[np.argmax(gh>2.5)]-a
    hs=o['hs'][of];dtt=np.diff(tt,append=tt[-1]);NEG.append([round(float(np.sum(dtt[hs<-x])*1e9)) for x in(1,1.2,1.5,2,3,5)]+[round(float(np.interp(c+5.5e-7,t,o['hs'])),2)]);return dict(HSmax=o['hs'][m].max(),HBmax=o['hb'][m].max(),VupPk=o['vdsh'][m].max(),VloPk=o['vdsl'][m].max(),HSmin=o['hs'][of].min(),HSneg_ns=np.sum(np.diff(t,append=t[-1])[neg])*1e9,bootMax=o['boot'][m].max(),bootMin=o['boot'][m].min(),bumpL=bump,bumpH=bh,gLmin=o['vgl'][m].min(),gHmin=o['vgh'][m].min(),gmax=max(o['vgl'][m].max(),o['vgh'][m].max()),SnsMin=o['sns'][m].min(),SnsMax=o['sns'][m].max(),gapOff=(tt[np.argmax(g2>2.5)]-c-toff)*1e9,gapOn=(s2-s1)*1e9,vin=o['vin'][m].max(),
      Eon=(z((o['vdsh']*o['idh'])[on],t1)-p['I']**2*1.3e-3*2e-6)*1e3,Eoff=z((o['vdsh']*o['idh'])[of],tt)*1e3)
def show(n,**k):print(f'{n:34s}',' '.join(f'{a}={b:.2f}' if abs(b)<3 else f'{a}={b:.1f}' for a,b in run(**k).items()),flush=True)
if __name__=='__main__':
    show('phase A gate ~20nH');show('phase C gate ~35nH',Lg=35e-9,Lhs=25e-9);show('phase C 60nH',Lg=60e-9,Lhs=45e-9)
    show('C dead 460',Lg=35e-9,Lhs=25e-9,dt=460)
    show('C 60A',Lg=35e-9,Lhs=25e-9,I=60)
    show('C loop x0.65',Lg=35e-9,Lhs=25e-9,Ld=1.2e-9,Ls=.9e-9,Lsh=.4e-9,Lk=.6e-9)
    show('C loop x1.5',Lg=35e-9,Lhs=25e-9,Ld=2.7e-9,Ls=2.1e-9,Lsh=.9e-9,Lk=1.5e-9)
    show('C Vth low 2.9, hot',Lg=35e-9,Lhs=25e-9,vt=3.0,T=125)
    show('C Vth high, cold',Lg=35e-9,Lhs=25e-9,vt=4.0,T=0)
    show('C HS resistor 2.2',Lg=35e-9,Lhs=25e-9,Rhs=2.2);show('C HS clamp diode',Lg=35e-9,Lhs=25e-9,dcl=1);show('C HS 2.2 + clamp',Lg=35e-9,Lhs=25e-9,Rhs=2.2,dcl=1)
    show('C boot 2.2 ohm in VDD',Lg=35e-9,Lhs=25e-9,Rb=2.2)
    show('C Roff 15',Lg=35e-9,Lhs=25e-9,Roff=15);show('C Roff 20',Lg=35e-9,Lhs=25e-9,Roff=20)
    show('C no snubber',Lg=35e-9,Lhs=25e-9,snub=None)
