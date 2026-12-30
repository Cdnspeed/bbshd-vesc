# panel only: smaller solder paste area on the cathode pad of D120-D125, for SOD-323 parts. Copper and mask unchanged.
import pcbnew as p
b=p.LoadBoard('/work/jlc13/panel.kicad_pcb')
for i in range(120,126):
    f=b.FindFootprintByReference(f'D{i}');fl=f.IsFlipped();pl=p.B_Paste if fl else p.F_Paste
    q=[q for q in f.Pads() if q.GetNumber()=='1'][0];o=[x for x in f.Pads() if x.GetNumber()=='2'][0]
    l=q.GetLayerSet();l.RemoveLayer(pl);q.SetLayerSet(l)
    c,a=q.GetPosition(),o.GetPosition();dx,dy=c.x-a.x,c.y-a.y;n=(dx*dx+dy*dy)**.5
    n0=f.GetPosition();r=p.PAD(f);f.Add(r);r.SetNumber('');r.SetAttribute(p.PAD_ATTRIB_SMD);r.SetShape(p.PAD_SHAPE_RECTANGLE);r.SetSize(p.VECTOR2I_MM(.9,.9))
    s=p.LSET();s.AddLayer(pl);r.SetLayerSet(s);r.SetPosition(p.VECTOR2I(int(n0.x+dx/n*1.15e6),int(n0.y+dy/n*1.15e6)));r.SetOrientation(q.GetOrientation())
p.SaveBoard('/work/jlc13/panel1.kicad_pcb',b,True)
b=p.LoadBoard('/work/jlc13/panel1.kicad_pcb');Q=[]
import json
X0,Y0,X1,Y1=json.load(open('/work/jlc13/panel.json'))['X']
for i in range(1,13):
    f=b.FindFootprintByReference(f'Q{i}')
    import math
    t=math.radians(f.GetOrientationDegrees());o=f.GetPosition();loc=lambda u,v:(o.x/1e6+u*math.cos(t)+v*math.sin(t)-X0,Y1-(o.y/1e6-u*math.sin(t)+v*math.cos(t)))
    g=[q for q in f.Pads() if q.GetNumber()=='G'][0].GetPosition();G=loc(-6.75,4.2);assert abs(G[0]-(g.x/1e6-X0))<.01 and abs(G[1]-(Y1-g.y/1e6))<.01
    Q.append(dict(r=f'Q{i}',g=G,p1=loc(-6.75,-4.2),dot=loc(-3.9,-3.9),body=[loc(u,v) for u,v in((-5.15,-5.05),(5.15,-5.05),(5.15,5.05),(-5.15,5.05))],s=[q for q in f.Pads() if q.GetNumber()=='S'][0].GetNetname(),d=[q for q in f.Pads() if q.GetNumber()=='D'][0].GetNetname()))
json.dump(Q,open('/work/jlc13/q.json','w'));print([(q['r'],q['d'],q['s']) for q in Q])
