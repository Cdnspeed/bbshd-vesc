cd /tmp; N=${1:-p13}
timeout 500 chroot /tmp/kc/root /usr/bin/env HOME=/tmp LANG=C.UTF-8 kicad-cli pcb drc --refill-zones --save-board --schematic-parity --severity-all --format json -o /work/drc13.json "/work/$N/VESC Shrimp_AMPLIFIER.kicad_pcb" 2>&1 | grep -v -i "fontconf\|getcwd"|tail -3
python3 -I - <<'P'
import json
from collections import Counter
d=json.load(open('/tmp/kc/root/work/drc13.json'))
for k in('violations','unconnected_items','schematic_parity'):
    c=Counter((v['severity'],v['type']) for v in d[k]);print(k,len(d[k]),dict(c));seen=Counter()
    for v in d[k]:
        seen[v['type']]+=1
        if v['severity']=='error' and seen[v['type']]<=8 or seen[v['type']]<=1:print('  ',v['severity'],v['type'],v['description'][:130],[(i['description'][:60],i['pos']) for i in v['items']][:2])
P
