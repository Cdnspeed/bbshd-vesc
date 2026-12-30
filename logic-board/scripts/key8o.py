# V8 KEY circuit in ngspice. Values read from the V8 board file. usage: python3 key8.py
import subprocess,re,math
def ng(net,ctrl):
    open('/tmp/k.cir','w').write('* k\n'+net+'\n.control\nset numdgt=5\n'+ctrl+'\nquit\n.endc\n.end\n')
    return subprocess.run(['ngspice','-b','/tmp/k.cir'],capture_output=True,text=True).stdout
def mod(vto):return f'.model PM VDMOS(PCHAN VTO={-vto} KP=9 LAMBDA=.01 KSUBTHRES=.05 RD=.03 RS=.02 CGS=.35n CGDMAX=.25n CGDMIN=.06n CJO=.1n IS=1e-13)\n.model NM VDMOS(NCHAN VTO=1.6 KP=.4 KSUBTHRES=.05 RD=1 RS=1 CGS=40p CGDMAX=10p CGDMIN=2p CJO=10p IS=1e-14)\n.model DS D(IS=5e-9 N=1.8 RS=.1 BV=1000 CJO=15p)\n.model DZ D(IS=1e-14 BV=11.1 IBV=12e-4 NBV=12 RS=8)'
_c={}
def vto_for(vth,i):  # VTO that gives |Vgs|=vth at current i with Vds=Vgs
    if (vth,i) in _c:return _c[vth,i]
    a,b=.2,4
    for _ in range(18):
        m=(a+b)/2;o=ng(f'V1 d 0 {-vth}\nM1 d d 0 PM\n'+mod(m),'op\nprint i(V1)')
        x=abs(float(re.search(r'i\(v1\) = (\S+)',o)[1]))
        if x>i:a=m
        else:b=m
    _c[vth,i]=m;return m
def ckt(vto,Vb=84,mode='BTN',q102=0,key='open',R201='680k',R111='330k',R112='51k',D104=1,extra='',R116='680k'):
    k={'open':'','gnd':'Rk KEY 0 500','bat':f'Vk kb 0 {Vb}\nRk kb KEY 10'}.get(key)
    if k is None:k=f'Rk KEY 0 {key}'
    return '\n'.join([f'Vb BAT 0 {Vb}',f'R111 BAT S {R111}' if R111 else '','D103 0 S DZ','C114 S G 10n',f'R112 S G {R112}','R115 S A 100k','D105 A KEY DS','D104 G KEY DS' if D104 else '',
     'M1 EN G S PM','R113 G D2 1k',f'M2 D2 QG Q2S NM',f'Vq QG 0 {3.3 if q102 else 0}','Vjs Q2S 0 0' if mode=='BTN' else 'Rjs Q2S 0 1e9',
     f'R201 KEY EN {R201}' if R201 else '','R110 EN 0 51k','C201 EN 0 0.7u',f'R116 KEY PA3 {R116}','R117 PA3 0 180k','C115 PA3 0 0.1u','R202 PA3 0 22k' if mode=='HELD' else '','Rx S 0 1e10','Ry KEY 0 1e10','Rz D2 0 1e10',k,extra,mod(vto)])
def op(vto,**kw):
    o=ng(ckt(vto,**kw),'op\nprint v(EN) v(KEY) v(PA3) v(S) v(G)')
    return {m[0]:float(m[1]) for m in re.findall(r'v\((\w+)\) = (\S+)',o)}
f=lambda r:f"EN {r['en']:.2f} {'ON ' if r['en']>1.5 else ('off' if r['en']<1.4 else 'in between')} KEY {r['key']:.2f} PA3 {r['pa3']:.2f} Vsg {r['s']-r['g']:.2f}"
P={'DMP3098L min':vto_for(1.0,250e-6),'DMP3098L typ':vto_for(1.8,250e-6),'DMP3098L max':vto_for(2.1,250e-6),'IRLML9301 min':vto_for(1.3,10e-6),'IRLML9301 mid':vto_for(1.8,10e-6),'IRLML9301 max':vto_for(2.4,10e-6)}
if __name__=='__main__':
    print({k:round(v,2) for k,v in P.items()})
    for n,v in P.items():
        print('==',n)
        for t,kw in (('BTN idle, should be off',dict()),('BTN pressed 500R, should be on',dict(key='gnd')),('BTN pressed, 60 V',dict(key='gnd',Vb=60)),('BTN held on by processor',dict(q102=1)),('BTN held on, pressed',dict(q102=1,key='gnd')),('BTN held on, 60 V',dict(q102=1,Vb=60)),
          ('BTN idle, no R201 (original)',dict(R201=None)),('BTN + battery volts on KEY',dict(key='bat')),
          ('HELD, display on',dict(mode='HELD',key='bat')),('HELD, display off, wire open',dict(mode='HELD')),('HELD, off, 1M to gnd at display',dict(mode='HELD',key='1meg')),('HELD, off, 100k to gnd',dict(mode='HELD',key='100k')),('HELD, off, 10k to gnd',dict(mode='HELD',key='10k')),('HELD, off, R111 removed, 10k',dict(mode='HELD',key='10k',R111=None)),('HELD, off, R111 removed, open',dict(mode='HELD',R111=None)),
          ('OPEN jumper + battery volts',dict(mode='OPEN',key='bat')),('OPEN jumper, button pressed',dict(mode='OPEN',key='gnd')),('OPEN idle',dict(mode='OPEN'))):
            print('  %-36s'%t,f(op(v,**kw)))
