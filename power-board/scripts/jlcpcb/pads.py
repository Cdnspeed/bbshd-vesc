import pcbnew as p,json
b=p.LoadBoard('/work/jlc14/panel.kicad_pcb');o=json.load(open('/work/jlc14/panel.json'));X0,Y0,X1,Y1=o['X'];r=[]
for f in b.GetFootprints():
    if f.GetReference().startswith('MB'):continue
    for q in f.Pads():
        P=q.GetEffectivePolygon(p.B_Cu if f.IsFlipped() or f.GetReference().startswith('FB') else p.F_Cu,p.ERROR_INSIDE).Outline(0)
        r.append((f.GetReference(),'B' if f.IsFlipped() or f.GetReference().startswith('FB') else 'F',[(P.CPoint(i).x/1e6-X0,Y1-P.CPoint(i).y/1e6) for i in range(P.PointCount())]))
json.dump(r,open('/work/jlc14/pads.json','w'))
