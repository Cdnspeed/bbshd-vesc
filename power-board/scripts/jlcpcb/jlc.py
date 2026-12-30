# compare panel with R12, then write part table for the JLCPCB files
import pcbnew as p,json,math
a=p.LoadBoard('/work/jlc13/r13.kicad_pcb');b=p.LoadBoard('/work/jlc13/panel.kicad_pcb')
o=json.load(open('/work/jlc13/panel.json'));X0,Y0,X1,Y1=o['X']
c=p.VECTOR2I_MM(130,100);g=p.EDA_ANGLE(71,p.DEGREES_T)
for L in(a.GetFootprints(),a.GetTracks(),a.Zones()):
    for i in list(L):i.Rotate(c,g)
def tk(b):return sorted((t.GetClass(),t.GetLayer(),t.GetNetname(),t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y,t.GetWidth(p.F_Cu) if t.GetClass()=='PCB_VIA' else t.GetWidth()) for t in b.GetTracks())
def pd(b):return sorted((f.GetReference(),q.GetNumber(),q.GetNetname(),q.GetPosition().x,q.GetPosition().y,q.GetSize(p.F_Cu).x,q.GetDrillSize().x) for f in b.GetFootprints() if not f.GetReference().startswith(('FT','FB','MB','TH1','TH2','TH3','TH4')) or f.GetReference()=='TH101' for q in f.Pads())
def zn(b):return sorted((z.GetNetname(),b.GetLayerName(l),round(z.GetFilledPolysList(l).Area()/1e12,3)) for z in b.Zones() if not z.GetIsRuleArea() for l in z.GetLayerSet().Seq())
for n,f in(('tracks+vias',tk),('pads',pd),('zones',zn)):
    u,v=f(a),f(b);bad=sum(1 for i,j in zip(u,v) if any((abs(k-m)>5 if isinstance(k,(int,float)) and not isinstance(k,bool) else k!=m) for k,m in zip(i,j)));print(n,len(u),len(v),'different',bad)
out=[]
for f in b.GetFootprints():
    r=f.GetReference()
    if r.startswith(('FT','FB','MB')) or (r.startswith('TH') and r!='TH101') or r[0]=='H':continue
    bb=None;pos=f.GetPosition();rot=f.GetOrientationDegrees();th=math.radians(rot)
    loc=[]
    for q in f.Pads():
        P=q.GetEffectivePolygon(p.B_Cu if f.IsFlipped() else p.F_Cu,p.ERROR_INSIDE).Outline(0)
        for i in range(P.PointCount()):
            dx,dy=P.CPoint(i).x-pos.x,P.CPoint(i).y-pos.y
            loc.append((dx*math.cos(th)-dy*math.sin(th),dx*math.sin(th)+dy*math.cos(th)))
    lx=(min(x for x,_ in loc)+max(x for x,_ in loc))/2;ly=(min(y for _,y in loc)+max(y for _,y in loc))/2
    cx=pos.x+lx*math.cos(th)+ly*math.sin(th);cy=pos.y-lx*math.sin(th)+ly*math.cos(th)
    q1=[q for q in f.Pads() if q.GetNumber() in('1','G')][0];s=[q for q in f.Pads() if q.GetNumber()=='S']
    out.append(dict(ref=r,x=cx/1e6-X0,y=Y1-cy/1e6,side='Bottom' if f.IsFlipped() else 'Top',rot=rot,off=math.hypot(lx,ly)/1e6,p1=(q1.GetPosition().x/1e6-X0,Y1-q1.GetPosition().y/1e6),fn=q1.GetPinFunction(),net=q1.GetNetname(),fp=f.GetFPIDAsString().split(':')[1],val=f.GetValue()))
json.dump(out,open('/work/jlc13/parts.json','w'));print([(d['ref'],round(d['off'],2)) for d in out if d['off']>.03])
print([(d['ref'],d['fn'],d['net']) for d in out if d['ref'][0]=='D'])
