from pj import *
MV=json.load(open('/tmp/kc/root/work/mv.json'))
D=lambda z:None
sel={'C144':((106.58,95.61),(108.4,97.8),100),'R183':((106.58,95.61),(109.0,94.8),315),
 'C145':((121.61,80.58),(120.48,80.21),190),'R118':((121.61,80.58),(118.01,82.19),130),
 'C146':((156.34,81.04),(154.89,80.54),180),'R184':((156.34,81.04),(157.04,81.74),90)}
sv={'C146':(153.94,80.54),'R184':(155.74,82.57)}
print('=====')
for r,(gv,c,a) in sel.items():
    hp=.95 if r[0]=='C' else .8;ps=(c[0]+hp*math.cos(math.radians(a)),c[1]+hp*math.sin(math.radians(a)));p=r and MV[r][0][-1]
    o=MV[r];s=sv.get(r) or None
    MV[r]=[o[0],o[1],0,list(gv),list(c),a,list(s) if s else list(ps),0 if s else 1]
json.dump(MV,open('/tmp/kc/root/work/mv14.json','w'),indent=1)
for r,v in MV.items():
    q=rect(v[4],*DM['0805' if r[0]=='C' else '0603'],v[5]);print(r,'gap insul,pad,slot',gap(v[0][-1],q),'via dist',round(math.dist(v[3],v[4]),2))
