# run in KiCad python: argv: board-in, routes.json, board-out
import pcbnew,json,sys
b=pcbnew.LoadBoard(sys.argv[1]);b.SetCopperLayerCount(6);R=json.load(open(sys.argv[2]));T=1e6
mm=lambda x,y:pcbnew.VECTOR2I(int(round(x*T)),int(round(y*T)))
L={n:b.GetLayerID(n) for n in('F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu')}
for t in list(b.GetTracks()):b.Delete(t)
for z in list(b.Zones()):b.Delete(z)
for n,l,w,p,q in R['tracks']:
    t=pcbnew.PCB_TRACK(b);t.SetStart(mm(*p));t.SetEnd(mm(*q));t.SetLayer(L[l]);t.SetWidth(int(w*T));t.SetNet(b.FindNet(n));b.Add(t)
for n,x,y in R['vias']:
    v=pcbnew.PCB_VIA(b);v.SetPosition(mm(x,y));v.SetWidth(int(.45*T));v.SetDrill(int(.25*T));v.SetNet(b.FindNet(n));v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);b.Add(v)
def zone(net,layers,pts,pr,cl=.2,solid=False):
    z=pcbnew.ZONE(b);z.SetNet(b.FindNet(net));ls=pcbnew.LSET()
    for l in layers:ls.AddLayer(L[l])
    z.SetLayerSet(ls);o=z.Outline();o.NewOutline()
    for p in pts:o.Append(mm(*p))
    z.SetAssignedPriority(pr);z.SetLocalClearance(int(cl*T));z.SetMinThickness(int(.2*T));z.SetThermalReliefGap(int(.2*T));z.SetThermalReliefSpokeWidth(int(.25*T))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL);z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z);return z
zone('GND',['F.Cu','In1.Cu','In2.Cu','In3.Cu','B.Cu'],R['out'],0);zone('+3.3V VCC',['In4.Cu'],R['out'],1)
for z in R.get('zones',[]):zone(*z)
b.BuildConnectivity();pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[3],b)
