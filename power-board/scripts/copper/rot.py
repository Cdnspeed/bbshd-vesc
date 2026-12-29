import pcbnew as p
P='/work/fab/VESC Shrimp_AMPLIFIER.kicad_pcb'
b=p.LoadBoard(P);c=p.VECTOR2I_MM(130,100)
def bb(b):
    x=[];y=[]
    for d in b.GetDrawings():
        if d.GetLayer()==p.Edge_Cuts:
            for q in(d.GetStart(),d.GetEnd()):x.append(q.x/1e6);y.append(q.y/1e6)
    return round(max(x)-min(x),3),round(max(y)-min(y),3)
print('before',bb(b))
for A in(61,-61,151,-151):
    b=p.LoadBoard(P);a=p.EDA_ANGLE(A,p.DEGREES_T)
    for L in(b.GetFootprints(),b.GetTracks(),b.GetDrawings(),b.Zones()):
        for i in list(L):i.Rotate(c,a)
    s=bb(b);print(A,s)
    if max(s)<99.3:
        print('using',A);p.SaveBoard('/work/fab/turned.kicad_pcb',b,True);open('/work/fab/ang','w').write(str(A));break
