from drive import go
for C in(132,300,516,700,900,1320):
    r=[]
    for w in(8000,13000):
      for t in(1e9,.04):
        o,a=go(T=.045,toff=.04,w_erpm=w,rec=1,tbatt=t,Cel=C*1e-6,Resr=.01);r.append('%.0f'%o[o[:,0]>=.04][:,8].max())
    print(C,'uF [8000: KEY off, battery cut | 13000 same]',r)
