import json,openpyxl,warnings;warnings.simplefilter('ignore')
s=openpyxl.load_workbook('q13/q.xlsx').active;J={}
for r in s.iter_rows(min_row=6,values_only=True):
    if r[11] or r[4]:
        c=next((x for x in r if isinstance(x,str) and x.startswith('C') and x[1:].isdigit()),None)
        if c:J[c]=(float(r[14]),float(r[16]),len(r[0].split(',')))
print(len(J),round(sum(v[1] for v in J.values()),2))
P={}
for l in open('jall.tsv'):
    z=l.rstrip('\n').split('\t')
    if len(z)>5:
        try:P[z[0]]=float(z[5])
        except:pass
d=json.load(open('ord16v.json'));C={l.split('\t')[0]:l.split('\t')[1] for l in open('jcls.tsv')}
def cost(bom):
    t=0;est=0
    for n,ref,fp,c in bom:
        k=len(ref.split(','));q=5*k+(15 if '0402' in fp or '0603' in fp or '0805' in fp else 8 if 'SOD' in fp or '1206' in fp or 'SOT' in fp else 3)
        if c in J:q0,p0,_=J[c];x=p0/q0*max(q0 if k==J[c][2] else q,5*k)
        elif c in P:x=P[c]*q;est+=x
        else:print('no price',n,ref);x=0
        t+=x
    return round(t,2),round(est,2)
print('A top',cost(d['bomA']),'B both',cost(d['bomB']))
import collections
v=json.load(open('ord13.json'));sd={c[0]:c[3] for c in v['cpl']}
vt=[[r[0],','.join(x for x in r[1].split(',') if sd[x]=='Top'),r[2],r[3]] for r in v['bom']];vt=[r for r in vt if r[1]]
print('V13 top parts',cost(vt),'ext',sum(r[3] not in C for r in vt),'types',len(vt))
print('A classes',collections.Counter(C.get(r[3],'E') for r in d['bomA']),'B',collections.Counter(C.get(r[3],'E') for r in d['bomB']))
hb=0
for c,g,n,cl in d['hand']:
    k=len(g);u=J[c][1]/J[c][0] if c in J else P.get(c);
    m=5*k if (u or 1)>.05 else max(5*k+5,20)
    hb+=(u or 0)*m;print(f"{n} | {','.join(g)} | {c} | {cl} | {u and round(u,3)} | {m}")
print('hand parts',round(hb,2))
