import pcbnew as k,json,math
b=k.LoadBoard('/w/jp15p/BBSHD Logic V15 panel.kicad_pcb');o=[]
for f in b.GetFootprints():
    a=math.radians(f.GetOrientationDegrees());p0=f.GetPosition();q=[]
    for p in f.Pads():
        if not p.GetNumber():continue
        v=p.GetPosition()-p0;x,y=v.x/1e6,v.y/1e6
        X=x*math.cos(a)-y*math.sin(a);Y=x*math.sin(a)+y*math.cos(a)
        r=(p.GetOrientationDegrees()-f.GetOrientationDegrees())%180
        s=p.GetSize();w,h=s.x/1e6,s.y/1e6
        if abs(r-90)<1:w,h=h,w
        q.append([p.GetNumber(),round(X,3),round(Y,3),w,h,p.GetNetname()])
    o.append(dict(ref=f.GetReference(),x=p0.x/1e6,y=p0.y/1e6,rot=f.GetOrientationDegrees(),bot=f.IsFlipped(),fp=str(f.GetFPID().GetLibItemName()),pads=q))
json.dump(o,open('/w/cen15.json','w'))
