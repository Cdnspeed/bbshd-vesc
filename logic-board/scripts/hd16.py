import pcbnew as k,json,math,os
T=1e6;LB='Idividual Parts Footprints, Symbols, 3D CAD';LP='/w/pk16/'+LB;V=lambda x,y:k.VECTOR2I(int(round(x*T)),int(round(y*T)))
f=k.FootprintLoad(LP,'R_0805_2012Metric_REDUCED');NM='LED_0805_2012Metric';f.SetFPID(k.LIB_ID(LB,NM));f.SetReference('D');f.SetValue('LED')
for m in list(f.Models()):pass
f.Models().clear()
for q in list(f.GraphicalItems()):
    if q.GetLayer()==k.F_SilkS:f.Delete(q)
def ln(a,b,l=k.F_SilkS,w=.12):
    s=k.PCB_SHAPE(f);s.SetShape(k.SHAPE_T_SEGMENT);s.SetLayer(l);s.SetWidth(int(w*T));s.SetStart(V(*a));s.SetEnd(V(*b));f.Add(s)
ln((-1.55,-.62),(-1.55,.62))           # bar at the cathode (pad 1)
k.FootprintSave(LP,f)
b=k.LoadBoard('/w/n1501/p.kicad_pcb');P=json.load(open('/w/pos.json'))
for r,(x,y,a,sz,_) in P.items():
    o=b.FindFootprintByReference(r)
    if sz:
        nm=NM if r in('D2','D3') else r[0]+('_0805_2012Metric_REDUCED' if sz=='0805' else '_0603_1608Metric_REDUCED')
        N={p.GetNumber():p.GetNet() for p in o.Pads()};h=k.FootprintLoad(LP,nm);h.SetFPID(k.LIB_ID(LB,nm));h.SetReference(r);h.SetValue(o.GetValue())
        have={q.GetName() for q in h.GetFields()}
        for q in o.GetFields():
            if q.GetName() not in have:
                z=k.PCB_FIELD(h,k.FIELD_T_USER,q.GetName());z.SetText(q.GetText());z.SetVisible(False);z.SetLayer(k.F_Fab);h.Add(z)
        ref0=o.GetPosition();b.Delete(o);b.Add(h);h.SetPosition(ref0);h.Flip(ref0,k.FLIP_DIRECTION_LEFT_RIGHT);
        for q in h.GetFields():q.SetVisible(False)
        for p in h.Pads():p.SetNet(N[p.GetNumber()])
        o=h
    o.SetPosition(V(x,y));o.SetOrientationDegrees(a)
os.makedirs('/w/n1601',exist_ok=True);k.SaveBoard('/w/n1601/p.kicad_pcb',b)
