from key8b import T,op
import math
print('--- BTN with R112 smaller, no R201')
for r in('49.9k','30k','22k'):
    print(r,[(n,'idle %.2f 1M %.2f 300k %.2f press84 %.2f press60 %.2f press48 %.2f held60 %.2f'%tuple([op(v,R201=None,R112=r)['en'],op(v,R201=None,R112=r,key='1meg')['en'],op(v,R201=None,R112=r,key='300k')['en']]+[op(v,R201=None,R112=r,key='gnd',Vb=b)['en'] for b in(84,60,48)]+[op(v,R201=None,R112=r,q102=1,Vb=60)['en']])) for n,v in T.items() if n in('DMP min','IRLML max')])
print('--- data wires')
for C in(1e-9,4e-9):
    print('UART 220R with %.0f nF: 10-90%% %.2f us, bit at 115200 8.68 us, at 1200 833 us'%(C*1e9,2.2*220*C*1e6))
    print('CAN, 60 ohm bus, %.0f nF each wire: recessive edge to 0.5 V from 2 V in %.0f ns of a 4000 ns bit (250k), 2000 ns (500k)'%(C*1e9,60*C/2*math.log(4)*1e9))
