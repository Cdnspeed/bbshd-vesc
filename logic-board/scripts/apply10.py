import pcbnew,json,math,sys
b=pcbnew.LoadBoard('/w/brain/b.kicad_pcb');T=1e6
mm=lambda x,y:pcbnew.VECTOR2I(int(round(x*T)),int(round(y*T)))
sys.path.insert(0,'/w');from frame import f2k;D={n:(*f2k(x,y),a+19.5,s) for n,(x,y,a,s) in json.load(open('/w/'+sys.argv[1])).items()};I=json.load(open('/w/iface9.json'))
for t in list(b.GetTracks()):b.Delete(t)
for z in list(b.Zones()):b.Delete(z)
for d in list(b.GetDrawings()):b.Delete(d)
def put(f,x,y,a,side):
    if f.IsFlipped()!=bool(side):f.Flip(f.GetPosition(),pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
    f.SetOrientationDegrees(a);f.SetPosition(mm(x,y))
j1=b.FindFootprintByReference('J1')
new={}
for k,v in I['connectors'].items():
    n=len(v['pins']);c=n//2
    f=pcbnew.Cast_to_FOOTPRINT(j1.Duplicate(False)) if False else pcbnew.FOOTPRINT(j1)
    f.SetReference(k);f.SetOrientationDegrees(0);f.SetPosition(mm(0,0))
    q0=list(f.Pads())
    for i in range(len(q0)+1,n+1):
        q=pcbnew.PAD(q0[-1]);q.SetNumber(str(i));f.Add(q)
    for p in list(f.Pads()):
        i=int(p.GetNumber())
        if i>n:f.Delete(p);continue
        p.SetPosition(mm(-(c-1)+2*((i-1)//2),1 if i%2 else -1))
        nm=v['pins'][str(i)]['net']
        if nm.startswith('LS_'):
            nm='unconnected-(%s-Pad4)'%k;b.Add(pcbnew.NETINFO_ITEM(b,nm))
        ni=b.FindNet(nm);assert ni,v['pins'][str(i)]['net'];p.SetNet(ni)
        p.SetPinFunction('');p.SetUnconnectedLayerMode(pcbnew.UNCONNECTED_LAYER_MODE_REMOVE_EXCEPT_START_AND_END)
    for g in list(f.GraphicalItems()):f.Delete(g)
    for m in range(len(f.Models())):f.Models().pop()
    w=c+.1
    def rect(l,wx,wy,t):
        c4=[(-wx,-wy),(wx,-wy),(wx,wy),(-wx,wy)]
        for u,z in zip(c4,c4[1:]+c4[:1]):
            s=pcbnew.PCB_SHAPE(f,pcbnew.SHAPE_T_SEGMENT);s.SetStart(mm(*u));s.SetEnd(mm(*z));s.SetLayer(l);s.SetWidth(int(t*T));f.Add(s)
    rect(pcbnew.F_CrtYd,w+.1,2.2,.05);rect(pcbnew.B_CrtYd,c-.3,1.7,.05);rect(pcbnew.F_Fab,w,2,.1);rect(pcbnew.F_SilkS,w,2.05,.12)
    f.SetFPID(pcbnew.LIB_ID('Idividual Parts Footprints, Symbols, 3D CAD','Header_2x%02d_P2.00mm_mates_SQW-10%d'%(c,c)))
    f.SetValue('CONN HEADER %dPOS 2MM DUAL ROW TH'%n)
    for q in list(f.GetFields()):
        if q.GetName() in('Mfg Part #','Link','Datasheet','Manufacturer','Manufacturer_Part_Number'):q.SetText('')
        if q.GetName()=='Description':q.SetText('2x%d 2.00 mm male header, 0.5 mm square posts, mates power board %s'%(c,v['part']))
    b.Add(f)
    x=sum(p['mating_pin_xy'][0] for p in v['pins'].values())/n;y=sum(p['mating_pin_xy'][1] for p in v['pins'].values())/n
    f.SetPosition(mm(x,y));f.SetOrientationDegrees(v['center_rot'][2])
    for p in f.Pads():
        q=p.GetPosition();t=v['pins'][p.GetNumber()]['mating_pin_xy'];e=math.dist((q.x/T,q.y/T),t);assert e<.01,(k,p.GetNumber(),e,q.x/T,q.y/T,t)
import re,uuid
b.SetCopperLayerCount(8)
GONE='''J1 J2 INT1 IC103 IC104 IC105 D120 D121 D122 D123 D124 D125 R129 R130 R131 R132 R133 R134 R136 R137 R138 R139 R140 R141 C135 C136 C137 C127 C128 C129 R126 R127 R128 R180 R181 R182 R188 R189 R190 R191 R192 R193'''.split()
for r in GONE:b.Delete(b.FindFootprintByReference(r))
for i in range(1,1+len(I['standoffs'])):
    f=pcbnew.FootprintLoad('/usr/share/kicad/footprints/MountingHole.pretty','MountingHole_2.2mm_M2');f.SetReference('M%d'%i);f.SetValue('M2 standoff');f.SetPosition(mm(*I['standoffs']['H%d'%i]))
    f.SetFPID(pcbnew.LIB_ID('Idividual Parts Footprints, Symbols, 3D CAD','MountingHole_2.2mm_M2'))
    f.Reference().SetVisible(False);b.Add(f)
for r,o in [(k,'H15') for k in('H26','H31','H32')]+[(k,'H13') for k in('H27','H28','H29','H30')]:
    f=pcbnew.FOOTPRINT(b.FindFootprintByReference(o));f.SetReference(r);b.Add(f)
    for p,q in zip(f.Pads(),b.FindFootprintByReference(o).Pads()):p.SetNet(q.GetNet())
def cl(o,r):
    f=pcbnew.FOOTPRINT(b.FindFootprintByReference(o));f.SetReference(r);b.Add(f);return f
def nets(f,*n):
    for p,x in zip(sorted(f.Pads(),key=lambda p:p.GetNumber()),n):
        q=b.FindNet(x)
        if q is None:q=pcbnew.NETINFO_ITEM(b,x);b.Add(q)
        p.SetNet(q)
b.Delete(b.FindFootprintByReference('R116'));nets(cl('R125','R116'),'KEY','KEY SIGNAL')
nets(cl('R125','R201'),'KEY','CONTROLLER ON_OFF');nets(cl('C5','C201'),'CONTROLLER ON_OFF','GND')
pb=pcbnew.LoadBoard('/w/r10.kicad_pcb');f=pcbnew.FOOTPRINT(pb.FindFootprintByReference('F101'));f.SetReference('F1');b.Add(f);nets(f,'SUPPLY FUSED','DISPLAY BATTERY')
for p in b.FindFootprintByReference('H19').Pads():p.SetNet(b.FindNet('DISPLAY BATTERY'))
for r in 'Q101 Q102 D103 D104 D105 R111 R112 R113 R114 R115 C114'.split():b.FindFootprintByReference(r).SetDNP(False)
for r in('D104','D105'):
    o=b.FindFootprintByReference(r);n_={p.GetNumber():p.GetNetname() for p in o.Pads()};b.Delete(o);nets(cl('D109',r),n_['1'],n_['2'])
o=b.FindFootprintByReference('R111');n_={p.GetNumber():p.GetNetname() for p in o.Pads()};b.Delete(o);nets(cl('R116','R111'),n_['1'],n_['2'])
nets(cl('R35','R202'),'KEY SIGNAL','Net-(SJ3-A)');nets(cl('R35','R203'),'Net-(SJ1-B)','SCK');nets(cl('R35','R204'),'Net-(SJ2-B)','MISO')
nets(cl('D109','D201'),'+3.3V VCC','KEY SIGNAL')
for r,q in(('SJ4',('KEY','KEY HELD')),('SJ5',('SUPPLY FUSED','BUTTON SUPPLY')),('SJ1',('CANH','DISPLAY DATA 1','Net-(SJ1-B)')),('SJ2',('CANL','DISPLAY DATA 2','Net-(SJ2-B)')),('SJ3',('Net-(SJ3-A)','GND','KEY BUTTON'))):
    f=pcbnew.FootprintLoad('/w/pk9/Idividual Parts Footprints, Symbols, 3D CAD','SolderJumper_%d_Open'%len(q));f.SetReference(r);f.SetFPID(pcbnew.LIB_ID('Idividual Parts Footprints, Symbols, 3D CAD','SolderJumper_%d_Open'%len(q)))
    f.SetValue({'SJ1':'CAN H or UART TX','SJ2':'CAN L or UART RX','SJ3':'KEY: HELD or BUTTON','SJ4':'KEY: HELD','SJ5':'KEY: BUTTON'}[r]);b.Add(f);nets(f,*q);f.Reference().SetVisible(False);f.Value().SetVisible(False);f.SetExcludedFromBOM(True)
def one(r,p,x):
    q=b.FindNet(x)
    if q is None:q=pcbnew.NETINFO_ITEM(b,x);b.Add(q)
    [z.SetNet(q) for z in b.FindFootprintByReference(r).Pads() if z.GetNumber()==p]
one('R111','1','BUTTON SUPPLY');one('R201','1','KEY HELD');one('Q102','2','KEY BUTTON');one('D106','1','DISPLAY DATA 1');one('H24','1','DISPLAY DATA 1');one('D107','1','DISPLAY DATA 2');one('H25','1','DISPLAY DATA 2')
for n,(x,y,a,s) in D.items():
    put(b.FindFootprintByReference(n),x,y,a,s)
    if n=='P7':put(b.FindFootprintByReference('P8'),x,y,a,1-s)
P=I['logic_outline'];P=P if P[0]!=P[-1] else P[:-1]
for p,q in zip(P,P[1:]+P[:1]):
    s=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_SEGMENT);s.SetStart(mm(*p));s.SetEnd(mm(*q));s.SetLayer(pcbnew.Edge_Cuts);s.SetWidth(int(.05*T));b.Add(s)
def val(r,v,pn):
    f=b.FindFootprintByReference(r);f.SetValue(v)
    for q in f.GetFields():
        if q.GetName()=='Mfg Part #':q.SetText(pn)
        if q.GetName()=='Link':q.SetText('')
for r,v,pn in(('F1','FUSE 750MA 125V 1206','TR/3216LV750-R'),('R201','RES 680K OHM 1% 1/8W 0805 (150V)','RC0805FR-07680KL'),('R116','RES 357K OHM 1% 1/8W 0805 (150V)','RC0805FR-07357KL'),('R117','RES 100 kOhm 0.1% 0.21W 0603','TNPW0603100KBEEA'),('R111','RES 357K OHM 1% 1/8W 0805 (150V)','RC0805FR-07357KL'),('R202','RES 11K OHM 1% 1/16W 0402','RC0402FR-0711KL'),('Q101','MOSFET P-CH 30V 4.3A SOT23','AO3407A'),('D104','DIODE STANDARD 200V 200MA SOD123','BAV21W-7-F'),('D105','DIODE STANDARD 200V 200MA SOD123','BAV21W-7-F')):val(r,v,pn)
pcbnew.SaveBoard('/w/NDIR/p.kicad_pcb',b)

# duplicate ids from the copied header: give every copy fresh ones
t=open('/w/NDIR/p.kicad_pcb').read();seen=set()
def sub(m):
    u=m.group(1)
    if u in seen:u=str(uuid.uuid4())
    seen.add(u);return '(uuid "%s")'%u
open('/w/NDIR/p.kicad_pcb','w').write(re.sub(r'\(uuid "([^"]+)"\)',sub,t))
