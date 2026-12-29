# V5: everything in the "frame": the board turned 19.5 deg so the processor sits square
import json,math,numpy as np,copy
import cfg5
from cfg5 import Polygon,Point,LineString,box,affinity
from frame import *
I=copy.deepcopy(cfg5.I);W=cfg5.W
P=dict(cfg5.P);_q=json.load(open(W+'parts6.json'));[P.__setitem__(k,_q['H26' if k in('H26','H31','H32') else 'H27']) for k in('H26','H27','H28','H29','H30','H31','H32')]
kf=lambda p:list(k2f(*p))
I['standoffs']={k:kf(v) for k,v in I['standoffs'].items()};ST=I['standoffs']
for v in I['connectors'].values():
    c=v['center_rot'];v['center_rot']=kf(c[:2])+[c[2]-FA]
    for p in v['pins'].values():p['mating_pin_xy']=kf(p['mating_pin_xy'])
OUT0=Polygon([k2f(*p) for p in cfg5.OUT.exterior.coords])
CAPS=[kf(v['center']) for v in I['capacitors'].values()];WIR={k:kf(v['center']) for k,v in I['phase_wires'].items()}
S2=math.sqrt(.5)
_p=lambda o,k=0:(124.05-o*S2-2.7*S2*k,69.15-o*S2+2.7*S2*k)
GROUPS=dict(MAIN=['H19','H7','H24','H28','H25','H3','H31','H4'],USB=['H20','H21','H29'],SPEED=['H32','H30','H6'],HALL=['H15','H13','H16','H17','H18','H1'],PAS=['H26','H27','H22','H23','H2'],ENC=['H10','H12','H11','H9','H14','H5','H8'])
SIDE=[(90.4,90.6+2.5*i) for i in range(7)]
# main harness: 2x4 stock BBSHD plug order 1-4 / 5-8, CAN on the UART pins
HN=dict(zip(GROUPS['MAIN'],[_p(o) for o in(0,2.5,5,7.5)]+[_p(o,1) for o in(0,2.5,5,7.5)]))
HN.update(zip(GROUPS['USB'],[_p(o) for o in(11.5,14,16.5)]));HN.update(zip(GROUPS['SPEED'],[_p(o,1) for o in(11.5,14,16.5)]))
HN.update(zip(GROUPS['HALL'],[(84.3,87.4+2.5*i) for i in range(6)]));HN.update(zip(GROUPS['PAS'],[(84.3,103.4+2.5*i) for i in range(5)]));HN.update(zip(GROUPS['ENC'],SIDE))
U2F=dict(p=None)
def holes():return [Point(p) for p in HN.values()]
NAMES='H8 H9 H10 H11 H12 H5 H14'.split()
CUT=[Polygon([(112,53.0),(119,60.0),(125,50),(110,45)]),                      # beside the wire block
     box(90,50,105.3,64.2),Polygon([(167.2-45,45),(167.2-80,80),(80,45)]),                                                    # horn by CAP1
     Polygon([(141,59.2),(158.2,65.0),(166,66),(166,50),(141,48)]),            # lobe between CAP3 and CAP6
     box(70,75,82.3,122),box(70,75,90,84.4),    # side slab
     Polygon([(84,117.35),(107.5,114.75),(107.5,125),(84,125)]),               # under the signal connector
     Polygon([(111.0,101.5),(107.0,115.5),(118,118),(118,101)]),
     Polygon([(150.3,55),(160,55),(160,72.6),(155.2,72.6)]),box(166,74,186,87.3),box(179.6,70,186,120),  # horns by CAP6 and the supply connector
     box(129.5,75.2,135.3,84)]                                                 # finger between wires A and B
# V8: 8 AWG phase wires (6.5 mm over the insulation): hub wall of the cover r 18.85, wire centre r 22.5
WC={k:tuple(kf((130+22.5*(x-130)/math.dist((x,y),(130,100)),100+22.5*(y-100)/math.dist((x,y),(130,100))))) for k,(x,y) in (('A',(120.0,81.5)),('B',(130.4,78.7)),('C',(142.4,83.2)))}
SLOT=[LineString([c,(130+.7*(c[0]-130),100+.7*(c[1]-100))]).buffer(3.6) for c in WC.values()]
def outline(ant=None):
    o=OUT0
    for c in SLOT:o=o.difference(c)
    for c in CUT+([ant] if ant is not None else []):o=o.difference(c)
    if o.geom_type!='Polygon':o=max(o.geoms,key=lambda g:g.area)
    o=o.buffer(1.2).buffer(-1.2).buffer(-1.3).buffer(1.3)
    if o.geom_type!='Polygon':o=max(o.geoms,key=lambda g:g.area)
    return o.intersection(OUT0).simplify(.01)
U2=(160.7,95.7,-45.,1)
def u2l(x,y):u,v=rot(x,-y,U2[2]);return U2[0]+u,U2[1]+v    # U2 is on the motor side: local y mirrored
_jp=[p['mating_pin_xy'] for p in I['connectors']['JP']['pins'].values()]
from shapely.geometry import MultiPoint
ANT=Polygon([u2l(12.0,-30),u2l(60,-30),u2l(60,30),u2l(12.0,30)]).difference(MultiPoint(_jp).convex_hull.buffer(2.3)).difference(box(150,60,190,92))
OUT=outline(ANT)

import copy as _c
P0D={k:_c.deepcopy(P[k]) for k in('D104','D105')}
for _n,_o in(('R116','R125'),('R201','R125'),('C201','C5'),('F1','C106')):P[_n]=_c.deepcopy(P[_o])

P['D104']=_c.deepcopy(P['D109']);P['D105']=_c.deepcopy(P['D109'])
for _n,_a in(('D104',P0D['D104']),('D105',P0D['D105'])):
    for _q in P[_n]['pads']:_q['net']=[z['net'] for z in _a['pads'] if z['n']==_q['n']][0]
    P[_n]['side']=_a['side']
for _n in('R202','R203','R204'):P[_n]=_c.deepcopy(P['R35'])
for _n in('SJ1','SJ2','SJ3'):P[_n]=dict(side='B',cy=[[-2.2,-.95],[2.2,-.95],[2.2,.95],[-2.2,.95]],pads=[dict(n=str(i+1),c=[1.3*(i-1),0],net='') for i in range(3)])
