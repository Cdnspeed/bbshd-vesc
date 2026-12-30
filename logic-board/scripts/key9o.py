# V9 KEY circuit: operating points, jumper matrix, timing
import key8o as key8;from key8o import vto_for,ng
import re
TH={'cold/max 2.4':vto_for(2.7,250e-6),'typ 1.9':vto_for(1.6,250e-6),'min 1.4':vto_for(1.0,250e-6),'min hot 1.15':vto_for(.75,250e-6)}
def net(v,s3,s4,s5,key='open',on=0,Vb=84,rail='1k',vb=None,key_src=None,q=None):
    n=key8.ckt(v,Vb=Vb,mode={'HELD':'HELD','BTN':'BTN','open':'OPEN'}[s3],q102=on,key=key,R201='680k' if s4 else None,R111='330k' if s5 else None)
    n+='\n.model D48 D(IS=2.5e-9 N=1.75 RS=.6 BV=100 CJO=2p)\nD201 PA3 VCC D48\n'
    n+='Vcc VCC 0 3.3\n' if on else f'Rcc VCC 0 {rail}\nCcc VCC 0 40u\n'
    if vb:n=n.replace(f'Vb BAT 0 {Vb}',vb)
    if q:n=n.replace(f'Vq QG 0 {3.3 if on else 0}',q)
    return n
def pt(*a,**k):
    o=ng(net(*a,**k),'op\nprint v(EN) v(KEY) v(PA3) v(S) v(G) v(VCC)\nprint i(Vb)')
    r={m[0]:float(m[1]) for m in re.findall(r'v\((\w+)\) = (\S+)',o)};r['ib']=-float(re.search(r'i\(vb\) = (\S+)',o)[1])*1e6;return r
s=lambda r:('ON ' if r['en']>1.5 else 'off' if r['en']<1.1 else 'stby')+f" EN{r['en']:.2f} PA3 {r['pa3']:.2f} rail {r['vcc']:.2f} Vsg {r['s']-r['g']:.2f} {r['ib']:.0f}uA"
def tran(n,T,meas):
    o=ng(n,f'tran 20u {T} uic\n'+'\n'.join(meas));return {m[0]:round(float(m[1])*1e3,1) for m in re.findall(r'^(\w+)\s*=\s*(\S+)',o,re.M)}
if __name__=='__main__':
    H=('HELD',1,0);B=('BTN',0,1)
    for n,v in TH.items():
        print('==',n)
        print(' HELD on 84/60/42',[round(pt(v,*H,key='bat',on=1,Vb=b)['en'],2) for b in(84,60,42)],'off open/100k/1k',[s(pt(v,*H,key=k)) for k in('open','100k','1k')])
        for rail in('100','1k','10k','100k','1meg','1e9'):print(' BTN idle, rail load',rail,s(pt(v,*B,rail=rail)))
        print(' BTN leak',[(k,'ON' if pt(v,*B,key=k)['en']>1.5 else 'off') for k in('5meg','2meg','1meg','500k','300k','200k')])
        print(' BTN press EN 84/60/48/42',[round(pt(v,*B,key='gnd',Vb=b)['en'],2) for b in(84,60,48,42)],'latched',[round(pt(v,*B,on=1,Vb=b)['en'],2) for b in(84,60,48,42)],'KEY seen by fw, released',[round(pt(v,*B,on=1,Vb=b)['pa3']*4.778,2) for b in(84,60,48,42)],'pressed',round(pt(v,*B,on=1,key='gnd')['pa3']*4.778,2))
    print('== jumper matrix: display off / display on (or pressed), typ then min hot')
    for s3 in('HELD','BTN','open'):
      for s4 in(0,1):
        for s5 in(0,1):
          print(s3,'SJ4',s4,'SJ5',s5,'|',*[f"{k}: "+'/'.join(('ON' if (r:=pt(TH[t],s3,s4,s5,key=k,rail='10k'))['en']>1.5 else 'off') for t in('typ 1.9','min hot 1.15')) for k in('open','100k','bat','gnd')],'| worst PA3 %.1f'%max(pt(TH['typ 1.9'],s3,s4,s5,key='bat',rail=q)['pa3'] for q in('1k','10k','100k')))
    print('== D201 with battery volts on KEY in BTN, board off:',[(q,round(pt(TH['typ 1.9'],*B,key='bat',rail=q)['vcc'],2),round(pt(TH['typ 1.9'],*B,key='bat',rail=q)['pa3'],2)) for q in('1k','10k','20k','100k','1e9')])
    print('== timing, ms')
    SW='.model SW SW(VT=.5 RON=1 ROFF=1e12)\n'
    for Vb in(84,60,48):
      for n in('cold/max 2.4','typ 1.9','min hot 1.15'):
        v=TH[n]
        a=tran(net(v,*B,Vb=Vb,vb=f'Vb BAT 0 PWL(0 0 1u {Vb})',rail='10k')+'Sb KEY kg pg 0 SW\nRkg kg 0 500\nVpg pg 0 PWL(0 0 .5 0 .50001 1)\n'+SW,.8,['meas tran pluginpk MAX v(EN) from=0 to=.49','meas tran ton TRIG v(pg) VAL=.5 RISE=1 TARG v(EN) VAL=1.5 RISE=LAST'])
        b=tran(net(v,*B,Vb=Vb,on=1,q='Vq QG 0 PWL(0 3.3 .6 3.3 .60001 0)'),1.2,['meas tran toff TRIG at=.6 TARG v(EN) VAL=1.4 FALL=LAST','meas tran enend FIND v(EN) at=1.19'])
        # short press: released after hold time tp, no processor hold
        c=tran(net(v,*H,Vb=Vb,on=1)+f'Vkk kb 0 {Vb}\nSk kb KEY pg 0 SW\nVpg pg 0 PWL(0 0 .1 0 .10001 1 .7 1 .70001 0)\n'+SW,1.2,['meas tran ton TRIG at=.1 TARG v(EN) VAL=1.5 RISE=1','meas tran toff TRIG at=.7 TARG v(EN) VAL=1.4 FALL=LAST'])
        # after release with no hold: time EN stays above 1.4 V (processor must take over within this)
        d=tran(net(v,*B,Vb=Vb,rail='10k')+'Sb KEY kg pg 0 SW\nRkg kg 0 500\nVpg pg 0 PWL(0 0 .1 0 .10001 1 .2 1 .20001 0)\n'+SW,.6,['meas tran coast TRIG at=.2 TARG v(EN) VAL=1.4 FALL=LAST'])
        print(Vb,n,'BTN plug-in EN peak mV',a.get('pluginpk'),'press to on',a.get('ton'),'after 100 ms press, coasts',d.get('coast'),'| hold released to off',b.get('toff'),'| HELD on/off',c)
