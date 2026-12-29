# half-bridge double-pulse deck, 3 separate MOSFETs per switch, ngspice VDMOS
import subprocess,re,sys,json
TT=12e-9
MOD=lambda n,vt,T:f'''.model {n} VDMOS(nchan vto={vt} kp=1100 mtriode=1 rd={2.2e-3*(1+ (T-25)*.0065):.3e} rs=0.45m rg=1.5 cgs=10.5n cgdmax=6n cgdmin=0.33n a=0.35 cjo=9n vj=0.8 m=0.60 is=2e-10 n=1.2 rb=0.7m tt={TT:.3e} ksubthres=0.1)\n'''
def deck(I=150,V=84,Lloop=2.5e-9,Lcs=1.6e-9,Lg=22e-9,Ron=10,Roff=2.2,T=100,dvt=0.0,vt=3.2,dt=460,Cx=10e-9,tstop=9e-6,Lgate_leg=2e-9,side=1):
    # side=1 : current out of the node (low-side diode freewheels, HS hard-switched)
    vt=vt-(T-25)*0.007
    s='* hb\n'+''.join(MOD(f'm{k}',vt+d,T) for k,d in enumerate((-dvt,0,dvt)))
    s+='.model av D(is=1e-12 rs=2m bv=108 ibv=1m cjo=1p)\n'
    s+=f'.model ds D(is=2e-6 rs=0.09 n=1.05 cjo=100p)\n'
    s+=f'Vb bat 0 {V}\nLb bat b1 200n\nRb b1 vin 5m\nCbk vin c1 1320u ic={V}\nRbk c1 c2 9m\nLbk c2 0 2.5n\nCc vin c3 10u ic={V}\nRc c3 0 1.0m\n'
    s+=f'Lh vin dh {Lloop*.55:.3e}\nRdh vin dh 20\nLl lsc lsb {Lloop*.45-0:.3e}\nRdl lsc lsb 20\n'
    # low side source -> shunt (common source part for the driver return)
    s+=f'Lcs lsb sh1 {Lcs:.3e}\nRcsd lsb sh1 10\nRsh sh1 0 0.25m\n'
    for k in range(3):
        s+=f'MH{k} dh gh{k} sw m{k}\nML{k} sw gl{k} lsc m{k}\nLgh{k} ghx gh{k}x {Lgate_leg}\nRgh{k} gh{k}x gh{k} 0.05\nLgl{k} glx gl{k}x {Lgate_leg}\nRgl{k} gl{k}x gl{k} 0.05\n'
    s+=f'DavH sw dh av\nDavL lsc sw av\nCxh ghx sw {Cx}\nCxl glx lsc {Cx}\n'
    # drivers: 12 V sources, output resistance 1.4 up 0.9 down approximated by 1.1
    s+=f'Vboot hb sw 11.0\nBho ho0 sw V=11.2*v(hi)\nBlo lo0 0 V=11.8*v(li)\nRho ho0 ho 1.1\nRlo lo0 lo 1.1\n'
    s+=f'Rgon ho gha {Ron}\nDgo gha0 ho ds\nRgof gha gha0 {Roff}\nLgH gha ghx {Lg}\nRgon2 lo gla {Ron}\nDgo2 gla0 lo ds\nRgof2 gla gla0 {Roff}\nLgL gla glx {Lg}\n'
    d=dt*1e-9
    a,b,c,e=1e-6,3.5e-6,6e-6,8e-6   # LS on first, HS on, LS on again
    if side==1:
        # LI high until a ; HI from a+d to c ; LI from c+d
        s+=f'Vli li 0 PWL(0 1 {a} 1 {a+5e-9} 0 {c+d} 0 {c+d+5e-9} 1)\nVhi hi 0 PWL(0 0 {a+d} 0 {a+d+5e-9} 1 {c} 1 {c+5e-9} 0)\n'
    s+=f'Iload sw 0 PWL(0 0 20n 0 700n {I})\n'
    s+=f'.options method=gear reltol=2e-3 abstol=1e-6 vntol=1e-4 itl4=200 temp=27\n.ic v(sw)=0 v(vin)={V} v(glx)=11.8 v(gl0)=11.8 v(gl1)=11.8 v(gl2)=11.8\n'
    s+=f'.control\ntran 0.5n {tstop} 0 1n uic\nlet vdsh=v(dh)-v(sw)\nlet vdsl=v(sw)-v(lsc)\nlet vgh=v(gh1)-v(sw)\nlet vgl=v(gl1)-v(lsc)\nlet vghx=v(ghx)-v(sw)\nlet vglx=v(glx)-v(lsc)\n'
    s+='let idh=i(Lh)\nlet idl=-1*i(Ll)\nlet lsn=v(lsb)\n'
    s+='set wr_singlescale\nset wr_vecnames\nwrdata OUT vdsh vdsl vgh vgl vghx vglx idh i(Lcs) v(sw) lsn v(vin)\nquit\n.endc\n.end\n'
    return s
