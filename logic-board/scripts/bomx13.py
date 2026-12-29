import pcbnew,json
b=pcbnew.LoadBoard('/w/pk13/BBSHD Logic V12.kicad_pcb');o=[]
for f in b.Footprints():
    d={q.GetName():q.GetText() for q in f.GetFields()}
    o.append(dict(ref=f.GetReference(),val=f.GetValue(),fp=str(f.GetFPID().GetLibItemName()),dnp=f.IsDNP(),xbom=bool(f.GetAttributes()&pcbnew.FP_EXCLUDE_FROM_BOM),side='B' if f.IsFlipped() else 'F',**{'f_'+k:v for k,v in d.items() if v and k not in('Reference','Value','Footprint','Description')}))
json.dump(o,open('/w/bomx13.json','w'))
