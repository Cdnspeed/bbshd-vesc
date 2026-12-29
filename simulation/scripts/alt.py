import hb,math
# IRF7779L2: 150 V, 9 mohm typ, Vth 4, Qg 97 nC, Qgd 33 nC, Ciss 6660, Crss 180, Coss 840 pF
old=hb.MOD
def new(n,vt,T):return f'.model {n} VDMOS(nchan vto={vt} kp=170 mtriode=1 rd={7.6e-3*(1+(T-25)*.0085):.3e} rs=0.45m rg=1.5 cgs=6.4n cgdmax=2.2n cgdmin=0.1n a=0.35 cjo=5.5n vj=0.8 m=0.55 is=2e-10 n=1.2 rb=1.5m tt={hb.TT*1.5:.3e} ksubthres=0.1)\n'
base=hb.deck
for nm,M,vt,bv in(('7769 100V',old,3.2,108),('7779 150V',new,4.4,162)):
    hb.MOD=M;hb.deck=lambda bv=bv,**k:base(**k).replace('bv=108',f'bv={bv}')
    for I in(60,150):
        for a,b in((2.5e-9,1.6e-9),(6e-9,2e-9)):
            r=hb.ana(hb.run(I=I,vt=vt,Lloop=a,Lcs=b),I);print(nm,I,'A L',round((a+b)*1e9,1),{k:round(r[k],2) for k in('Eon_mJ','Eoff_mJ','VdsH_pk','VdsL_pk','HSgate<2V_ns')})
for I in(60,100,150):
  for n,rd,k in(('7769 typ',2.8,1.45),('7769 max',3.5,1.45),('7779 typ',9.0,1.75),('7779 max',11,1.75)):print(I,n,'conduction W all phases, hot',round(3*(I*I/2)*rd*1e-3*k/3))
