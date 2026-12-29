import sys;sys.path.insert(0,'/tmp/w13');from cu import *
S="/mnt/project-files/Shrimp-12FET-R12/VESC Shrimp_AMPLIFIER_12FET/"
def fix(f):
    n=0
    for e in g(f,'fp_line'):
        if g(e,'layer')[0][1]!='F.SilkS':continue
        a,b=g(e,'start')[0],g(e,'end')[0]
        if abs(abs(float(a[2]))-4.95)<.01:a[2]=b[2]=('-' if float(a[2])<0 else '')+'5.25';n+=1
        elif abs(float(a[2])+4.2)<.01:a[1],b[1]='-7.1','-6.4';a[2]=b[2]='-5.05';n+=1
    return n
print([fix(f) for r,f in F.items() if r[0]=='Q'])
open(D,'w',encoding='utf8').write(ser(bd)+'\n')
L=S+'Idividual Parts Footprints, Symbols, 3D CAD/Infineon_PG-HDSOP-16_TOLT.kicad_mod'
t=parse(open(L).read());print(fix(t));open(L,'w').write(ser(t)+'\n')
