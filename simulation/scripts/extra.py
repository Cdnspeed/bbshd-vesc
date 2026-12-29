import hb,math
from drive import go
print('dead/Roff study at 150 and 200 A, slow corner: 125 C, low Vth')
for Ro,Rn in((2.2,10),(3.3,10),(4.7,10),(3.3,15),(1,10)):
  for d in(460,600,700):
    r=hb.ana(hb.run(I=150,Roff=Ro,Ron=Rn,dt=d,T=125,vt=2.7),150,dt=d*1e-9);q=hb.ana(hb.run(I=150,Roff=Ro,Ron=Rn,dt=d),150,dt=d*1e-9)
    print(Ro,Rn,d,'gap ns typ %.0f slow %.0f'%(q['LSgate>2V_ns']-q['HSgate<2V_ns'],r['LSgate>2V_ns']-r['HSgate<2V_ns']),'Vpk H %.0f L %.0f'%(q['VdsH_pk'],q['VdsL_pk']),'E %.2f'%(q['Eon_mJ']+q['Eoff_mJ']),'bump %.1f'%r['Vgl_bump'],'shoot mJ %.2f'%r['Els_on_mJ'])
for V in(84,80,75,72,67):
  print(V,'V bus peak at 150 A:',*['L %.1f nH H %.0f L %.0f |'%((a+b)*1e9,*(lambda r:(r['VdsH_pk'],r['VdsL_pk']))(hb.ana(hb.run(I=150,V=V,Lloop=a,Lcs=b),150,V=V))) for a,b in((1.5e-9,1e-9),(2.5e-9,1.6e-9),(6e-9,2e-9))])
hb.TT=25e-9;r=hb.ana(hb.run(I=150),150);print('slower body diode: Vpk',r['VdsH_pk'],r['VdsL_pk'],r['Eon_mJ']);hb.TT=6e-9;r=hb.ana(hb.run(I=150),150);print('faster: ',r['VdsH_pk'],r['VdsL_pk'],r['Eon_mJ'])
for f in(18e3,20e3,25e3):
    o,a=go(T=.03,w_erpm=8000,Iq=150,f=f,rec=1000);o2,b=go(T=.06,w_erpm=8000,Iq=150,f=f,rec=1000);P=(b[:3]-a[:3])/.03;print(f,'FET W',P.sum().round(),'cap A',round(math.sqrt((b[3]**2*.06-a[3]**2*.03)/.03),1))
for tot in(160,320):print('FET total',tot,'W: per MOSFET %.1f W, junction above metal case %.0f C (1.2 C/W part + 3 C/W pad)'%(tot/18,tot/18*4.2))
