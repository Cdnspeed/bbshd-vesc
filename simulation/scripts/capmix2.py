from capmix import *
KZ=lambda n:(n,220e-6,.049,12e-9,2.21)
B={'6 ZLJ220':[Z(6)],'6 KYC330':[K(6)],'6 KYC + 2 A782-33':[K(6),h(2)],'6 KYC + 2 A782-47':[K(6),H(2)],'6 VPX150 + 2 A782-33':[V(6),h(2)]}
for er in (30,60):
  print('erpm x', er)
for I in(45,50,60,75,100,150):
    D=cur(I)
    for n,b in B.items():
        i,t=split(*D,b,);print(I,n,'tot %.1f'%t,' '.join('%.1f/%.1f=%.2f'%(x,y[0]*y[4],x/(y[0]*y[4])) for x,y in zip(i,b)))
    for cc in(60e-6,120e-6):
        i,t=split(*D,[K(6)],Ccer=cc);print('   ceramics eff',cc,'KYC %.1f'%i[0])
