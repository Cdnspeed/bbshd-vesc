exec(open('new2.py').read().split('def rep(')[0])
for Vin in(84.,42.):
  for nm,b in(('typ',TYP),('worst',WC),('small',WC2)):
    for C in(13e-6,18e-6):
      r=[]
      for R,L in((.02,30e-9),(.1,.3e-6),(.25,1e-6),(.25,2e-6),(.3,4e-6)):
        o=run(dict(b,C12=30e-6),Vin=Vin,tshort=12e-3,tunshort=17e-3,Rcab=R,Lcab=L,rec=4,T=13e-3,Cout4=C);m=o[o[:,0]>12e-3];r.append(round(m[:,5].min(),2))
      print(Vin,nm,C,r)
