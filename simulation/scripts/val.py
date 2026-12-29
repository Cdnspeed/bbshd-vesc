import subprocess,numpy as np,hb
M=hb.MOD('m',3.2,25)
# datasheet switching: 50 V, 0.676 ohm load, 10 V gate, RG 1.8
open('v.cir','w').write('* v\n'+M+'''V1 vd 0 50
RL vd d 0.676
M1 d g 0 m
Rg gg g 1.8
Vg gg 0 PULSE(0 10 0.2u 2n 2n 2u 9u)
.ic v(d)=50 v(g)=0
.control
tran 0.5n 4u 0 1n uic
let qg=-1*integ(i(Vg))
meas tran a when v(gg)=1 rise=1
meas tran b when v(d)=45 fall=1
meas tran c when v(d)=5 fall=1
meas tran e when v(gg)=9 fall=1
meas tran f when v(d)=5 rise=last
meas tran g when v(d)=45 rise=last
meas tran q1 find qg at=2.1u
meas tran von find v(d) at=2.1u
quit
.endc
.end
''')
r=subprocess.run(['ngspice','-b','v.cir'],capture_output=True,text=True).stdout
d={l.split('=')[0].strip():float(l.split('=')[1].split()[0]) for l in r.splitlines() if '=' in l and l.split('=')[0].strip() in 'a b c e f g q1 von'.split()}
print('td_on %.0f (44) tr %.0f (32) td_off %.0f (92) tf %.0f (41) ns  Qg %.0f nC (200) Rds %.2f mohm (2.8)'%((d['b']-d['a'])*1e9,(d['c']-d['b'])*1e9,(d['f']-d['e'])*1e9,(d['g']-d['f'])*1e9,d['q1']*1e9,d['von']/74*1e3))
