from pl11 import *
D['U103']=[136.5,69.6,180.,0];D['C108']=[136.5,65.1,180.,0];D['C205']=[136.5,67.05,180.,0]
D['C109']=[133.65,70.1,90.,0];D['R108']=[136.95,72.5,90.,0];D['R109']=[138.3,72.5,90.,0]
D['L102']=[137.9,66.8,0.,1]
x,y,a,s=D['IC101'];D['IC101']=[x,y-1.2,a,s]
D['R206']=[99.7,99.35,270.,0];D['R205']=[101.1,99.35,270.,0]
for r,px in(('R209',101.6),('R210',100.35),('R208',99.1),('R207',97.85)):D[r]=[px,109.4,90.,1]
for c,px in(('C204',97.75),('C202',99.25),('C203',96.25)):D[c]=[px,86.85,90.,0]
new='U103 C108 C205 C109 R108 R109 L102 IC101 R205 R206 R207 R208 R209 R210 C202 C203 C204'.split()
if __name__=='__main__':
    print(bad(D,new,c=.3))
    J=json.load(open('g1001.json'));jp=[Point(k2f(*p['c'])) for p in J['pads'] if p['r'] in('JM','JM1')];print(len(jp))
    for r in('R207','R208','R209','R210','IC101'):print(r,round(min(g(r,*D[r]).distance(p) for p in jp)-.6,2),[(k,[round(v,2) for v in pad(r,*D[r],k)]) for k in('1','2')])
    print([(k,[round(v,2) for v in pad('IC101',*D['IC101'],k)]) for k in('6','7','14','15','17','18')],[(r,[round(v,2) for v in pad(r,*D[r],'1')]) for r in('C202','C203','C204','R154','R152','R150')])
    print(shapely.Polygon(P['U102']['cy']).bounds,[ [round(v,2) for v in pad('U102',*D['U102'],q['n'])]+[q['n'],q['box']] for q in P['U102']['pads']])
    json.dump(D,open('pl1101.json','w'));pic(D,'r8.png',(84,144),(62,116))
