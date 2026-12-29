import json,csv,math
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
W='/tmp/kc/root/work/jlc/';O='/mnt/project-files/Shrimp-12FET-R12/JLCPCB order files, not cleared/'
pan=json.load(open(W+'panel.json'));X0,Y0,X1,Y1=pan['X'];pads=json.load(open(W+'pads.json'));P={d['ref']:d for d in json.load(open(W+'parts.json'))}
rows=list(csv.reader(open(O+'BBSHD-Power-R12 JLCPCB placement.csv')))[1:]
f,ax=plt.subplots(1,2,figsize=(22,13))
for a,s,t in((ax[0],'F','MOSFET side (JLCPCB "Top")'),(ax[1],'B','Component side (JLCPCB "Bottom"), seen from that side')):
    for r in pan['full']:a.plot([x-X0 for x,y in r],[Y1-y for x,y in r],'k',lw=1)
    for x,y in pan['holes']+pan['tool']:a.add_patch(plt.Circle((x-X0,Y1-y),1 if [x,y] in pan['tool'] else .25,color='k'))
    hand=lambda r:r in('JM','JP') or r[0]=='H' or r in('C26','C29','C207','C208','C209','C210')
    for r,sd,q in pads:
        if sd==s and r not in('TH10','TH20','TH30','TH40'):a.fill(*zip(*q),color='#c98500' if r.startswith(('FB','FT')) else '#9db7d5' if not hand(r) else '#dddddd')
    for ref,x,y,l,R in rows:
        if l[0]!=('T' if s=='F' else 'B'):continue
        x,y=float(x[:-2]),float(y[:-2]);a.text(x,y,ref,fontsize=5.5 if ref[0]!='Q' else 9,ha='center',va='center')
        if ref[0] in'QD' or ref[:2]=='IC':a.plot(*P[ref]['p1'],'o',color='red',ms=4)
    for ref in('JM','JP'):
        if s=='B':a.plot(*P[ref]['p1'],'s',color='grey',ms=4);a.text(P[ref]['x'],P[ref]['y'],ref+' (by hand)',fontsize=7,ha='center',va='center')
    a.set_aspect('equal');a.set_title(t,fontsize=14);a.axis('off')
    if s=='B':a.invert_xaxis()
f.text(.5,.965,'BBSHD power board R12: compare with JLCPCB\'s placement preview. Red dot = MOSFET gate, driver pin 1, or diode cathode (band). Grey = soldered by hand.',fontsize=14,ha='center')
plt.tight_layout(rect=(0,0,1,.95));plt.savefig(O+'Check these in the placement preview.png',dpi=110)
