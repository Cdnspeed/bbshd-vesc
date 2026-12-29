import hb,json
from concurrent.futures import ThreadPoolExecutor as P
S={}
def add(n,**k):S[n]=k
for I in (10,40,75,110,150,200):add(f'I{I}',I=I)
add('cold',I=150,T=25);add('hot125',I=150,T=125)
add('L6+2',I=150,Lloop=6e-9,Lcs=2e-9);add('L1.5+1',I=150,Lloop=1.5e-9,Lcs=1e-9)
add('vth+-.5',I=150,dvt=.5)
add('vth low 2.4 125C',I=150,vt=2.7,T=125)
add('gate 45nH',I=150,Lg=45e-9)
for d in(300,600,700):add(f'dead{d}',I=150,dt=d)
add('Roff1',I=150,Roff=1.0);add('Roff3.3',I=150,Roff=3.3);add('Ron20',I=150,Ron=20);add('Ron15',I=150,Ron=15);add('Ron5',I=150,Ron=5);add('noCgs',I=150,Cx=1e-12)
add('noCgs Roff1',I=150,Cx=1e-12,Roff=1.)
add('shrimp-ish 60V',I=150,V=60)
def f(n):
    k=S[n];o=hb.run(**k);return n,hb.ana(o,k['I'],k.get('V',84),k.get('dt',460)*1e-9)
if __name__=='__main__':
    R=dict(P(4).map(f,S));json.dump({n:{k:float(v) for k,v in r.items()} for n,r in R.items()},open('sw.json','w'))
    K=['Eon_mJ','Eoff_mJ','Els_on_mJ','VdsH_pk','VdsL_pk','Ipk_HS','Vgl_bump','tr_ns','tf_ns','t_off_delay','HSgate<2V_ns','LSgate>2V_ns','lsn_min','lsn_pk','sw_min']
    print('%-18s'%'',' '.join('%9s'%k[:9] for k in K))
    for n,r in R.items():print('%-18s'%n,' '.join('%9.2f'%r.get(k,float('nan')) for k in K))
