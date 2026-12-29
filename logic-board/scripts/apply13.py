import re
s=open('/w/apply12.py').read()
s=s.replace("/w/n1102/p.kicad_pcb","/w/n1203/p.kicad_pcb").replace('pk12','pk13').replace('/w/pl1102.json','/w/pl1203.json')
a=s.index("# library footprint for the limiter");e=s.index("V={");e2=s.index("for r,v in V.items()")
s=s[:a]+'''
q=pcbnew.FootprintLoad(LP,'EYSGJNZWY');q.SetFPID(pcbnew.LIB_ID(LB,'EJ2832AA2'));q.SetValue('EJ2832AA2')
pcbnew.FootprintSave(LP,q)
u=F('U2');u.SetFPID(pcbnew.LIB_ID(LB,'EJ2832AA2'))
V={'U2':('RF TXRX MOD BT TH SMD NRF52832-KAGA_EJ2832AA2','EJ2832AA2','KAGA FEI','28-SMD Module')}
'''+s[e2:]
open('/w/apply13x.py','w').write(s)
exec(compile(s,'apply13x','exec'))
