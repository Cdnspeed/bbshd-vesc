import sys;sys.path.insert(0,'/tmp/w13');from cu import *
from PIL import Image,ImageDraw
G=.1
class Grid:
    def __init__(s,x0,y0,x1,y1):
        s.x0,s.y0=x0,y0;s.w,s.h=int(round((x1-x0)/G)),int(round((y1-y0)/G));s.obj=[]   # (net,layers,poly,kind)
    def ras(s,poly):
        im=Image.new('1',(s.w,s.h));d=ImageDraw.Draw(im)
        for z in getattr(poly,'geoms',[poly]):
            if z.is_empty or z.geom_type!='Polygon':continue
            d.polygon([((x-s.x0)/G-.5,(y-s.y0)/G-.5) for x,y in z.exterior.coords],fill=1)
            for i in z.interiors:d.polygon([((x-s.x0)/G-.5,(y-s.y0)/G-.5) for x,y in i.coords],fill=0)
        return np.array(im)
    def add(s,net,layers,poly,kind):s.obj.append((net,layers,poly,kind))
    def dist(s,layer,net):
        m=np.zeros((s.h,s.w),bool)
        for n,l,p,k in s.obj:
            if layer in l and (n!=net or k=='npth'):m|=s.ras(p)
        return (edt(~m)*G) if m.any() else np.full(m.shape,99.)
    def prep(s,net,w,clr,vd=.5):
        s.D={l:s.dist(l,net) for l in LY}
        s.ok={l:(s.D[l]>=clr+w/2+.06)&(s.edge>=w/2+.62) for l in LY}
        pm=np.zeros((s.h,s.w),bool)
        for n,l,p,k in s.obj:
            if k in('pad','thpad'):pm|=s.ras(p)
        s.pad=edt(~pm)*G
        vc=np.min([s.D[l] for l in LY],axis=0)
        ph=np.zeros((s.h,s.w),bool)
        for n,l,p,k in s.obj:
            if k=='via':ph|=s.ras(p)
        s.vh=edt(~ph)*G if ph.any() else np.full(pm.shape,99.)
        s.vok=(vc>=clr+vd/2+.06)&(s.pad>=vd/2+.1)&(s.edge>=vd/2+.62)&(s.vh>=.35)
    def cell(s,x,y):return int((y-s.y0)/G),int((x-s.x0)/G)
    def pt(s,i,j):return s.x0+(j+.5)*G,s.y0+(i+.5)*G
