import json,sys
f,x,y,nx,ny=sys.argv[1],*map(float,sys.argv[2:]);R=json.load(open(f))
n=0
for v in R['vias']:
    if abs(v[1]-x)<.02 and abs(v[2]-y)<.02:
        ox,oy=v[1],v[2];v[1]+=nx;v[2]+=ny;n+=1
        for t in R['tracks']:
            for q in t[3:5]:
                if abs(q[0]-ox)<1e-3 and abs(q[1]-oy)<1e-3:q[0]+=nx;q[1]+=ny
print('nudged',n);json.dump(R,open(f,'w'))
