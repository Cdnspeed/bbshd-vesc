import pcbnew,json,sys,uuid,xml.etree.ElementTree as E
sys.path.insert(0,'/w');from frame import f2k
tag=sys.argv[1]
b=pcbnew.LoadBoard('/w/n1102/p.kicad_pcb');T=1e6;mm=lambda x,y:pcbnew.VECTOR2I(int(round(x*T)),int(round(y*T)))
N={(q.get('ref'),q.get('pin')):n.get('name') for n in E.parse('/w/pk12n.xml').getroot().iter('net') for q in n.iter('node')}
D=json.load(open('/w/pl%s.json'%tag));LB='Idividual Parts Footprints, Symbols, 3D CAD';LP='/w/pk12/'+LB
F=b.FindFootprintByReference
def cl(o,r,fp=None):
    f=pcbnew.FOOTPRINT(F(o));f.SetReference(r)
    if fp:f.SetFPID(pcbnew.LIB_ID(LB,fp))
    b.Add(f);return f
# library footprint for the limiter, same pads as the SCT2330 (2.9 x 1.6 mm body, 0.95 mm pitch)
q=pcbnew.FootprintLoad(LP,'SCT2330TVBR');q.SetFPID(pcbnew.LIB_ID(LB,'AP2553W6'));q.SetValue('AP2553W6')
for m in range(len(q.Models())):q.Models().pop()
pcbnew.FootprintSave(LP,q)
cl('U103','U104','AP2553W6');cl('C205','C206');cl('C107','C207');cl('D115','D203');cl('R35','R212');cl('R174','R213');cl('R201','R211');cl('SJ3','SJ7');cl('SJ4','SJ6')
n=pcbnew.FootprintLoad(LP,'D_SMA');n.SetReference('D202');n.SetFPID(pcbnew.LIB_ID(LB,'D_SMA'));n.Reference().SetVisible(F('U104').Reference().IsVisible());n.Value().SetVisible(False);b.Add(n)
V={'U104':('IC USB SWITCH ADJ LIMIT SOT-26','AP2553W6-7','Diodes Incorporated','SOT-26'),'R212':('RES 20K OHM 1% 1/16W 0402','RC0402FR-0720KL','YAGEO',None),'D202':('DIODE SCHOTTKY 100V 5A SLIMSMA','VSSAF510-M3/H','Vishay','DO-221AC'),
 'C206':None,'C207':None,'R211':None,'R213':None,'D203':None,'SJ7':('DISPLAY POWER: BAT+ or 5V',None,None,None),'SJ6':('KEY BYPASS: ALWAYS ON',None,None,None)}
for r,v in V.items():
    if not v:continue
    f=F(r);f.SetValue(v[0]);have={q.GetName():q for q in f.GetFields()}
    if not v[1]:continue
    for k,t in(('Mfg Part #',v[1]),('Manufacturer',v[2]),('*Package/Footprint',v[3]),('Link',''),('Description',''),('Datasheet','')):
        if t is None:continue
        if k in have:have[k].SetText(t)
        elif t:
            q=pcbnew.PCB_FIELD(f,pcbnew.FIELD_T_USER,k);q.SetText(t);q.SetVisible(False);q.SetLayer(pcbnew.F_Fab);f.Add(q)
RN={'JM':'JM1','JP':'JP1'}
for f in b.Footprints():
    r=f.GetReference()
    for p in f.Pads():
        n=N.get((RN.get(r,r),p.GetNumber()))
        if n and p.GetNetname()!=n and (r in V or r=='H19'):
            q=b.FindNet(n)
            if q is None:q=pcbnew.NETINFO_ITEM(b,n);b.Add(q)
            p.SetNet(q)
O=json.load(open('/w/pl1102.json'))
mv=[r for r in D if r in V or D[r]!=O[r]];print('placed',mv)
for r in mv:
    f=F(r);x,y,a,s=D[r];x,y=f2k(x,y)
    if f.IsFlipped()!=bool(s):f.Flip(f.GetPosition(),pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
    f.SetOrientationDegrees(a+19.5);f.SetPosition(mm(x,y))
pcbnew.SaveBoard('/w/n%s/p.kicad_pcb'%tag,b)
import re
t=open('/w/n%s/p.kicad_pcb'%tag).read();seen=set()
def sub(m):
    u=m.group(1)
    if u in seen:u=str(uuid.uuid4())
    seen.add(u);return '(uuid "%s")'%u
open('/w/n%s/p.kicad_pcb'%tag,'w').write(re.sub(r'\(uuid "([^"]+)"\)',sub,t))