import numpy as np,os,tempfile
def run(**k):
    d=tempfile.mkdtemp();open(d+'/a.cir','w').write(deck(**k).replace('OUT',d+'/o'))
    r=subprocess.run(['ngspice','-b',d+'/a.cir'],capture_output=True,text=True,timeout=300)
    try:
        A=np.loadtxt(d+'/o',skiprows=1)
    except Exception: print(r.stdout[-1500:],r.stderr[-1500:]);raise
    N=['t','vdsh','vdsl','vgh','vgl','vghx','vglx','idh','ils','sw','lsn','vin']
    return {n:A[:,i] for i,n in enumerate(N)}
def ana(o,I,V=84,dt=460e-9):
    t=o['t'];a,c=1e-6,6e-6
    m=lambda x,y:(t>=x)&(t<y)
    iH=o['idh'];res={}
    on=m(a,a+2.4e-6);off=m(c,c+2.4e-6)
    tz=np.trapezoid
    P=o['vdsh']*iH
    res['Eon_mJ']=tz(P[on],t[on])*1e3-I*I*1.2e-3*1.5e-6*1e3
    res['Eoff_mJ']=tz(P[off],t[off])*1e3
    # low side dissipation incl. shoot through around on
    PL=o['vdsl']*(iH-I);res['Els_on_mJ']=tz(PL[on],t[on])*1e3
    res['VdsH_pk']=o['vdsh'][off].max();res['VdsL_pk']=o['vdsl'][on].max()
    res['Ipk_HS']=iH[on].max()
    k=m(a+dt,a+2.4e-6);res['Vgl_bump']=o['vgl'][k].max();res['Vglx_min']=o['vglx'].min()
    s=o['sw'];tt=t[on];w=s[on]
    try:
        t1=tt[np.argmax(w>.1*V)];t2=tt[np.argmax(w>.9*V)];res['tr_ns']=(t2-t1)*1e9;res['t_on_delay']=(t1-a-dt)*1e9
    except:pass
    tt=t[off];w=s[off];t1=tt[np.argmax(w<.9*V)];t2=tt[np.argmax(w<.1*V)];res['tf_ns']=(t2-t1)*1e9;res['t_off_delay']=(t1-c)*1e9
    # time HS gate falls below 2 V after c, vs LS gate above 2 V
    g=o['vgh'][off];g2=o['vgl'][off]
    res['HSgate<2V_ns']=(tt[len(g)-np.argmax(g[::-1]>2)-1]-c)*1e9
    res['LSgate>2V_ns']=(tt[np.argmax(g2>2)]-c)*1e9
    res['lsn_pk']=max(abs(o['lsn'].max()),abs(o['lsn'].min()));res['lsn_min']=o['lsn'].min()
    res['sw_min']=o['sw'].min()
    return res
if __name__=='__main__':
    for I in (150,):
        r=ana(run(I=I),I);print(I,{k:round(float(v),2) for k,v in r.items()})
