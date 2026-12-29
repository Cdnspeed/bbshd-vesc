import gr;from gr import *
SPEC1,R1,PRE_,ESC_=pickle.load(open('/tmp/w13/r1.pkl','rb'))
from smooth import smooth
FIX=[(v[0],LY,Point(v[1:]).buffer(.25)) for v in PRE]+[(n,[LY[5]],LineString(e).buffer(.085)) for n,e in ESC.items()]+[(n,l or LY,p) for n,l,p in gr.bus.copper()]
R1=smooth(R1,SPEC1,FIX)
R1={n:(S+(segs(n) if n in BUS else []),V+([v for v in dict.fromkeys(BUS[n]['vias'])] if n in BUS else [])) for n,(S,V) in R1.items()}
FIX=FIX[:0]+[f for f in FIX if not(f[1]==['In3.Cu'])]
from bus import SW
STR={}  # net -> (return net, polygon on In3)
for j,p in enumerate(PH):
    for a,ret in(('GH_','SH_'+p),('GL_','GND')):
        S,V=R1[a+p];q=unary_union([LineString([x[1],x[2]]).buffer(SW/2) for x in S if x[0]=='In2.Cu']);STR[a+p]=(ret,q)
EXT=[(n,[LY[5]],LineString(e).buffer(.085)) for n,e in ESC.items()]
for n,(S,V) in R1.items():
    for l in LY:
        u=[LineString([x[1],x[2]]).buffer(x[3]/2) for x in S if x[0]==l]
        if u:EXT.append((n.split('#')[0],[l],unary_union(u)))
    for v in V:EXT.append((n.split('#')[0],LY,Point(v).buffer(.25)))
allv=unary_union([Point(v).buffer(.25) for n,(S,V) in R1.items() for v in V]+[Point(v[1:]).buffer(.25) for v in PRE])
STC={}
for k,(ret,q) in STR.items():
    own=unary_union([Point(v).buffer(.25+.22) for v in unary_union([]).geoms] if 0 else [Point(v).buffer(.47) for n,(S,V) in R1.items() for v in V if n.split('#')[0]!=ret]+[Point(v[1:]).buffer(.47) for v in PRE if v[0]!=ret]+[x[4].buffer(.25) for x in PADS if x[5] and x[2]!=ret])
    q=q.difference(own).buffer(-.12).buffer(.12);ps=sorted(getattr(q,'geoms',[q]),key=lambda z:-z.area);STC[k]=[z for z in ps if z.area>.4];print(k,'strip pieces',[round(z.area,1) for z in ps][:8]);EXT.append((ret,['In3.Cu'],unary_union(STC[k])))
if __name__=='__main__':
    gr.SPEC=S2=[]
    def cells(poly_,l):
        m=ras(poly_.buffer(-.1));ii=np.argwhere(m);return [(LY.index(l),int(a),int(b)) for a,b in ii]
    pn=lambda r,net:next(x[1] for x in PADS if x[0]==r and x[2]==net)
    gr.SPEC=S2
    def sp2(*a,**k):gr.sp(*a,**k)
    for j,p in enumerate(PH):
        gsr,gsc=(('R185','R186','R187')[j],('C141','C142','C143')[j]);glr,glc=(('R183','R118','R184')[j],('C144','C145','C146')[j]);sh='SH_'+p;ls='LS_'+p
        S_,V_=R1[sh];T=[[(l,*cell(*v)) for v in V_ for l in(0,2,3,4,5)]]+[cells(z,I3) for z in STC['GH_'+p]]
        T+=[P(HSQ[j][-1],'S',k) for k in(0,)]
        sp2(sh,.4,T,{B_:1.3,I3:1.2,F_:2,I4:2},vc=2)
        g0=min([v for v in PRE if v[0]=='GND'],key=lambda v:math.dist(v[1:],W(PCO[j],-3.75,32.75)));c=cell(*g0[1:])
        ev=[v for v in PRE if v[0]=='GND' and math.dist(v[1:],next(x[4] for x in PADS if x[0]==IC[j] and x[1]=='9').centroid.coords[0])<1.2]
        ec=np.mean([v[1:] for v in ev],axis=0);ob4=unary_union([e[2] for e in EXT if LY[4] in e[1] and e[0]!='GND']+[x[4] for x in PADS if LY[4] in x[3] and x[2]!='GND'])
        pl=Point(ec).buffer(4.5).difference(ob4.buffer(.5)).intersection(OUTL.buffer(-1.2));pl=max(getattr(pl,'geoms',[pl]),key=lambda z:z.area)
        sp2('GND',.4,[cells(pl,LY[4])]+[cells(z,I3) for z in STC['GL_'+p]]+[[(l,*c) for l in(0,2,3,4,5)]],{B_:1.3,I3:1.2,I4:1.5},vc=2);S2[-1]['tag']='GL_'+p
    names=[]
    dump('/tmp/w13/p2',S2,EXT)
    # unique names for the three ground returns
    for s in S2:
        if s['net']=='GND':s['net']='GND#'+s['tag'];s['real']='GND'
    LOC={k:R1[k] for k in R1 if k[:3]=='SH_'};R2=run('/tmp/w13/p2',S2,60)
    R2=smooth(R2,S2,EXT+FIX)
    for n,(S,V) in R2.items():print(n,'len %.0f'%sum(math.dist(a[1],a[2]) for a in S),'vias',len(V),{l:round(sum(math.dist(a[1],a[2]) for a in S if a[0]==l)) for l in LY if any(a[0]==l for a in S)})
    pickle.dump((R1,R2,STC,PRE,ESC),open('/tmp/w13/r2.pkl','wb'))
