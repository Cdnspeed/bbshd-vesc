s=open('/tmp/tolt/draw.py').read()
i=s.index("for n,v in cans.items():");j=s.index("lab(a,'Large capacitors")
s=s[:i]+"""TH=pickle.load(open('/tmp/tolt/th.pkl','rb'))[1]
for n,b_ in TH.items():
    c=d['capacitors'][n]['center'];dr(a,Point(c).buffer(6.25),'#a9c4e6','#4a6f9f',6,al=.95)
    p,q=map(np.array,b_[1:3]);k=(p-q)/np.hypot(*(p-q))
    for h,sg in((p,1),(q,-1)):
        e_=np.array(c)+2.5*sg*k;a.plot(*zip(M(*e_),M(*h)),color='#333',lw=2,zorder=8)
        dr(a,Point(h).buffer(.8),'#f1c232','#333',9)
"""+s[j:]
s=s.replace("'Large capacitors become surface-mount\\n(dotted red: where they are in R11)',(cans['C29'][0],cans['C29'][1])","'Large capacitors stay where they are in R11.\\nTheir leads bend outward to new holes',d['capacitors']['C29']['center']")
open('/tmp/tolt/draw.py','w').write(s)
