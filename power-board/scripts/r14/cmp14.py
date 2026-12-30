import pcbnew
A=pcbnew.LoadBoard('/work/jlc/r12.kicad_pcb');B=pcbnew.LoadBoard('/work/jlc14/r14.kicad_pcb')
N='R118 R183 R184 R185 R186 R187 C141 C142 C143 C144 C145 C146'.split()
f=lambda b:{(p.GetParentFootprint().GetReference(),p.GetNumber(),p.GetPosition().x,p.GetPosition().y,p.GetSize().x,p.GetSize().y,p.GetNetname()) for p in b.GetPads() if p.GetParentFootprint().GetReference() not in N}
e=lambda b:sorted((d.GetStart().x,d.GetStart().y,d.GetEnd().x,d.GetEnd().y) for d in b.GetDrawings() if d.GetLayer()==pcbnew.Edge_Cuts)
n=lambda b:{(p.GetParentFootprint().GetReference(),p.GetNumber(),p.GetNetname()) for p in b.GetPads()}
print('other pads equal',f(A)==f(B),len(f(A)),'outline equal',e(A)==e(B),'netlist equal',n(A)==n(B))
print('F side',sorted({x.GetReference() for x in B.GetFootprints() if not x.IsFlipped()}))
