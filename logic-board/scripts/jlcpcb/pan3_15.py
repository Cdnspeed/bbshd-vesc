import pcbnew as k,json
F='/w/jp15p/BBSHD Logic V15 panel.kicad_pcb'
b=k.LoadBoard('/w/pk16/BBSHD Logic V15.kicad_pcb');j=json.load(open('/w/pan2.json'));mm=k.FromMM
V=lambda x,y:k.VECTOR2I(mm(x),mm(y))
n=0
for d in list(b.GetDrawings()):
    if d.GetLayer()==k.Edge_Cuts:b.Delete(d);n+=1
print('edges removed',n,'fp edges',sum(1 for f in b.GetFootprints() for d in f.GraphicalItems() if d.GetLayer()==k.Edge_Cuts))
def poly(c):
    c=[V(*p) for p in c]
    if c[0]==c[-1]:c=c[:-1]
    for a,e in zip(c,c[1:]+c[:1]):
        if a==e:continue
        s=k.PCB_SHAPE(b);s.SetShape(k.SHAPE_T_SEGMENT);s.SetStart(a);s.SetEnd(e);s.SetLayer(k.Edge_Cuts);s.SetWidth(mm(.05));b.Add(s)
poly(j['ext']);[poly(i) for i in j['ints']]
def fp(ref,x,y,dr=None,bot=False):
    f=k.FOOTPRINT(b);f.SetReference(ref);f.SetValue(ref[:2]);f.SetPosition(V(x,y))
    f.SetAttributes(k.FP_EXCLUDE_FROM_POS_FILES|k.FP_EXCLUDE_FROM_BOM|k.FP_BOARD_ONLY)
    f.Reference().SetVisible(False);f.Value().SetVisible(False)
    p=k.PAD(f);p.SetShape(k.PAD_SHAPE_CIRCLE)
    if dr:
        p.SetAttribute(k.PAD_ATTRIB_NPTH);p.SetSize(V(dr,dr));p.SetDrillSize(V(dr,dr));p.SetLayerSet(k.PAD.UnplatedHoleMask())
    else:
        p.SetAttribute(k.PAD_ATTRIB_SMD);p.SetSize(V(1,1));s=k.LSET()
        s.AddLayer(k.B_Cu if bot else k.F_Cu);s.AddLayer(k.B_Mask if bot else k.F_Mask);p.SetLayerSet(s)
        p.SetLocalSolderMaskMargin(mm(.5));p.SetLocalClearance(mm(.5))
    p.SetPosition(V(x,y));f.Add(p);b.Add(f)
for i,(x,y) in enumerate(j['fid']):fp(f'FIDT{i+1}',x,y);fp(f'FIDB{i+1}',x,y,bot=True)
for i,(x,y) in enumerate(j['tool']):fp(f'TOOL{i+1}',x,y,2.0)
for i,(x,y) in enumerate(j['holes']):fp(f'MB{i+1}',x,y,.6)
P=j['P']
for lay,mir in((k.F_SilkS,False),(k.B_SilkS,True)):
    t=k.PCB_TEXT(b);t.SetText('BBSHD Logic V15 panel   rails break off');t.SetPosition(V((P[0]+P[2])/2,P[1]+2.8));t.SetLayer(lay);t.SetMirrored(mir)
    t.SetTextSize(V(1.2,1.2));t.SetTextThickness(mm(.18));b.Add(t)
b.GetDesignSettings().SetAuxOrigin(V(P[0],P[3]))
k.SaveBoard(F,b)
