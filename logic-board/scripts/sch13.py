src=open('/root/w/sch12.py').read().split('L=g(S,')[0]
src=src.replace("pk11/BBSHD Logic V10.kicad_sch","pk12/BBSHD Logic V11.kicad_sch").replace("=='BBSHD Logic V10'","=='BBSHD Logic V11'").replace("Q('BBSHD Logic V11')","Q('BBSHD Logic V12')").replace('ids11','ids12')
exec(src)
D='/root/w/pk13/';FL='Idividual Parts Footprints, Symbols, 3D CAD/';NEW='EJ2832AA2';OLD='EYSGJNZWY'
NAMES={'1':'GND','2':'P0.00_XL1','3':'P0.01_XL2','4':'P0.28_AIN4','5':'VCC_NRF','6':'DEC4','7':'NFC1_P0.09','8':'NFC2_P0.10','10':'P0.18','11':'P0.20','13':'OUT_ANT','14':'OUT_MOD','16':'SWDIO','17':'SWDCLK','18':'P0.21_RESET','19':'P0.08','21':'P0.06','22':'P0.07','23':'P0.05_AIN3','24':'DCC','25':'P0.04_AIN2','26':'P0.03_AIN1','27':'P0.02_AIN0'}
L=g(S,'lib_symbols')[0];u=next(x for x in g(L,'symbol') if x[1]==OLD+':'+OLD)
def rl(e):
    for i,x in enumerate(e):
        if isinstance(x,list):rl(x)
        elif isinstance(x,Q):e[i]=Q(x.replace(OLD,NEW))
rl(u);n=0
for z in g(u,'symbol'):
    for p in g(z,'pin'):
        k=g(p,'number')[0][1]
        if k in NAMES:g(p,'name')[0][1]=Q(NAMES[k]);n+=1
        if k in('6','24'):p[1]='passive'
        if k=='10':p[1]='bidirectional'
assert n==23
F={'Value':'RF TXRX MOD BT TH SMD NRF52832-KAGA_EJ2832AA2','Datasheet':'https://www.kagafei.com/jp/products/wireless-modules/bluetooth/File/__icsFiles/afieldfile/2025/12/09/EJ2832AA1_AA2_DataSheet_V1_1_20240326E.pdf','Description':'Bluetooth low energy module, nRF52832, 28 pads','Manufacturer':'KAGA FEI','Mfg Part #':NEW,'Link':'https://www.digikey.com/en/products/detail/ramxeed/EJ2832AA2/21676145','Footprint':LIB+NEW}
for k,v in F.items():setp(u,k,v)
lib=copy.deepcopy(u);lib[1]=Q(NEW)
open(D+FL+NEW+'.kicad_sym','w').write(ser(['kicad_symbol_lib',['version','20241209'],['generator',Q('kicad_symbol_editor')],lib])+'\n')
t=open(D+'sym-lib-table').read()
if NEW not in t:
    l=[x for x in t.split('\n') if '"AP2553W6"' in x][0];open(D+'sym-lib-table','w').write(t.replace(l,l+'\n'+l.replace('AP2553W6',NEW)))
s=sy['U2'];g(s,'lib_id')[0][1]=Q(NEW+':'+NEW)
for k,v in F.items():setp(s,k,v)
for k in('Manufacturer_Part_Number',):setp(s,k,'')
# pad 6 leaves 3.3 V
k=0
for w in list(g(S,'wire')):
    q=sorted((round(float(v[1]),2),round(float(v[2]),2)) for v in g(w,'pts')[0][1:])
    if q in([(87.63,132.08),(93.98,132.08)],[(93.98,129.54),(93.98,132.08)]):S.remove(w);k+=1
assert k==2
for j in list(g(S,'junction')):
    if g(j,'at')[0][1:3]==['93.98','129.54']:S.remove(j)
e=copy.deepcopy(g(S,'no_connect')[0]);g(e,'at')[0][1:]=['87.63','132.08'];g(e,'uuid')[0][1]=U();A.append(e)
text('V12: U2 is the EJ2832AA2 (nRF52832). It replaces the discontinued EYSGJNZWY.\\nPad 6 is its 1.3 V regulator (DEC4): leave it open, as in the KAGA datasheet. NEVER connect it to 3.3 V.\\nDo not fit an EYSGJNZWY here: its pad 6 needs 3.3 V.\\nFirmware: VESC Tool file nrf52832_vesc_ble_rx6_tx7_led8.bin, first load through P8.',133.35,139.7)
i=[k for k,e in enumerate(S) if isinstance(e,list) and e[0]=='sheet_instances'][0];S[i:i]=A
open(D+'BBSHD Logic V12.kicad_sch','w').write(ser(S)+'\n');json.dump(ID,open('/root/w/ids13.json','w'));print(len(A))
