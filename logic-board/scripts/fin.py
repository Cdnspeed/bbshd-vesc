from pc import *
D=json.load(open('pl900.json'));D9=dict(D)
for r in('SJ1','SJ2','SJ3','R203','R204','R116','L101','U101','C107','R202','C119','R145','R146'):print(r,D[r])
def s(r,x=None,y=None,a=None):
    D[r]=list(D[r])
    for i,v in enumerate((x,y,a)):
        if v is not None:D[r][i]=v
s('SJ1',y=D['SJ2'][1],a=D['SJ2'][2])
s('R203',116.5,70.75);s('R204',119.25,78.25)
for r in('C119','R146','R145'):s(r,y=78.5)
s('C119',115.75);s('R146',114.5);s('R145',117.25)
s('C107',y=67.75);s('R202',140.5,71.75)
print(bad(D,[r for r in D if r in('SJ1','SJ2','SJ3','R203','R204','C107','R202','C119','R145','R146','R116')]));b=bad(D);print(b)
for r,k in(('SJ1','1'),('SJ1','3'),('SJ2','1'),('SJ3','1'),('U101','8'),('U101','2'),('U101','5'),('L101','1'),('C103','1'),('C102','1'),('C101','1'),('R106','1'),('R203','1'),('R204','1'),('R202','2')):print(r,k,[round(v,2) for v in pad(r,*D[r],k)],end=' ')
json.dump(D,open('pl901.json','w'))
