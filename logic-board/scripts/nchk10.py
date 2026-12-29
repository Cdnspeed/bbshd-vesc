import re,xml.etree.ElementTree as T,json,collections,sys
def nets(f):
    o={}
    for n in T.parse(f).getroot().find('nets'):
        for k in n:o[k.get('ref'),k.get('pin')]=n.get('name').lstrip('/')
    return o
a=nets('pk9n.xml')
R=json.load(open('g1001.json'));b={(p['r'],p['n']):p['net'].lstrip('/') for p in R['pads'] if p['n']}
f=lambda s:(s or '').replace('{slash}','/')
J={'JM':'JM1','JP':'JP1'};b={(J.get(k[0],k[0]),k[1]):v for k,v in b.items()}
d=[(k,a.get(k),b.get(k)) for k in sorted(set(a)|set(b)) if f(a.get(k))!=f(b.get(k)) and not (f(a.get(k)).startswith('unconn') and k[0][:3]=='R10') and not k[0].startswith('#')]
print('diffs',len(d));print(d[:40])
