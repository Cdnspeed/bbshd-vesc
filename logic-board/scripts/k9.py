import sys;sys.path.insert(0,'/root/w/s9')
from key8 import *
import key8
# V9: SJ4 (KEY select): HELD ties KEY to R201 only; BTN ties KEY to D104/D105 only
V={'AO3407A 1.4':vto_for(1.4,250e-6),'AO3407A 2.4':vto_for(2.4,250e-6),'AO3407A 1.4 hot(-0.25V)':vto_for(1.15,250e-6)}
CL='Dcl PA3 VCC DC\nCvcc VCC 0 10u\n.model DC D(IS=5e-9 N=1.8 RS=.5)\n'
def k9(v,mode,key='open',on=0,Vb=84,sj3=None):
    s3=sj3 or mode
    n=ckt(v,Vb=Vb,mode=s3 if s3!='OPEN' else 'OPEN',q102=on,key=key,R201='680k' if mode=='HELD' else None)
    a='KEYB'
    if mode!='BTN':n=n.replace('D105 A KEY DS','D105 A KEYB DS').replace('D104 G KEY DS','D104 G KEYB DS\nRkb KEYB 0 1e10')
    n=n.replace('M1 EN G S PM',f'M1 EN G S PM\n{CL}'+(f'Vcc VCC 0 3.3' if on else 'Rvcc VCC 0 1k'))
    o=ng(n,'op\nprint v(EN) v(KEY) v(PA3) v(S) v(G) v(VCC)');return {m[0]:float(m[1]) for m in re.findall(r'v\((\w+)\) = (\S+)',o)}
if __name__=='__main__':
  for n,v in V.items():
    print('==',n)
    for t,m,k in(('BTN idle','BTN',{}),('BTN leak 300k','BTN',dict(key='300k')),('BTN leak 100k','BTN',dict(key='100k')),('BTN press 84','BTN',dict(key='gnd')),('BTN press 60','BTN',dict(key='gnd',Vb=60)),('BTN press 48','BTN',dict(key='gnd',Vb=48)),('BTN latched','BTN',dict(on=1)),('BTN latched 48','BTN',dict(on=1,Vb=48)),('BTN latched pressed 84','BTN',dict(on=1,key='gnd')),('BTN bat on KEY, off','BTN',dict(key='bat')),('BTN bat on KEY, on','BTN',dict(key='bat',on=1)),
      ('HELD on','HELD',dict(key='bat',on=1)),('HELD on 48','HELD',dict(key='bat',on=1,Vb=48)),('HELD off','HELD',{}),('HELD off 1k','HELD',dict(key='1k')),('SJ3 open, bat','HELD',dict(key='bat',on=1,sj3='OPEN')),('both open, bat','OPEN',dict(key='bat'))):
        r=k9(v,m,**k);print('  %-24s'%t,f(r))
