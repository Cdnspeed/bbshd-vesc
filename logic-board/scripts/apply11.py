import pcbnew,json,sys,uuid,xml.etree.ElementTree as E
sys.path.insert(0,'/w');from frame import f2k
tag=sys.argv[1]
b=pcbnew.LoadBoard('/w/n1001/p.kicad_pcb');T=1e6;mm=lambda x,y:pcbnew.VECTOR2I(int(round(x*T)),int(round(y*T)))
N={(q.get('ref'),q.get('pin')):n.get('name') for n in E.parse('/w/pk10n.xml').getroot().iter('net') for q in n.iter('node')}
D=json.load(open('/w/pl%s.json'%tag));LB='Idividual Parts Footprints, Symbols, 3D CAD';LP='/w/pk11/'+LB
F=b.FindFootprintByReference
for r in('D101','D102'):b.Delete(F(r))
def cl(o,r):
    f=pcbnew.FOOTPRINT(F(o));f.SetReference(r);b.Add(f)
for i in range(205,211):cl('R35','R%d'%i)
for i in range(202,206):cl('C5','C%d'%i)
# coil footprint in the library, from the old coil's
f=pcbnew.FootprintLoad(LP,'NR6028T150M')
for p in f.Pads():
    s=1 if p.GetPosition().x>0 else -1;p.SetPosition(mm(2.85*s,0));p.SetOrientationDegrees(0);p.SetShape(pcbnew.PAD_SHAPE_RECT);p.SetSize(mm(2,3.5));p.SetOffset(mm(0,0))
for g in list(f.GraphicalItems()):f.Delete(g)
for m in range(len(f.Models())):f.Models().pop()
def seg(l,P,w,cl=True):
    for u,z in list(zip(P,P[1:]+P[:1]))[:None if cl else -1]:
        s=pcbnew.PCB_SHAPE(f,pcbnew.SHAPE_T_SEGMENT);s.SetStart(mm(*u));s.SetEnd(mm(*z));s.SetLayer(l);s.SetWidth(int(w*T));f.Add(s)
seg(pcbnew.F_CrtYd,[(-3.9,-3.4),(3.9,-3.4),(3.9,3.4),(-3.9,3.4)],.05);seg(pcbnew.F_Fab,[(-3.65,-3.3),(3.65,-3.3),(3.65,3.3),(-3.65,3.3)],.1)
for s in(-1,1):seg(pcbnew.F_SilkS,[(-3.6,s*2.1),(-3.6,s*3.25),(-2.3,s*3.25)],.12,False)
f.SetFPID(pcbnew.LIB_ID(LB,'SMMS0630-100M'));f.SetValue('SMMS0630-100M');f.SetReference('REF**')
for q in f.GetFields():
    if q.GetName() not in('Reference','Value','Footprint'):q.SetText('')
pcbnew.FootprintSave(LP,f)
def swap(r,fp):
    o=F(r);n=pcbnew.FootprintLoad(LP,fp);n.SetReference(r);n.SetValue(o.GetValue());n.SetFPID(pcbnew.LIB_ID(LB,fp));n.Reference().SetVisible(o.Reference().IsVisible());n.Value().SetVisible(o.Value().IsVisible())
    b.Delete(o);b.Add(n)
swap('L102','SMMS0630-100M');F('U103').SetFPID(pcbnew.LIB_ID(LB,'SCT2330TVBR'))
for m in range(len(F('U103').Models())):F('U103').Models().pop()
V={r:('RES 10 OHM 1% 1/16W 0402','RC0402FR-0710RL','YAGEO') for r in('R205','R206','R207','R208','R209','R210')}
V.update({c:('CAP CER 1NF 100V X8R 0402','CGA2B2X8R2A102K050BA','TDK') for c in('C202','C203','C204')});V.update({c:('CAP CER 0.1UF 50V X7R 0402','CGA2B3X7R1H104K050EE','TDK') for c in('C205','C109')})
V.update(R167=('RES 3.6K OHM 1% 1/16W 0402','RC0402FR-073K6L','YAGEO'),L101=('FIXED IND 68UH 1.6A 208MOHM SMD','SRR1050A-680Y','Bourns'),L102=('FIXED IND 10UH 4.5A 68MOHM SMD','SMMS0630-100M','Shun Xiang Nuo'),U103=('IC REG BUCK ADJ 3A TSOT23-6 SCT2330TVBR','SCT2330TVBR','Silicon Content Technology'))
for r,(v,pn,mk) in V.items():
    f=F(r);f.SetValue(v);have={q.GetName():q for q in f.GetFields()}
    for k,t in(('Mfg Part #',pn),('Manufacturer',mk),('Link',''),('Description',''),('Datasheet','')):
        if k in have:have[k].SetText(t)
        elif t:
            q=pcbnew.PCB_FIELD(f,pcbnew.FIELD_T_USER,k);q.SetText(t);q.SetVisible(False);q.SetLayer(pcbnew.F_Fab);f.Add(q)
RN={'JM':'JM1','JP':'JP1'}
for f in b.Footprints():
    r=f.GetReference()
    for p in f.Pads():
        n=N.get((RN.get(r,r),p.GetNumber()))
        if n and p.GetNetname()!=n and (r in V or r in('IC101',)):
            q=b.FindNet(n)
            if q is None:q=pcbnew.NETINFO_ITEM(b,n);b.Add(q)
            p.SetNet(q)
for r in set(V)|{'IC101','C108'}:
    f=F(r);x,y,a,s=D[r];x,y=f2k(x,y)
    if f.IsFlipped()!=bool(s):f.Flip(f.GetPosition(),pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
    f.SetOrientationDegrees(a+19.5);f.SetPosition(mm(x,y))
O=json.load(open('/w/pl1001.json'))
print('moved',[r for r in D if r in O and D[r]!=O[r]],'not placed',[r for r in D if r in O and D[r]!=O[r] and r not in V and r not in('IC101','C108')])
for r in D:
    if r in O and D[r]!=O[r] and r not in V and r not in('IC101','C108'):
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
