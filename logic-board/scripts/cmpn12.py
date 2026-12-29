import pcbnew,xml.etree.ElementTree as E
N={(q.get('ref'),q.get('pin')):n.get('name') for n in E.parse('/w/pk12n.xml').getroot().iter('net') for q in n.iter('node')}
b=pcbnew.LoadBoard('/w/pk12/BBSHD Logic V11.kicad_pcb');a=pcbnew.LoadBoard('/w/pk11/BBSHD Logic V10.kicad_pcb')
B={(f.GetReference(),p.GetNumber()):p.GetNetname() for f in b.Footprints() for p in f.Pads() if p.GetNumber()}
print('diff',[(k,N.get(k),B.get(k)) for k in sorted(set(N)|set(B)) if (N.get(k) or '')!=(B.get(k) or '') and k[0][0]!='#'][:20])
def geo(b):return {(f.GetReference(),p.GetNumber()):(p.GetPosition().x,p.GetPosition().y,p.GetDrillSize().x) for f in b.Footprints() if f.GetReference()[0] in 'HJM' for p in f.Pads()}
print('fixed parts moved',[k for k in geo(a) if geo(a)[k]!=geo(b).get(k)])
ed=lambda b:sorted((d.GetStart().x,d.GetStart().y,d.GetEnd().x,d.GetEnd().y) for d in b.GetDrawings() if d.GetLayerName()=='Edge.Cuts')
print('outline same',ed(a)==ed(b),len(ed(a)))
