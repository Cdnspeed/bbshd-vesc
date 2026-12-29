from can import *
sys.path.insert(0,'/tmp/w12');from cu import F as FP,court,at,PADS
def lo(a,x,y):
    A=math.radians(a);dx,dy=x-130,y-100;return dx*math.sin(A)+dy*math.cos(A),dx*math.cos(A)-dy*math.sin(A)
if __name__=='__main__':
    for p,a,al in zip('ABC',th,(163.85,109.35,54.85)):
        print(p)
        for n,f in FP.items():
            q=court(f)
            if n[0] in'QM' :continue
            z=Polygon([lo(a,*c) for c in q.exterior.coords]).bounds if q.area>1 else None
            if z and abs((z[0]+z[2])/2)<19 and z[1]<38 and z[3]>18:print('  ',n,[round(v,1) for v in z])
