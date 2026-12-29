# V11: KEY thresholds with SJ6 bypass; SJ7 bridged; heat
import re,math
from key8 import ckt,ng
from key9 import TH
def net(v,Vb,s3,s4,s5,s6,key,C='1.5u'):
    n=ckt(v,Vb=Vb,mode={'HELD':'HELD','BTN':'BTN','open':'OPEN'}[s3],q102=0,key=key,R201='680k' if s4 else None,R111='357k' if s5 else None)
    n+='\n.model D48 D(IS=2.5e-9 N=1.75 RS=.6 BV=100 CJO=2p)\nD201 PA3 VCC D48\nRcc VCC 0 4k\n'
    # P-MOSFET body diode is in the VDMOS model (drain to source)
    return n+('R211 BAT EN 680k\n' if s6 else '')
def thr(*a):
    v,rest=a[0],a[1:]
    lo,hi=2.,100.
    def en(Vb):
        o=ng(net(v,Vb,*rest),'op\nprint v(EN) v(PA3)');return float(re.search(r'v\(en\) = (\S+)',o)[1]),float(re.search(r'v\(pa3\) = (\S+)',o)[1])
    r=[]
    for x in(1.5,1.4):
        l,h=lo,hi
        for _ in range(16):
            m=(l+h)/2
            if en(m)[0]>x:h=m
            else:l=m
        r.append(round(h,1))
    return r,[round(q,2) for q in en(84)]
if __name__=='__main__':
    v=TH['typ 1.9']
    print('battery volts: turns on / off ; [EN, PA3] at 84 V')
    for t,a in(('SJ6 open, SJ4 HELD, KEY at battery (as V9)',('HELD',1,0,0,'bat')),('SJ6 closed only, KEY open',('open',0,0,1,'open')),('SJ6 closed only, KEY at battery',('open',0,0,1,'bat')),('SJ6 closed only, KEY to ground',('open',0,0,1,'gnd')),
      ('SJ6 + HELD, KEY open',('HELD',1,0,1,'open')),('SJ6 + HELD, KEY at battery',('HELD',1,0,1,'bat')),('SJ6 + HELD, KEY 1k to ground',('HELD',1,0,1,'1k')),('SJ6 + BTN, idle',('BTN',0,1,1,'open')),('SJ6 + BTN, pressed',('BTN',0,1,1,'gnd'))):
        for n in('typ 1.9','min hot 1.15'):
            print(' %-44s %-13s'%(t,n),*thr(TH[n],*a))
    print('clean start with SJ6, battery plugged in:')
    for Vb in(84,60,42):
      for s in(('open',0),('HELD',1)):
        n=net(v,Vb,s[0],s[1],0,1,'open').replace(f'Vb BAT 0 {Vb}',f'Vb BAT 0 PWL(0 0 1u {Vb})')
        o=ng(n,'tran 20u .5 uic\nmeas tran ton TRIG at=0 TARG v(EN) VAL=1.5 RISE=1\nmeas tran cnt TRIG at=0 TARG v(EN) VAL=1.4 FALL=1\nmeas tran e FIND v(EN) at=.49')
        print('  ',Vb,s,re.findall(r'^(ton|e)\s*=\s*(\S+)',o,re.M),'falls back:', 'no' if not re.search(r'^cnt\s*=\s*[\d.]',o,re.M) else 'YES')
    print('SJ7 bridged, controller off: voltage at U104 output = D202 leakage x R213 (limit 6.5 V)')
    # leakage at 84 V: interpolate log(I) with temperature from the datasheet: typ 70 V .01/2 mA, max 100 V .5/20 mA at 25/125 C; typ scaled 1.5x to 84 V (guess)
    for T in(25,40,60,85):
        ty=.01*1.5*(200)**((T-25)/100);mx=.5*(40)**((T-25)/100)
        print('  %d C: typical %.3f mA, datasheet max (100 V) %.2f mA -> 10k: %.1f / %.1f V; 1k: %.2f / %.1f V'%(T,ty,mx,ty*10,mx*10,ty,mx))
    print('U101 heat at 84 V')
    for nm,I,ts in(('board only .2 A',.2,(10e-9,30e-9)),('display 1 A',.62,(10e-9,30e-9)),('display shorted',.75,(10e-9,30e-9))):
        D=11.94/84;dI=.476e-6*72/68e-6;irms2=I*I+dI*dI/12
        c=irms2*(.725*D+.33*(1-D))*1.5;fx=84*.6e-3+84*.0015+.5*150e-12*84*84*300e3+.7*I*2*30e-9*300e3
        P=[c+fx+84*I*.5*t*300e3*2 for t in ts];print('  %-16s 12 V coil %.2f A: %.1f to %.1f W -> %.0f to %.0f C rise at 43 C/W (TI test board), %.0f to %.0f at 65 C/W (guess for this small board)'%(nm,I,*P,P[0]*43.4,P[1]*43.4,P[0]*65,P[1]*65))
