import pcbnew,json
b=pcbnew.LoadBoard('/w/pk11/BBSHD Logic V10.kicad_pcb');T=1e6
LN=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu'];R=dict(tr=[],via=[],pad=[],zone=[])
pt=lambda o:[[o.CPoint(k).x/T,o.CPoint(k).y/T] for k in range(o.PointCount())]
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':R['via'].append([t.GetPosition().x/T,t.GetPosition().y/T,t.GetNetname()])
    else:R['tr'].append([b.GetLayerName(t.GetLayer()),t.GetStart().x/T,t.GetStart().y/T,t.GetEnd().x/T,t.GetEnd().y/T,t.GetWidth()/T,t.GetNetname()])
for f in b.Footprints():
    for p in f.Pads():
        for l in LN:
            i=b.GetLayerID(l)
            if p.IsOnLayer(i) and p.FlashLayer(i):
                s=p.GetEffectivePolygon(i)
                if s.OutlineCount():R['pad'].append([l,pt(s.Outline(0)),p.GetNetname(),p.GetDrillSize().x/T,p.GetPosition().x/T,p.GetPosition().y/T])
for z in b.Zones():
    if z.GetIsRuleArea():continue
    for l in LN:
        i=b.GetLayerID(l)
        if z.IsOnLayer(i):
            s=z.GetFilledPolysList(i)
            for k in range(s.OutlineCount()):R['zone'].append([l,z.GetNetname(),pt(s.Outline(k)),[pt(s.Hole(k,h)) for h in range(s.HoleCount(k))]])
json.dump(R,open('/w/ly.json','w'));print({k:len(v) for k,v in R.items()})
