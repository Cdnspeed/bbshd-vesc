import pcbnew,json,sys
b=pcbnew.LoadBoard(sys.argv[1]);T=1e6;F='/w/pk16/BBSHD Logic V15.kicad_pcb'
ID=json.load(open('/w/ids13.json'));RN={'JM':'JM1','JP':'JP1'}
for f in b.Footprints():
    r=f.GetReference()
    if r in ID:f.SetPath(pcbnew.KIID_PATH('/'+ID[r]));f.SetSheetname('/')
    if r in RN:f.SetReference(RN[r])
    if r[0]=='M' and r[1:].isdigit():
        for q in f.GetFields():
            if q.GetName()=='Description':q.SetText('M2 clearance hole over a power board standoff');q.SetVisible(False)
for r in():
    for q in b.FindFootprintByReference(r).GetFields():
        if q.GetName()=='Manufacturer':q.SetText('YAGEO')
for q in b.FindFootprintByReference('R117').GetFields():
    if q.GetName()=='Link':q.SetText([z for z in b.FindFootprintByReference('R115').GetFields() if z.GetName()=='Link'][0].GetText())
for q in []:
    if q.GetName()=='Manufacturer':q.SetText('Alpha & Omega Semiconductor')
    if q.GetName()=='Link':q.SetText('')
for r in():
    for q in b.FindFootprintByReference(r).GetFields():
        if q.GetName()=='Description':q.SetText('Diode 200 V 200 mA')
for r in('SJ1','SJ2','SJ3','SJ4','SJ5','SJ6','SJ7'):
    for q in b.FindFootprintByReference(r).GetFields():
        if q.GetName()=='Description':q.SetText('Solder jumper, %d pads, shipped open: no part to buy'%(2 if r in('SJ4','SJ5','SJ6') else 3));q.SetVisible(False)
for q in b.FindFootprintByReference('U2').GetFields():
    v={'Link':'https://www.digikey.com/en/products/detail/ramxeed/EJ2832AA2/21676145','Description':'Bluetooth low energy module, nRF52832, 28 pads','Datasheet':'https://www.kagafei.com/jp/products/wireless-modules/bluetooth/File/__icsFiles/afieldfile/2025/12/09/EJ2832AA1_AA2_DataSheet_V1_1_20240326E.pdf','Manufacturer_Part_Number':''}.get(q.GetName())
    if v is not None:q.SetText(v)
f=b.FindFootprintByReference('D202');have={q.GetName() for q in f.GetFields()}
for k,v in {'*Package/Footprint': 'DO-221AC', 'Manufacturer': 'Vishay', 'Mfg Part #': 'VSSAF510-M3/H', 'Type': 'SMD', 'Your Instructions / Notes': '', 'Ordered': '', 'Link': '', 'Height': '', 'Manufacturer_Name': '', 'Manufacturer_Part_Number': '', 'Mouser Part Number': '', 'Mouser Price/Stock': '', 'Sim.Device': '', 'Sim.Pins': ''}.items():
    if k not in have:q=pcbnew.PCB_FIELD(f,pcbnew.FIELD_T_USER,k);q.SetText(v);q.SetVisible(False);q.SetLayer(pcbnew.F_Fab);f.Add(q)
FL=json.load(open('/w/fld14.json'));FL.update(json.load(open('/w/fld15.json')));FL.update(json.load(open('/w/fld16.json')))

for r,F_ in FL.items():
    f=b.FindFootprintByReference(r);have={q.GetName():q for q in f.GetFields()}
    for k_,v_ in F_.items():
        if k_ in('Reference','Footprint'):continue
        if k_ in have:have[k_].SetText(v_)
        else:q=pcbnew.PCB_FIELD(f,pcbnew.FIELD_T_USER,k_);q.SetText(v_);q.SetVisible(False);q.SetLayer(pcbnew.F_Fab);f.Add(q)
f=b.FindFootprintByReference('P7');f.SetExcludedFromBOM(True)
for q in f.GetFields():q.SetVisible(False)
for d in list(b.GetDrawings()):
    if isinstance(d,pcbnew.PCB_TEXT):b.Delete(d)
def txt(t,x,y,a,s,h=.8,w=.15):
    q=pcbnew.PCB_TEXT(b);q.SetText(t);q.SetLayer(pcbnew.B_SilkS if s else pcbnew.F_SilkS);q.SetMirrored(bool(s));q.SetTextSize(pcbnew.VECTOR2I(int(h*T),int(h*T)));q.SetTextThickness(int(w*T))
    q.SetPosition(pcbnew.VECTOR2I(int(x*T),int(y*T)))
    v=(-a-19.5)%180          # angle in the squared-up view
    if v>90:v-=180
    q.SetTextAngleDegrees((v+19.5)%360);b.Add(q)
LB=json.load(open('/w/lab16.json'))
for t,x,y,a,s,h in LB['t']:txt(t,x,y,a,s,h)
for P in LB['l']:
    for p,q in zip(P,P[1:]+P[:1]):
        if abs(p[0]-q[0])+abs(p[1]-q[1])<.002:continue
        z=pcbnew.PCB_SHAPE(b);z.SetShape(pcbnew.SHAPE_T_SEGMENT);z.SetLayer(pcbnew.B_SilkS);z.SetWidth(int(.15*T));z.SetStart(pcbnew.VECTOR2I(int(p[0]*T),int(p[1]*T)));z.SetEnd(pcbnew.VECTOR2I(int(q[0]*T),int(q[1]*T)));b.Add(z)
txt(*LB['f'])
z=pcbnew.ZONE(b);z.SetIsRuleArea(True);z.SetDoNotAllowTracks(False);z.SetDoNotAllowVias(False);z.SetDoNotAllowPads(False);z.SetDoNotAllowFootprints(False);z.SetDoNotAllowZoneFills(True)
q=pcbnew.LSET();q.AddLayer(b.GetLayerID('In2.Cu'));q.AddLayer(b.GetLayerID('In3.Cu'));z.SetLayerSet(q);z.SetZoneName('P7 GND: inner planes 2 and 3 kept off, easier to solder')
o=z.Outline();o.NewOutline();import math
for i in range(16):o.Append(pcbnew.VECTOR2I(int((99.976+1.45*math.cos(i*math.pi/8))*T),int((88.131+1.45*math.sin(i*math.pi/8))*T)))
b.Add(z)
b.BuildConnectivity();pcbnew.ZONE_FILLER(b).Fill(b.Zones());pcbnew.SaveBoard(F,b)
