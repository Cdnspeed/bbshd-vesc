import json,math,numpy as np
from shapely.geometry import Polygon,Point,LineString,box
from shapely import affinity
W='/root/w/'
I=json.load(open('/root/w/iface5.json'))
OUT=Polygon(I['logic_outline'])  # wider
P=json.load(open(W+'parts.json'))
for k in'''J1 J2 INT1 IC103 IC104 IC105 D120 D121 D122 D123 D124 D125 R129 R130 R131 R132 R133 R134 R136 R137 R138 R139 R140 R141 C135 C136 C137 C127 C128 C129 R126 R127 R128 R180 R181 R182 R188 R189 R190 R191 R192 R193'''.split():P.pop(k,None)
ST=I['standoffs']
# wire holes: 25 along lower-left edge
ring=OUT.buffer(-1.55).exterior
T_=math.radians(24.7)
def holes():
    # Luna's pad sites: 7 side pads, 2x6 header, 4 pin hall header, 2 USB
    s7=[(82.2,107.4),(83.0,109.8),(83.8,112.2),(84.6,114.6),(85.5,117.0),(86.3,119.4),(87.2,121.8)]
    d=(-math.cos(T_),-math.sin(T_));n=(d[1],-d[0]);c0=(106.4,71.42)
    hd=[(c0[0]+d[0]*2.5*(i-2.5)+n[0]*1.25*s,c0[1]+d[1]*2.5*(i-2.5)+n[1]*1.25*s) for s in(-1,1) for i in range(6)]
    hall=[(115.0,80.3),(112.55,81.15),(110.1,82.0),(107.65,82.85)]
    return [Point(p) for p in s7+hd+hall+[(93.9,66.2),(95.6,64.4)]]
if __name__=='__main__':
    h=holes();print(len(h),[(round(p.x,1),round(p.y,1)) for p in h])

    print([round(OUT.exterior.distance(p),2) for p in h if OUT.contains(p)],[round(min(p.distance(Point(v)) for v in ST.values()),1) for p in h])
