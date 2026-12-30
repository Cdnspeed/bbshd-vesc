import json,csv,math,zipfile,glob,os,shutil,openpyxl
from openpyxl.styles import Font,PatternFill,Alignment
O='/mnt/project-files/BBSHD-Logic-V13-JLCPCB/';S='/root/w/jout13/';shutil.rmtree(S,ignore_errors=True);G=S+'Order files (NOT CLEARED TO ORDER)/';os.makedirs(G)
d=json.load(open('ord13.json'));cen={f['ref']:f for f in json.load(open('cen13.json'))};j=json.load(open('pan2.json'));ox,oy=j['P'][0],j['P'][3]
z=zipfile.ZipFile(G+'BBSHD Logic V13 panel - Gerbers and drills.zip','w',zipfile.ZIP_DEFLATED)
for f in sorted(glob.glob('gbp13/*')):
    if 'map' in f or f.endswith('gbrjob'):continue
    z.write(f,os.path.basename(f).replace('gbp13-in','BBSHD-Logic-V13-panel'))
z.close()
w=csv.writer(open(G+'BBSHD Logic V13 - parts list (BOM).csv','w',newline=''));w.writerow(['Comment','Designator','Footprint','JLCPCB Part #']);w.writerows(d['bom'])
fh=open(G+'BBSHD Logic V13 panel - placement (CPL).csv','w',newline='');w=csv.writer(fh);w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation']);w.writerows(d['cpl']);fh.close()
w=None
# rebuild pad 1 from the CPL alone and compare with the board
r2=lambda x,y,a:(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a)) # ccw, y up
zero={270:lambda p:None}
import ord_d as od
bad=0;dots=[];n=0
for r,x,y,l,rot in d['cpl']:
    f=cen[r];x,y,rot=float(x[:-2]),float(y[:-2]),float(rot);p=f['pads'][0];dl=od.D.get(f['fp'],0)
    X,Y=p[1],p[2]
    if r=='U2':X-=5.65;Y-=2.55
    if r=='J101':Y+=.4775
    # library zero, seen from the part's own side, y up
    if f['bot']:X,Y=X,Y   # flipped footprint: y already mirrored
    else:Y=-Y
    if f['bot']:pass
    lz=r2(X,Y,math.radians(-dl))
    px,py=r2(*lz,math.radians(rot))
    if f['bot']:px=-px
    a=math.radians(f['rot']);bx=f['x']+p[1]*math.cos(a)+p[2]*math.sin(a)-ox;by=oy-(f['y']-p[1]*math.sin(a)+p[2]*math.cos(a))
    e=math.hypot(x+px-bx,y+py-by);n+=1
    if e>.06:bad+=1;print('off',r,round(e,2))
    dots.append((r,l,bx,by,x,y))
    # name of the corner pad 1 has in the library
    if r in('U1','IC101','U101','IC102','U102','Q101','Q102','Q105','U103','U104','D115','D103','D202','D2'):print(r,'JLC zero: pad1 at',[round(v,2) for v in lz])
print('checked',n,'bad',bad)
json.dump(dots,open('dots13.json','w'))
