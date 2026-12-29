from drive import go
for nm,C,R in(('ZLJ',1320,.047/6),('KYC',1980,.037/6),('VPX',900,.04/6),('A782x6',282,.025/6),('A782x12',564,.025/12),('VPX -20%',720,.04/6),('KYC -20%',1584,.037/6)):
    r=[]
    for w in(8000,13000):
      for t in(1e9,.04):
        o,a=go(T=.045,toff=.04,w_erpm=w,rec=1,tbatt=t,Cel=C*1e-6,Resr=R);r.append('%.0f'%o[o[:,0]>=.04][:,8].max())
    print(nm,C,'[8000 KEYoff, cut |13000 same]',r)
