from key9 import *
for t in('typ 1.9','min 1.4','min hot 1.15'):
  for rail in('4k','2k'):
    print(t,rail,'idle',s(pt(TH[t],'BTN',0,1,rail=rail)),'| bat on KEY',s(pt(TH[t],'BTN',0,1,key='bat',rail=rail)), '| leak on at',[k for k in('5meg','2meg','1500k','1meg','700k','500k','400k','300k','200k') if pt(TH[t],'BTN',0,1,key=k,rail=rail)['en']>1.5][:1])
