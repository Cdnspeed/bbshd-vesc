import sys;sys.path.insert(0,'/tmp/w13');from cu import *
import uuid
from sol import FL,TR,VI,Z
r3=lambda v:('%.6f'%v).rstrip('0').rstrip('.');U=lambda:['uuid',Q(uuid.uuid4())]
new=[x for x in bd if not(isinstance(x,list) and x and x[0] in('segment','via','zone'))]
emb=[x for x in new if isinstance(x,list) and x[0]=='embedded_fonts'];new=[x for x in new if x not in emb]
for n,l,a,b,w in TR:new.append(['segment',['start',r3(a[0]),r3(a[1])],['end',r3(b[0]),r3(b[1])],['width',r3(w)],['layer',Q(l)],['net',Q(n)],U()])
for n,x,y in VI:new.append(['via',['at',r3(x),r3(y)],['size','0.5'],['drill','0.3'],['layers',Q('F.Cu'),Q('B.Cu')],['net',Q(n)],U()])
for n,ls,p,pr in Z:
    for q in getattr(p,'geoms',[p]):
        q=q.intersection(OUTL.buffer(-.62)).simplify(.01)
        for q in getattr(q,'geoms',[q]):
            if q.area<.1:continue
            pw=n in('V_IN','GND')
            new.append(['zone',['net',Q(n)],['layers',*map(Q,ls)] if len(ls)>1 else ['layer',Q(ls[0])],U(),['name',Q(n+' '+ls[0][:3])],['hatch','edge','0.5'],['priority',str(pr)],['connect_pads',*(['thru_hole_only'] if pw else ['yes']),['clearance','0.2']],['min_thickness','0.2'],['fill','yes',['thermal_gap','0.3'],['thermal_bridge_width','1']],['polygon',['pts']+[['xy',r3(x),r3(y)] for x,y in list(q.exterior.coords)[:-1]]]])
for h in('H1','H2','H3','H4'):
    x,y=at(F[h])[:2]
    new.append(['zone',['layers',Q('F.Cu'),Q('B.Cu'),*map(Q,LY[1:5])],U(),['name',Q('screw clearance '+h)],['hatch','edge','0.5'],['connect_pads',['clearance','0']],['min_thickness','0.2'],['keepout',['tracks','not_allowed'],['vias','not_allowed'],['pads','allowed'],['copperpour','not_allowed'],['footprints','allowed']],['fill',['thermal_gap','0.3'],['thermal_bridge_width','1']],['polygon',['pts']+[['xy',r3(a),r3(b)] for a,b in list(Point(x,y).buffer(2.65,8).exterior.coords)[:-1]]]])
for e in g(g([x for x in new if isinstance(x,list) and x[0]=='setup'][0],'stackup')[0],'layer'):
    if e[1].endswith('.Cu'):g(e,'thickness')[0][1]='0.07'
    if e[1] in('dielectric 2','dielectric 4'):g(e,'thickness')[0][1]='0.39'
def tx(e):
    for i in e:
        if isinstance(i,list):
            if i[0]=='effects':
                j=g(i,'justify')
                if not j:i.append(['justify','mirror'])
                elif 'mirror' not in j[0]:j[0].append('mirror')
for f in g(new,'footprint') if 0 else [x for x in new if isinstance(x,list) and x[0]=='footprint']:
    if g(f,'layer')[0][1]=='B.Cu':
        for k in('property','fp_text'):
            for e in g(f,k):
                if g(e,'layer') and g(e,'layer')[0][1].startswith('B.'):tx(e)
open(D,'w',encoding='utf8').write(ser(new+emb)+'\n')
