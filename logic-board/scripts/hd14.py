import pcbnew as k,json,math
T=1e6;LB='Idividual Parts Footprints, Symbols, 3D CAD';LP='/w/pk14/'+LB;NM='Header_Program_4+3_P2.54mm'
PN={'1':(2.7,-1.5,'+3.3V VCC'),'2':(.16,1.04,'GND'),'3':(-4.92,1.04,'SWDIO'),'4':(-2.38,1.04,'SWCLK'),'5':(2.7,1.04,'NRST'),'6':(.16,-1.5,'NRF_SWDIO'),'7':(-2.38,-1.5,'NRF_SWCLK')}
f=k.FOOTPRINT(None);f.SetFPID(k.LIB_ID(LB,NM));f.SetReference('P7');f.SetValue('PROGRAMMING HEADER')
V=lambda x,y:k.VECTOR2I(int(round(x*T)),int(round(y*T)))
f.SetAttributes(k.FP_THROUGH_HOLE)
for n,(x,y,_) in PN.items():
    p=k.PAD(f);p.SetNumber(n);p.SetAttribute(k.PAD_ATTRIB_PTH);p.SetShape(k.PAD_SHAPE_RECTANGLE if n=='1' else k.PAD_SHAPE_CIRCLE);p.SetSize(V(1.6,1.6));p.SetDrillSize(V(1,1));p.SetLayerSet(k.PAD.PTHMask());p.SetPosition(V(x,y));f.Add(p)
def pl(l,w,q):
    for a,b in zip(q,q[1:]+q[:1]):
        s=k.PCB_SHAPE(f);s.SetShape(k.SHAPE_T_SEGMENT);s.SetLayer(l);s.SetWidth(int(w*T));s.SetStart(V(*a));s.SetEnd(V(*b));f.Add(s)
o=[(-3.65,-2.77),(3.97,-2.77),(3.97,2.31),(-6.19,2.31),(-6.19,-.23),(-3.65,-.23)]
pl(k.F_Fab,.1,o)
def inf(e):return [(-3.65-e,-2.77-e),(3.97+e,-2.77-e),(3.97+e,2.31+e),(-6.19-e,2.31+e),(-6.19-e,-.23-e),(-3.65-e,-.23-e)]
pl(k.F_CrtYd,.05,inf(.1));pl(k.B_CrtYd,.05,[(-3.3,-2.4),(3.6,-2.4),(3.6,1.95),(-5.8,1.95),(-5.8,.15),(-3.3,.15)])
f.Reference().SetLayer(k.F_Fab);f.Value().SetLayer(k.F_Fab)
k.FootprintSave(LP,f)
b=k.LoadBoard('/w/n1302/p.kicad_pcb')
old=b.FindFootprintByReference('P7');print([ (q.GetName(),q.GetText()[:50],q.IsVisible()) for q in old.GetFields()])
b.Delete(old);b.Delete(b.FindFootprintByReference('P8'))
h=k.FootprintLoad(LP,NM);h.SetFPID(k.LIB_ID(LB,NM));b.Add(h);h.SetPosition(k.VECTOR2I(99478000,87204000));h.SetOrientationDegrees(19.5)
h.SetReference('P7');h.SetValue('PROGRAMMING HEADER')
for q in(h.Reference(),h.Value()):q.SetVisible(False)
for p in h.Pads():p.SetNet(b.FindNet(PN[p.GetNumber()][2]))
k.SaveBoard('/w/n1401/p.kicad_pcb',b)
