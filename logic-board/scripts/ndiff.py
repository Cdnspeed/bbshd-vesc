import xml.etree.ElementTree as E
def N(f):return {(q.get('ref'),q.get('pin')):n.get('name') for n in E.parse(f).getroot().iter('net') for q in n.iter('node')}
a,b=N('pk9n.xml'),N('pk10n.xml')
for k in sorted(set(a)|set(b)):
    if a.get(k)!=b.get(k):print(k,a.get(k),'->',b.get(k))
