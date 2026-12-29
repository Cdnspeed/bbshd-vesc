from key8 import *
import re
def tran(net,T,meas,ic=''):
    o=ng(net+ic,f'tran 20u {T} uic\n'+'\n'.join(meas));return {m[0]:float(m[1]) for m in re.findall(r'^(\w+)\s*=\s*(\S+)',o,re.M)}
T={'DMP min':P['DMP3098L min'],'DMP typ':P['DMP3098L typ'],'IRLML min':P['IRLML9301 min'],'IRLML max':P['IRLML9301 max']}
print('--- leak to ground on KEY that switches the board on (HELD)')
for n,v in T.items():
    a=[]
    for r in ('5meg','2meg','1meg','500k','300k','200k','150k','100k'):
        a.append(r+(':ON' if op(v,mode='HELD',key=r)['en']>1.5 else ':off'))
    print(n,a)
print('--- fixes, fitted per display')
for n,v in T.items():
    r=lambda **k:op(v,**k)
    print(n,'HELD set, no R111: on 84 %.2f, on 60 %.2f, off open %.2f, off 1k %.2f'%(r(mode='HELD',R111=None,key='bat')['en'],r(mode='HELD',R111=None,key='bat',Vb=60)['en'],r(mode='HELD',R111=None)['en'],r(mode='HELD',R111=None,key='1k')['en']),
     '| BTN set, no R201: idle %.2f, leak1M %.2f leak 300k %.2f leak 100k %.2f, press84 %.2f press60 %.2f press48 %.2f, 84 on KEY EN %.2f PA3 %.1f'%tuple([r(R201=None)['en'],r(R201=None,key='1meg')['en'],r(R201=None,key='300k')['en'],r(R201=None,key='100k')['en']]+[r(R201=None,key='gnd',Vb=b)['en'] for b in(84,60,48)]+[r(R201=None,key='bat')[x] for x in('en','pa3')]))
print('--- running, button not pressed: firmware sees pressed below 1.35 V at KEY, minus 1.35 to 2')
for R in('680k',None):
    print(R,[(b,round(op(T['DMP typ'],q102=1,Vb=b,R201=R)['pa3']*4.57,2),round(op(T['DMP typ'],q102=1,Vb=b,R201=R,key='gnd')['pa3']*4.57,2)) for b in(84,72,60,48,42)])
print('--- timing')
for Vb in(84,60):
  for R in('680k',None):
    v=T['DMP typ']
    n=ckt(v,Vb=Vb,R201=R).replace(f'Vb BAT 0 {Vb}',f'Vb BAT 0 PWL(0 0 1u {Vb})')
    ps='\nSb KEY kg pg 0 SW\nRkg kg 0 500\nVpg pg 0 PWL(0 0 .5 0 .50001 1)\n.model SW SW(VT=.5 RON=1 ROFF=1e12)\n'
    print(Vb,'BTN R201',R,tran(n+ps,.8,['meas tran pluginpk MAX v(EN) from=0 to=.49','meas tran ton TRIG v(pg) VAL=.5 RISE=1 TARG v(EN) VAL=1.5 RISE=LAST']))
    n2=ckt(v,Vb=Vb,R201=R).replace('Vq QG 0 0','Vq QG 0 PWL(0 3.3 .6 3.3 .60001 0)')
    print('   off after hold drops',tran(n2,1.2,['meas tran toff TRIG at=.6 TARG v(EN) VAL=1.4 FALL=LAST','meas tran enend FIND v(EN) at=1.19']))
  n3=ckt(T['DMP typ'],Vb=Vb,mode='HELD',R111=None)+f'\nVkk kb 0 {Vb}\nSk kb KEY pg 0 SW\nVpg pg 0 PWL(0 0 .1 0 .10001 1 .7 1 .70001 0)\n.model SW SW(VT=.5 RON=1 ROFF=1e12)\n'
  print(Vb,'HELD no R111',tran(n3,1.2,['meas tran ton TRIG at=.1 TARG v(EN) VAL=1.5 RISE=1','meas tran toff TRIG at=.7 TARG v(EN) VAL=1.4 FALL=LAST','meas tran pa3off TRIG at=.7 TARG v(PA3) VAL=1.0 FALL=LAST']))
