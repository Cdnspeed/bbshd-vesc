import re,collections
def ger(f):
    ap={};mac={};cur=None;out=collections.Counter();x=y=0;pol='D';mode='1';reg=None;t=open(f).read()
    for m in re.finditer(r'%AM(.*?)%',t,re.S):
        n,b=m.group(1).split('*',1);mac[n]=re.sub(r'\s','',b)
    t=re.sub(r'%AM.*?%','',t,flags=re.S)
    for l in t.split('\n'):
        l=l.strip()
        m=re.match(r'%ADD(\d+)([^,*]+),?(.*)\*%',l)
        if m:ap[m[1]]=(mac.get(m[2],m[2]),m[3]);continue
        if l.startswith('%LP'):pol=l[3];continue
        if l.startswith('%') or l.startswith('G04'):continue
        m=re.match(r'D(\d+)\*$',l)
        if m:cur=ap[m[1]];continue
        m=re.match(r'G0?([123])\*$',l)
        if m:mode=m[1];continue
        if l=='G36*':reg=[];continue
        if l=='G37*':out[('R',pol,tuple(reg))]+=1;reg=None;continue
        m=re.match(r'(?:G0?([123]))?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+))?(?:J(-?\d+))?D0([123])\*$',l)
        if not m:continue
        if m[1]:mode=m[1]
        nx=int(m[2]) if m[2] else x;ny=int(m[3]) if m[3] else y
        if reg is not None:reg.append((nx,ny,m[6]))
        elif m[6]=='1':out[('L',pol,cur,mode,frozenset([(x,y),(nx,ny)]),m[4],m[5])]+=1
        elif m[6]=='3':out[('F',pol,cur,nx,ny)]+=1
        x,y=nx,ny
    return out
def drl(f):
    T={};c=None;o=collections.Counter()
    for l in open(f):
        l=l.strip();m=re.match(r'T(\d+)C([\d.]+)',l)
        if m:T[m[1]]=m[2];continue
        m=re.match(r'T(\d+)$',l)
        if m:c=T.get(m[1]);continue
        if re.match(r'(G\d+)?X',l):o[(c,l)]+=1
    return o
n=lambda c:sum(c.values())
for s in 'F_Cu.gtl In1_Cu.g1 In2_Cu.g2 In3_Cu.g3 In4_Cu.g4 B_Cu.gbl F_Mask.gts B_Mask.gbs F_Paste.gtp B_Paste.gbp F_Silkscreen.gto B_Silkscreen.gbo PTH.drl NPTH.drl'.split():
    g=drl if s.endswith('drl') else ger
    a=g('gbv15/v15o-'+s);b=g('gbp15/gbp15-in-'+s);d=a-b;e=b-a
    print(s,'board',n(a),'missing',n(d),'added',n(e),[str(k)[:110] for k in list(d)[:2]])
