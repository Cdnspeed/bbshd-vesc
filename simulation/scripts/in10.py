# V10 input checks: current amplifier gain, hall and speed sensor levels and delays
import math
print('INA4181A1 with 10 ohm: gain factor %.4f'%(25000/(21*10+25000)),'-> true current is %.2f%% above the reading, 150 A reads %.1f A'%(100*((21*10+25000)/25000-1),150*25000/(25210)))
print('10 ohm 1%% mismatch, 6 uA bias: %.4f A'%(6e-6*.2/250e-6),'; settling to 1% stays 2.4 us (220 ohm + 1 nF and 350 kHz)')
def node(src):  # list of (V,R)
    g=sum(1/r for _,r in src);return sum(v/r for v,r in src)/g,1/g
def t(v0,v1,tau,x):return tau*math.log((v1-v0)/(v1-x)) if (v1-x)*(v1-v0)>0 else float('nan')
for pu in(30e3,40e3,50e3,None):
  for vs in(.1,.4):
    P=[(3.3,pu)] if pu else []
    lo,rl=node([(vs,10e3)]+P);hi,rh=node([(5,12e3)]+P);C=1e-9
    r=t(lo,hi,rh*C,2.31);f=t(hi,lo,rl*C,.99);m=t(hi,lo,rl*C,1.4)
    print('hall pull-up',pu,'sensor low',vs,'V: pin low %.2f V (must be below 0.99), high %.2f; rise delay %.1f us, fall delay to 1.4 V %.1f us, to 0.99 V %.1f us; at 22000 ERPM 10 us = 1.3 deg'%(lo,hi,r*1e6,m*1e6,f*1e6))
for R in(2e3,3.6e3):
    hi,rh=node([(5,2.5e3),(0,R)]);lo,rl=node([(.2,1e3),(0,R)]);print('speed sensor R167',R,'high %.2f V (needs 2.31), low %.2f V, delays rise %s us fall %.0f us'%(hi,lo,round(t(lo,hi,rh*1e-7,2.31)*1e6) if hi>2.31 else 'never',t(hi,lo,rl*1e-7,.99)*1e6))
for C in(30e-6,50e-6,70e-6):
    fc=.8/4.984*120e-6*72e3*6.7/(2*math.pi*C);pm=90-(90-math.degrees(math.atan(fc/2210)))-360*fc*1.25e-6+ (90-math.degrees(math.atan(fc*2*math.pi*20*C)))
    print('5 V loop, C %.0f uF: crossover %.0f kHz (maker says below 55), phase margin about %.0f deg'%(C*1e6,fc/1e3,pm))
