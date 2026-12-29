import sys;sys.path.insert(0,'/tmp/w13');from cu import *
import ezdxf
from pg import PC
P=lambda r,a:(130-r*math.sin(math.radians(a)),100-r*math.cos(math.radians(a)))
xy=lambda n:tuple(at(F[n])[:2]);R=lambda p:[round(float(v),3) for v in p]
CAN=[n for n,f in F.items() if '100ZLH' in str(f[1]) or 'FormedLeads' in str(f[1])];OUT='/mnt/project-files/Shrimp-12FET-R12/'
o={'revision':'R12','frame':'KiCad mm, x right, y down. CAD: Y = x - 259.86, Z = 302.21 - y. Seen from the cover side. The logic board sits on the far side of the power board, toward the motor.',
 'rules':['logic_outline is the LARGEST outline allowed, not a target.','The logic board may cover the phase pads; only the wire slots must stay open.','Solder the wires first, then lower the logic board over them.'],
 'power_board_outline':[R(p) for p in OUTL.exterior.coords],
 'standoffs':{n:R(xy(n)) for n in('H1','H2','H3','H4')},'standoff_note':'All four are M2 screws through 2.2 mm holes; keep 2.6 mm radius clear.',
 'connectors':{},
 'capacitors':{n:{'center':R(xy(n)),'keepout_diameter':14.0,'body_diameter_max':13.0,'height_max':27,'lead_note':'body sits about 2 mm above the board, leads formed outward'} for n in CAN},'phase_wires':{},'battery_wires':{},
 'heights_mm':{'gap_between_boards':13.6,'tallest_power_board_part_except_connectors_and_capacitors':2.5,'connector_socket':7.6,'allow_above_wire_pads_for_solder':6.0,'stack_limit_without_capacitors':25}}
for c in('JM','JP'):
    a=at(F[c]);o['connectors'][c]={'part':F[c][1].split(':')[-1],'center_rot':[round(v,3) for v in a],'pins':{}}
    for p in g(F[c],'pad'):
        e=g(p,'at')[0];o['connectors'][c]['pins'][p[1]]={'net':g(p,'net')[0][-1],'pad_xy':R(xf(a,float(e[1]),float(e[2]))),'mating_pin_xy':R(xf(a,float(e[1]),math.copysign(1.0,float(e[2]))))}
SL=dict(H8=(120.0,81.5),H9=(130.4,78.7),H10=(142.4,83.2));K=[Point(xy(n)).buffer(7,64) for n in CAN]
for n,a in zip(('H8','H9','H10'),PC):
    c=SL[n];o['phase_wires'][n]={'phase':'ABC'[('H8','H9','H10').index(n)],'center':R(c),'slot_width':7.0,'opens_to':'inner edge','wire':'10 AWG (5.5 mm) or 8 AWG (6.5 mm) silicone, not confirmed','slide_along_pad_mm':2.5};K.append(LineString([c,(130+(c[0]-130)*.6,100+(c[1]-100)*.6)]).buffer(3.5,64))
SL=dict(H8=(120.0,81.5),H9=(130.4,78.7),H10=(142.4,83.2))
for n,s in(('H11','+'),('H12','-')):
    a=at(F[n]);o['battery_wires'][n]={'polarity':s,'center':R(xy(n)),'rotation':a[2],'pad':[8.0,6.0],'type':'flat solder pad on the component side','note':'wires leave sideways between the boards at the pointed end'}
o['solder_pads']={n:{'phase':p,'center':R(xy(n)),'pad':[9.5,6.1]} for n,p in zip(('H8','H9','H10'),'ABC')}
o['component_side_parts']={n:{'center':R(xy(n)),'outline':[R(q) for q in court(F[n]).exterior.coords]} for n in('R119','R121','R123','IC103','IC104','IC105','D110','F101')}
mx=OUTL.difference(unary_union(K)).buffer(-1.0).buffer(1.0)
pc=sorted(getattr(mx,'geoms',[mx]),key=lambda z:-z.area);mx=pc[0].simplify(.02);print('pieces',[round(z.area) for z in pc],'largest logic',round(mx.area),'power',round(OUTL.area))
o['logic_outline']=[R(p) for p in mx.exterior.coords]
print('strip between phase wire and capacitor',round(min(Point(o['phase_wires'][n]['center']).buffer(3.5).distance(Point(xy(c)).buffer(7)) for n in o['phase_wires'] for c in CAN),2))
print('standoffs',{n:(mx.contains(Point(xy(n))),round(mx.exterior.distance(Point(xy(n))),1)) for n in o['standoffs']},'pins',{c:round(min(mx.exterior.distance(Point(q['mating_pin_xy'])) if mx.contains(Point(q['mating_pin_xy'])) else -1 for q in v['pins'].values()),1) for c,v in o['connectors'].items()})
json.dump(o,open(OUT+'Logic board interface.json','w'),indent=1)
d=ezdxf.new(units=4);m=d.modelspace()
for l,q in(('POWER_OUTLINE',OUTL),('LARGEST_LOGIC_OUTLINE',mx)):m.add_lwpolyline([(x,-y) for x,y in q.exterior.coords],close=True,dxfattribs={'layer':l})
for x,y in o['standoffs'].values():m.add_circle((x,-y),1.1,dxfattribs={'layer':'STANDOFFS'})
for v in o['connectors'].values():
    for q in v['pins'].values():m.add_circle((q['mating_pin_xy'][0],-q['mating_pin_xy'][1]),.4,dxfattribs={'layer':'PINS'})
for v in o['capacitors'].values():m.add_circle((v['center'][0],-v['center'][1]),7,dxfattribs={'layer':'CAPACITORS'})
for k in('phase_wires','battery_wires'):
    for v in o[k].values():m.add_circle((v['center'][0],-v['center'][1]),3.5,dxfattribs={'layer':'WIRES'})
d.saveas(OUT+'Logic board interface.dxf');pickle.dump((mx,o),open('/tmp/w13/mx.pkl','wb'))

V=json.load(open('/mnt/project-files/BBSHD-Logic-V7/Logic board interface V7.json'))
d_=lambda a,b:round(math.dist(a,b),3)
print('screws',max(d_(V['standoffs'][k],o['standoffs'][k]) for k in V['standoffs']))
print('cans',max(min(d_(c['center'],q['center']) for q in o['capacitors'].values()) for c in V['capacitors'].values()))
for c in('JM','JP'):print(c,'pin offset',max(d_(q['mating_pin_xy'],o['connectors'][c]['pins'][k]['mating_pin_xy']) for k,q in V['connectors'][c]['pins'].items()),'nets differ',[(k,q['net'],o['connectors'][c]['pins'][k]['net']) for k,q in V['connectors'][c]['pins'].items() if q['net']!=o['connectors'][c]['pins'][k]['net']],len(V['connectors'][c]['pins']))
print('slots',max(min(d_(c['center'],q['center']) for q in o['phase_wires'].values()) for c in V['phase_wires'].values()),'battery',[d_(V['battery'][k]['xy'],o['battery_wires'][n]['center']) for k,n in(('BATT +','H11'),('BATT -','H12'))])
L=Polygon(V['logic_outline']);print('logic board outside the allowed area mm2',round(L.difference(mx.buffer(.05)).area,2),'logic',round(L.area))
