import r16 as r
C=dict(Lg=35e-9,Lhs=25e-9);r.DS='is=1e-6 rs=0.22 n=1.05 cjo=120p';r.VG=12.4
for n,k in(('A',{}),('C',C),('C x1.5',dict(C,Ld=2.7e-9,Ls=2.1e-9,Lsh=.9e-9,Lk=1.5e-9)),('C hot',dict(C,vt=3.0,T=125))):
  for v in('OLD','NEWC'):
    r.CX=getattr(r,v)
    try:
        o=r.run(**k);print(n,v,' '.join(f'{a}={o[a]:.2f}' for a in('VupPk','VloPk','HSmin','gmax','bumpL','bumpH','gapOff','gapOn','Eon','Eoff')),flush=True)
    except Exception as e:print(n,v,'ERR',e)
