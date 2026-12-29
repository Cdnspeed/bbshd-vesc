import math
FA=19.5;C0=(130.,100.)
def rot(x,y,a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a));return x*c+y*s,-x*s+y*c
def f2k(x,y):u,v=rot(x-C0[0],y-C0[1],FA);return C0[0]+u,C0[1]+v
def k2f(x,y):u,v=rot(x-C0[0],y-C0[1],-FA);return C0[0]+u,C0[1]+v
