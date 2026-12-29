# phase-frame geometry: t = tangential (positive toward larger angle), y = radial
import sys;sys.path.insert(0,'/tmp/w13');from geo import *
import numpy as np,copy,uuid,pickle,json
R9='/mnt/project-files/Shrimp-18FET-R9/VESC Shrimp_AMPLIFIER_18FET/VESC Shrimp_AMPLIFIER.kicad_'
PC=[76.463,20.068,-37.028];PCO=[73.85,19.35,-35.15];PER=54.5;PH='ABC'
def W(a,t,y):  # phase frame -> KiCad
    a=math.radians(a);return 130-y*math.sin(a)-t*math.cos(a),100-y*math.cos(a)+t*math.sin(a)
def POL(a,r):return W(a,0,r)
def poly(a,pts):return Polygon([W(a,*p) for p in pts])
def rec(a,t0,t1,y0,y1):return poly(a,[(t0,y0),(t1,y0),(t1,y1),(t0,y1)])
YI,YO=28.3,39.2;PI_,PO=7.5,10.3
CANY=math.sqrt(44.4**2-6.45**2);SCR=35.6
