import inspect,hb,math
src=inspect.getsource(hb.deck)
def mkdeck(N,bv):
    s=src.replace('range(3)',f'range({N})').replace('enumerate((-dvt,0,dvt))','enumerate((-dvt,dvt,0))').replace('bv=108',f'bv={bv}').replace('rs=2m bv','rs=1m bv')
    ns={'MOD':lambda *a:hb.MOD(*a)};exec(s,ns);return ns['deck']
def model(rd,kp,cgs,cgdx,cgdn,cjo,tt,tc,rg):
    return lambda n,vt,T:f'.model {n} VDMOS(nchan vto={vt} kp={kp} mtriode=1 rd={rd*(1+(T-25)*tc):.3e} rs=0.2m rg={rg} cgs={cgs} cgdmax={cgdx} cgdmin={cgdn} a=0.35 cjo={cjo} vj=0.8 m=0.5 is=2e-10 n=1.2 rb=0.5m tt={tt} ksubthres=0.1)\n'
o=hb.MOD,hb.deck
# name: model, number per switch, breakdown, threshold, rds typ, hot factor
C={'IRF7769L1 100V x3':(hb.MOD,3,108,3.2,2.8,1.45,0),
 'IPTC017N12 120V x2':(model(1.25e-3,130,'8.1n','1.4n','40p','21n','5n',.007,1.1),2,129,3.6,1.46,1.55,1),
 'IPTC020N13 135V x2':(model(1.6e-3,150,'11n','1.6n','28p','20n','4n',.007,1.1),2,145,3.5,1.8,1.55,1),
 'IPTC025N15 150V x2':(model(1.9e-3,110,'7.5n','1.3n','25p','22.4n','6n',.007,1.06),2,161,4.0,2.1,1.6,1)}
def one(nm,I=150,Ron=10,Roff=2.2,L=(2.5e-9,1.6e-9),snub=None,dt=460):
    M,N,bv,vt,rds,k,tolt=C[nm];hb.MOD=M;d=mkdeck(N,bv)
    a,b=L;a+=1.5e-9*tolt
    hb.deck=(lambda **q:d(**q).replace('Iload sw',f'Rsl sw n1 {snub}\nLsl n1 n2 1.5n\nCsl n2 lsc 4.7n\nIload sw',1)) if snub else d
    r=hb.ana(hb.run(I=I,vt=vt,Ron=Ron,Roff=Roff,Lloop=a,Lcs=b,dt=dt),I,dt=dt*1e-9);return r
if __name__=='__main__':
    for nm in C:
        M,N,bv,vt,rds,k,_=C[nm]
        print('==',nm,'| conduction W hot at 60,100,150:',[round(3*I*I/2*rds*1e-3*k/N) for I in(60,100,150)])
        for Ron,Roff in((10,2.2),(20,4.7),(33,10),(47,15)) if N==2 else((10,2.2),):
            for sn in(None,1.5):
                r=one(nm,Ron=Ron,Roff=Roff,snub=sn);w=one(nm,Ron=Ron,Roff=Roff,snub=sn,L=(6e-9,2e-9));s=one(nm,I=60,Ron=Ron,Roff=Roff,snub=sn)
                E=r['Eon_mJ']+r['Eoff_mJ']+r['Els_on_mJ'];e6=s['Eon_mJ']+s['Eoff_mJ']+s['Els_on_mJ']
                f=lambda E,f_:3*E*1e-3*f_*2/math.pi
                print(f'  R {Ron}/{Roff} snub {sn}: E150 {E:.2f} mJ  switching W@25k {f(E,25e3):.0f}  60A {f(e6,25e3):.0f} | peaks H {r["VdsH_pk"]:.0f} L {r["VdsL_pk"]:.0f}  pess. H {w["VdsH_pk"]:.0f} L {w["VdsL_pk"]:.0f} | tr {r["tr_ns"]:.0f} tf {r["tf_ns"]:.0f} gate off {r["HSgate<2V_ns"]:.0f} bump {r["Vgl_bump"]:.1f}')
