S="/mnt/project-files/Shrimp-12FET-R12/VESC Shrimp_AMPLIFIER_12FET"; W=/tmp/kc/root/work/p12
rm -rf $W; cp -r "$S" $W; cd /tmp
timeout 280 chroot /tmp/kc/root /usr/bin/env HOME=/tmp LANG=C.UTF-8 kicad-cli pcb drc --refill-zones --save-board --schematic-parity --severity-all --format json -o /work/drc12.json "/work/p12/VESC Shrimp_AMPLIFIER.kicad_pcb" 2>&1 | tail -5
timeout 100 chroot /tmp/kc/root /usr/bin/env HOME=/tmp LANG=C.UTF-8 kicad-cli sch erc --severity-all --format json -o /work/erc12.json "/work/p12/VESC Shrimp_AMPLIFIER.kicad_sch" 2>&1 | tail -3
python3 -I - <<'P'
import json
from collections import Counter
d=json.load(open('/tmp/kc/root/work/drc12.json'))
for k in('violations','unconnected_items','schematic_parity'):
    c=Counter((v['severity'],v['type']) for v in d[k]);print(k,len(d[k]),dict(c))
    seen=Counter()
    for v in d[k]:
        seen[v['type']]+=1
        if seen[v['type']]<=(3 if v['severity']=='error' else 1):print('  ',v['severity'],v['type'],v['description'][:130],[ (i['description'][:60],i['pos']) for i in v['items']][:2])
e=json.load(open('/tmp/kc/root/work/erc12.json'));vs=[v for s in e['sheets'] for v in s['violations']];print('ERC',Counter((v['severity'],v['type']) for v in vs))
P
