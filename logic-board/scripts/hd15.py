import pcbnew as k
T=1e6;LB='Idividual Parts Footprints, Symbols, 3D CAD';LP='/w/pk15/'+LB;V=lambda x,y:k.VECTOR2I(int(round(x*T)),int(round(y*T)))
NM='Crystal_5032_2pads';f=k.FOOTPRINT(None);f.SetFPID(k.LIB_ID(LB,NM));f.SetReference('Y1');f.SetValue('CRYSTAL');f.SetAttributes(k.FP_SMD)
for n,x in(('1',-1.8),('3',1.8)):
    p=k.PAD(f);p.SetNumber(n);p.SetAttribute(k.PAD_ATTRIB_SMD);p.SetShape(k.PAD_SHAPE_ROUNDRECT);p.SetRoundRectRadiusRatio(.12);p.SetSize(V(1.7,2.4));s=k.LSET()
    for l in(k.F_Cu,k.F_Mask,k.F_Paste):s.AddLayer(l)
    p.SetLayerSet(s);p.SetPosition(V(x,0));f.Add(p)
def pl(l,w,a,b):
    q=[(-a,-b),(a,-b),(a,b),(-a,b)]
    for c,d in zip(q,q[1:]+q[:1]):
        s=k.PCB_SHAPE(f);s.SetShape(k.SHAPE_T_SEGMENT);s.SetLayer(l);s.SetWidth(int(w*T));s.SetStart(V(*c));s.SetEnd(V(*d));f.Add(s)
pl(k.F_Fab,.1,2.5,1.6);pl(k.F_CrtYd,.05,2.75,1.7);f.Reference().SetLayer(k.F_Fab);f.Value().SetLayer(k.F_Fab);k.FootprintSave(LP,f)
b=k.LoadBoard('/w/n1401/p.kicad_pcb')
def swap(r,nm,rot=None,net=None,dp=(0,0)):
    o=b.FindFootprintByReference(r);N={p.GetNumber():p.GetNet() for p in o.Pads()};pos=o.GetPosition();a=o.GetOrientationDegrees();fl=o.IsFlipped()
    h=k.FootprintLoad(LP,nm);h.SetFPID(k.LIB_ID(LB,nm));h.SetReference(r);h.SetValue(o.GetValue())
    have={q.GetName() for q in h.GetFields()}
    for q in o.GetFields():
        if q.GetName() not in have:
            z=k.PCB_FIELD(h,k.FIELD_T_USER,q.GetName());z.SetText(q.GetText());z.SetVisible(False);z.SetLayer(k.F_Fab);h.Add(z)
    b.Delete(o);b.Add(h);h.SetPosition(pos+V(*dp))
    if fl:h.Flip(h.GetPosition(),k.FLIP_DIRECTION_LEFT_RIGHT if hasattr(k,'FLIP_DIRECTION_LEFT_RIGHT') else False)
    h.SetOrientationDegrees(a if rot is None else rot)
    for q in h.GetFields():q.SetVisible(False)
    for p in h.Pads():p.SetNet(N[p.GetNumber()])
    print(r,[(p.GetNumber(),p.GetNetname(),round((p.GetPosition().x)/T,2),round(p.GetPosition().y/T,2)) for p in h.Pads()],h.IsFlipped())
import math
for r in('Q102','Q103','Q104','Q105'):swap(r,'SOT-23',dp=(.18,.09) if r=='Q102' else (0,0))
a=math.radians(19.5)
u,v=0,-.1;swap('Y1',NM,rot=109.5 ,dp=(u*math.cos(a)+v*math.sin(a),-u*math.sin(a)+v*math.cos(a)))
# 1N5819WS (SOD-323) on the old lands: less paste on the long pad
for r in('D115','D203'):
    f=b.FindFootprintByReference(r)
    p=next(p for p in f.Pads() if p.GetNumber()=='1');s=p.GetLayerSet();s.RemoveLayer(k.F_Paste);p.SetLayerSet(s)
    c=f.GetPosition();d=p.GetPosition()-c;m=math.hypot(d.x,d.y);z=k.PAD(f);z.SetNumber('');z.SetAttribute(k.PAD_ATTRIB_SMD);z.SetShape(k.PAD_SHAPE_RECTANGLE);z.SetSize(V(.9,.9));q=k.LSET();q.AddLayer(k.F_Paste);z.SetLayerSet(q);z.SetPosition(k.VECTOR2I(int(c.x+d.x/m*1.15*T),int(c.y+d.y/m*1.15*T)));z.SetOrientation(f.GetOrientation());f.Add(z)
import os;os.makedirs('/w/n1501',exist_ok=True);k.SaveBoard('/w/n1501/p.kicad_pcb',b)
