import sys;sys.path.insert(0,'/tmp/w13');from geo import *
D='/mnt/project-files/Shrimp-12FET-R12/VESC Shrimp_AMPLIFIER_12FET/VESC Shrimp_AMPLIFIER.kicad_'
def schnets(path):
    t=load(path);par={}
    def fd(x):
        par.setdefault(x,x)
        while par[x]!=x:x=par[x]
        return x
    def un(a,b):par[fd(a)]=fd(b)
    K=lambda x,y:(round(float(x)*100),round(float(y)*100))
    W=[]
    for w in g(t,'wire'):
        p=[K(q[1],q[2]) for q in g(g(w,'pts')[0],'xy')];W.append(p);un(*p)
    def on(p):
        for a,b in W:
            if min(a[0],b[0])<=p[0]<=max(a[0],b[0]) and min(a[1],b[1])<=p[1]<=max(a[1],b[1]) and (a[0]==b[0] or a[1]==b[1]):un(p,a)
    for j in g(t,'junction'):on(K(*g(j,'at')[0][1:3]))
    for a,b in W:on(a);on(b)
    lb={L[1]:L for L in g(t,'lib_symbols')[0][1:]};pins=[];name={}
    for l in g(t,'global_label'):
        p=K(*g(l,'at')[0][1:3]);fd(p);on(p);un(p,('N',l[1]))
    for s in g(t,'symbol'):
        a=[float(v) for v in g(s,'at')[0][1:]];r=math.radians(a[2]);L=lb[(g(s,'lib_name') or g(s,'lib_id'))[0][1]]
        mi=[m[1] for m in g(s,'mirror')]
        for u in g(L,'symbol'):
            for q in g(u,'pin'):
                x,y=[float(v) for v in g(q,'at')[0][1:3]];y=-y
                X=x*math.cos(r)+y*math.sin(r);Y=-x*math.sin(r)+y*math.cos(r)
                if 'x' in mi:Y=-Y
                if 'y' in mi:X=-X
                p=K(a[0]+X,a[1]+Y);fd(p);on(p)
                if ref(s)[0]=='#':
                    if g(s,'lib_id')[0][1]=='power:GND':un(p,('N','GND'))
                else:pins.append((ref(s),g(q,'number')[0][1],p))
    G={}
    for r_,n,p in pins:G.setdefault(fd(p),set()).add((r_,n))
    nm={fd(k):k[1] for k in list(par) if k[0]=='N'}
    return {frozenset(v):nm.get(k,'?') for k,v in G.items()}
def pcbnets(path):
    G={}
    for f in g(load(path),'footprint'):
        for p in g(f,'pad'):
            for n in g(p,'net'):G.setdefault(n[-1],set()).add((ref(f),p[1]))
    return {k:frozenset(v) for k,v in G.items()}
for s_,p_ in((AMP.replace('kicad_pcb','kicad_sch'),AMP),(D+'sch',D+'pcb')):
    s=schnets(s_);p=pcbnets(p_);ps={v:k for k,v in p.items()}
    print('sch nets',len(s),'pcb nets',len(p),'matching',len(set(s)&set(ps)))
    for v in set(s)-set(ps):
        if len(v)>1 or s[v]!='?':print(' sch only',s[v],sorted(v)[:14])
    for v in set(ps)-set(s):print(' pcb only',ps[v],sorted(v)[:14])
n=load(D+'pcb');o=load(AMP);br=n
N={ref(f):f for f in g(n,'footprint')};OO={ref(f):f for f in g(o,'footprint')};R={ref(f):f for f in g(br,'footprint')}
print('Q',sum(1 for r in N if re.fullmatch(r'Q\d+',r)),'parts',len(N),'refs dup',len(N)!=len(g(n,'footprint')))
u=re.findall(r'\(uuid "([^"]+)"',open(D+'pcb').read());print('dup uuids',len(u)-len(set(u)))
sch=load(D+'sch');P={g(s,'uuid')[0][1]:ref(s) for s in g(sch,'symbol')}
print('path mismatch',[r for r,f in N.items() if g(f,'path') and P.get(g(f,'path')[0][1].split('/')[-1])!=r])
