import json,openpyxl,os,shutil
from openpyxl.styles import Font,PatternFill,Alignment
exec(open('pk14.py').read().split('# rebuild pad 1')[0])
pr={l.split('\t')[0]:l.rstrip('\n').split('\t')[5] for l in open('jall.tsv') if l.count('\t')>=5}
wb=openpyxl.Workbook();ws=wb.active;ws.title='Parts at JLCPCB'
ws.append(['BBSHD logic board V13: where each part comes from at JLCPCB']);ws.append(['Stock and price from JLCPCB\'s parts data of 22 Dec 2026, first price step, USD. Recheck when uploading.'])
ws.append(['Group','JLCPCB class','Reference','Per board','Part in our list','JLCPCB number','Part at JLCPCB','Stock','Price','Note']);tot=0
note={'EJ2832AA2':'Bluetooth module, not in JLCPCB\'s library. Order through JLCPCB Global Sourcing, or buy at DigiKey (865-EJ2832AA2CT-ND) and send it in','SRR1050A-680Y':'Only 10 in stock. If they run out: Global Sourcing, or DigiKey SRR1050A-680YCT-ND. No other coil: the voltage limit matters',
'STM32F405RGT6':'Missing from the 22 Dec data, so JLCPCB stock is unknown; LCSC showed 1,687 on 29 Dec. The same chip on a reel is C2054141 (110 in stock)','LM5164DDAR':'Must be the LM5164, not the LM5163','AO3407A':'Only the one made by AOS (C15155)','TNPW080566K5BEEA':'Do not swap for a smaller resistor','AP2553W6-7':'Not the AP2553A or AP2552','VSSAF510-M3/H':'Do not swap for a lower voltage diode'}
rows=[];CL={l.split('\t')[0]:l.split('\t')[1] for l in open('jcls.tsv')}
for k,refs,c,mpn,st,sw,src in d['tab']:
    g='2 Swap, please check' if sw else '1 Same part, in stock'
    if k in('EJ2832AA2','SRR1050A-680Y','STM32F405RGT6'):g='3 Needs attention'
    p=float(pr[c]) if pr.get(c) else (5.27 if k=='STM32F405RGT6' else None)
    if p:tot+=p*len(refs)
    rows.append([g,CL.get(c,'Extended'),', '.join(refs),len(refs),k,c or '(none)',mpn,st if st is not None else 'see note',p,sw or note.get(k,'')])
rows+=[['4 Solder by hand','','JM1',1,'MTMM-110-09-L-D-350','','',None,None,'Samtec header, not in the assembly files. Confirm the fit with Samtec first'],['4 Solder by hand','','P7',1,'2.54 mm pin header, 4 + 3 pins','','',None,None,'Optional, not in the assembly files. Fit it on the power board side: 2.6 mm free above it. Or leave the holes empty and push pins in before stacking'],['4 Solder by hand','','JP1',1,'MTMM-103-09-L-D-350','','',None,None,'Samtec header, not in the assembly files. Confirm the fit with Samtec first'],['4 Solder by hand','','Wire holes',None,'Cable wires','','',None,None,''],
['5 Leave empty','','R107, R156, R158, R162, SJ1 to SJ7',None,'','','',None,None,'Unfitted places, and solder jumpers']]
rows.sort(key=lambda r:r[0]!='3 Needs attention' and int(r[0][0]) or 0)
for r in rows:ws.append(r)
col={'1':'E8F5E9','2':'FFF3CD','3':'F8D7DA','4':'E3F2FD','5':'EEEEEE'}
for r in ws.iter_rows(min_row=4):
    for c in r:c.fill=PatternFill('solid',fgColor=col[r[0].value[0]]);c.alignment=Alignment(wrap_text=True,vertical='top')
for c in ws[3]:c.font=Font(bold=True)
ws['A1'].font=Font(bold=True,size=14)
for l,wd in zip('ABCDEFGHIJ',(24,13,34,9,26,14,26,11,9,70)):ws.column_dimensions[l].width=wd
ws.freeze_panes='A4';wb.save(S+'Parts at JLCPCB.xlsx')
import collections;print(collections.Counter(r[0] for r in rows),sum(r[3] or 0 for r in rows if r[0][0] in'2'),'priced',round(tot,2))
open(S+'READ FIRST.txt','w').write('''BBSHD logic board V13, files for JLCPCB
NOT CLEARED TO ORDER. Still open: the owner's review, a bench test, firmware for this board, the Samtec header fit.

The panel only adds two 5 mm rails, six break-off tabs, alignment marks and tooling holes.
Compared with V13's own output: no copper, mask, paste, silkscreen or drill is missing or moved.

Board options: 6 layers, 1.6 mm, panel 94.9 x 88.7 mm, "panel by customer", 1 design. Smallest hole 0.25 mm in a 0.45 mm pad, smallest track 0.15 mm.
Outer copper 1 oz, ENIG finish suggested (fine pads on both sides).
Assembly: Standard (not Economic), both sides, rails and marks supplied by us, minimum 2 boards.
Rails: at least 5 mm, marks 1 mm with 2 mm mask opening, centres 3.85 mm from the edge, on both sides. One mark is offset so the panel can't go in turned around.

Upload: the Gerber zip, then the BOM and CPL files. All positions count from the panel's lower left corner.

Rotations: calculated from the board, using published correction tables for JLCPCB's part library. The library drawings themselves could not be opened here, so CHECK PIN 1 IN JLCPCB'S PREVIEW, and ask for "confirm parts placement", for:
- Bottom (motor side): U1, U2, U101, U102, IC101, D2, D3, D202, J101, SW101 and every other diode
- SOT-23 and SOT-323 style parts, where the tables disagree or the package is not listed: Q101 to Q105, U103, U104
- U2 has no JLCPCB drawing: send them the module's pin 1 position from the board's silkscreen
- D115 and D203: our footprint is drawn upright, so 90 degrees was added

- D2 is a different red LED than on V12: check its polarity mark too

Programming header P7 (2.54 mm holes, labels printed on both sides):
3V3 and GND: shared. DIO, CLK, RST: main processor (SWDIO, SWCLK, reset). BD, BC: Bluetooth module (SWDIO, SWCLK).
3V3 is the board's own 3.3 V: connect it to the programmer's voltage sense or supply pin as the programmer requires, never 5 V.
A fitted 2.54 mm header (8.5 mm above the board) goes on the power board side and leaves about 2.6 mm to the capacitors on the power board. Take the jumper wires off before stacking.

Parts fee: 58 part types, 30 of them Extended (V12: 62 and 55). Upload the new parts list to see the new fee before deciding anything.

Parts not in the assembly files: JM1 and JP1 (Samtec headers, by hand), P7 (programming header, by hand), wires, and the places left empty (R107, R156, R158, R162).
Do not accept a replacement JLCPCB offers for U101, Q101, L101, U104, D202, R125 or U2 without checking.
''')
os.makedirs(S+'Panel KiCad');shutil.copy('gbp13-in.kicad_pcb',S+'Panel KiCad/BBSHD Logic V13 panel.kicad_pcb');shutil.copy('jp13/BBSHD Logic V13 panel.kicad_pro',S+'Panel KiCad/')
os.makedirs(S+'scripts')
for f in('pan2.py','pan3_13.py','cen13.py','ord14.py','pk14.py','pk2_14.py','gb13.sh'):shutil.copy(f,S+'scripts/')
shutil.copy('pnl13_bottom.png',S+'Panel, motor side.png');shutil.copy('pnl13_top.png',S+'Panel, power board side.png')
shutil.copytree(S,O,dirs_exist_ok=True)
