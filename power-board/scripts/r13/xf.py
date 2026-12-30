
import pcbnew,sys,pickle
b=pcbnew.LoadBoard(sys.argv[1]);mm=lambda v:v/1e6
FL={};TR=[];VI=[]
for z in b.Zones():
    if z.GetIsRuleArea():continue
    for l in z.GetLayerSet().Seq():
        s=z.GetFilledPolysList(l)
        for k in range(s.OutlineCount()):
            c=lambda ln:[(mm(ln.CPoint(i).x),mm(ln.CPoint(i).y)) for i in range(ln.PointCount())]
            FL.setdefault(b.GetLayerName(l),[]).append((z.GetNetname(),c(s.Outline(k)),[c(s.Hole(k,h)) for h in range(s.HoleCount(k))]))
for t in b.GetTracks():
    if t.Type()==pcbnew.PCB_VIA_T:p=t.GetPosition();VI.append((t.GetNetname(),mm(p.x),mm(p.y)))
    else:a,c=t.GetStart(),t.GetEnd();TR.append((t.GetNetname(),b.GetLayerName(t.GetLayer()),(mm(a.x),mm(a.y)),(mm(c.x),mm(c.y)),mm(t.GetWidth())))
pickle.dump((FL,TR,VI),open(sys.argv[2],'wb'),protocol=4)
