# V9 KEY circuit: SJ3 HELD = R202 to ground, SJ3 BUTTON = Q102 source to ground, SJ4 (HELD) = KEY to R201, SJ5 (BUTTON) = battery to R111
from k9 import *
def k10(v,sj3,sj4,sj5,key='open',on=0,Vb=84):
    n=ckt(v,Vb=Vb,mode={1:'HELD',0:'BTN',2:'OPEN'}[sj3],q102=on,key=key,R201='680k' if sj4 else None,R111='357k' if sj5 else None)
    n=n+'\n'+CL+('Vcc VCC 0 3.3' if on else 'Rvcc VCC 0 1k')
    o=ng(n,'op\nprint v(EN) v(KEY) v(PA3) v(S) v(G)\nprint i(Vb)');r={m[0]:float(m[1]) for m in re.findall(r'v\((\w+)\) = (\S+)',o)}
    r['ib']=-float(re.search(r'i\(vb\) = (\S+)',o)[1])*1e6;return r
for n,v in list(V.items())[1:]:
    print('==',n)
    for t,j,k in(('HELD on 84',(1,1,0),dict(key='bat',on=1)),('HELD on 42',(1,1,0),dict(key='bat',on=1,Vb=42)),('HELD on 60',(1,1,0),dict(key='bat',on=1,Vb=60)),('HELD off, open',(1,1,0),{}),('HELD off, 1k to gnd',(1,1,0),dict(key='1k')),('HELD off, 100k',(1,1,0),dict(key='100k')),
      ('BTN idle',(0,0,1),{}),('BTN press 84',(0,0,1),dict(key='gnd')),('BTN press 60',(0,0,1),dict(key='gnd',Vb=60)),('BTN latched',(0,0,1),dict(on=1)),('BTN, bat on KEY',(0,0,1),dict(key='bat')),('all open, bat on KEY',(2,0,0),dict(key='bat')),('HELD, SJ3 on BTN',(0,1,0),dict(key='bat',on=1)),('all three closed, off',(1,1,1),{}),('all closed, 100k',(1,1,1),dict(key='100k'))):
        r=k10(v,*j,**k);print('  %-22s'%t,f(r),'| battery %.1f uA'%r['ib'])
