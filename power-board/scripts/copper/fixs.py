import sys,os,shutil;sys.path.insert(0,'/tmp/w13');from cu import *
d=os.path.dirname(D)+'/';p=d+'VESC Shrimp_AMPLIFIER.kicad_sch';s=load(p);n0=len(s)
def hit(e):
    if not isinstance(e,list) or e[0] not in('global_label','symbol'):return False
    a=g(e,'at')
    return bool(a) and a[0][1] in('565.15','585.47') and a[0][2] in('652.78','660.4')
def wh(e):
    if not isinstance(e,list) or e[0]!='wire':return False
    return any(q[1] in('565.15','585.47') and 652<=float(q[2])<=661 for q in g(g(e,'pts')[0],'xy'))
s[:]=[e for e in s if not(hit(e) or wh(e))];open(p,'w',encoding='utf8').write(ser(s)+'\n');print('schematic leftovers removed',n0-len(s))
L='Idividual Parts Footprints, Symbols, 3D CAD/';R='/mnt/project-files/Bafang BBSHD VESC pcb/reference folder/VESC Shrimp/VESC Shrimp_AMPLIFIER/'+L
for n in('C_0603_1608Metric_REDUCED','C_0805_2012Metric_REDUCED','R_0805_2012Metric_REDUCED'):shutil.copy(R+n+'.kicad_mod',d+L)
