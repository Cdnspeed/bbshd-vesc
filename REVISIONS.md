# BBSHD VESC controller: revision log

Last updated 30 December 2026, 05:08 UTC.

## Use these

| Board | Revision | Folder | State |
|---|---|---|---|
| Power board | **R14** | power-board/ | **Not cleared to order.** Order files are in two sets: "power-board/JLCPCB order files, not cleared", and "power-board/order-files (NOT CLEARED TO ORDER)". Use one set, not both. MOSFET footprint checked. Before paying, confirm the insulation thickness between layers with the board maker and check the capacitor fit. |
| Logic board | **V15** | logic-board/ | **Not cleared to order.** Its supplies, sensor inputs and KEY circuit passed in simulation on earlier revisions with the same values. It still needs the owner's review, a firmware setup for this board and a bench test. Order files and the parts list are for JLCPCB only, in "logic-board/JLCPCB order files, not cleared". |

R14 and V15 go together. **Neither board has been built or tested.** Results so far come from KiCad checks and simulation.

Do not order anything from "older-revisions/".

## Which revisions go together

| Power board | Logic board | Notes |
|---|---|---|
| R14 | V15 | Current pair |
| R13 | V15 or V14 | Fits, but R13's capacitors C144 and C146 are in the way of the phase wires. R14 replaces it |
| R12 | V14 | Replaced pair. R12, R13 and R14 share the same connectors and screws, and so do V14 and V15 |
| R12 | V13 | Also fits. No known fault that makes it unsafe, but later revisions replace it |
| R12 | V12 | Also fits. No known fault that makes it unsafe, but its programming pads don't match the standard Tag-Connect cable |
| R12 | V11 | Also fits. No known fault that makes it unsafe, but its Bluetooth module is discontinued |
| R12 | V10 | Also fits. No known fault that makes it unsafe, but later revisions replace it |
| R12 | V9 | Also fits. No known fault that makes it unsafe, but later revisions replace it |
| R12 | V8 | **Do not build V8.** Same shape and connectors as the later ones, but its KEY circuit has faults |
| R12 | V7 | Also fits, but V7's phase wire slots are too shallow for 8 AWG |
| R11 | V7 | Replaced pair. Same connectors and screws as R12, with 100 V MOSFETs |
| R10 | V4 to V7 | Same connectors and screws as R11, but no spike-damping parts |
| R9 | V2 | V2 was placement only |
| R7, R8 | V1 | V1 was placement only |
| R6 | none | Its logic board was never finished |
| R1, R2 | Original Shrimp logic board | Never routed |

V3 was a placement for the R10 study and was never routed.

## Branches

Branches are side experiments. They do not replace the current pair, and their names keep the revision they split from.

| Branch | Split from | Date (UTC) | What is different | Why | State |
|---|---|---|---|---|---|
| R11-TOLT | R11 | 29 Dec 04:20, copper done 05:08 | 12 Infineon IPTC020N13NM6 MOSFETs (135 V) instead of 18 IRF7769L1 (100 V). | More voltage margin and less MOSFET heat. | **Became R12** on 29 Dec 05:26, by the owner's decision. Kept in older-revisions/. |

No branch is open now.

## Power board

Times are UTC.

| Rev | Date | What changed | Why | State |
|---|---|---|---|---|
| **R14** | 30 Dec 05:03 | Six gate parts (C144, C145, C146, R118, R183 and R184) moved on the component side. Same parts, connections, outline, connectors and wire pads as R13. The order files were made again, so don't mix them with R12's or R13's. KiCad shows 0 errors and 0 unconnected. | On R13, C146 sat under phase C's bare wire and C144 under phase A's wire route. | **Current**, not cleared to order |
| R13 | 30 Dec 04:21 | The twelve 0402 gate parts on the MOSFET side moved to the component side, close to the MOSFET gates, and are larger: C141 to C146 are 0805, and R118 and R183 to R187 are 0603. The outline, connectors, screws, wire pads and all other parts are the same as R12. KiCad shows 0 errors and 0 unconnected. | The owner solders only the 12 MOSFETs on that side. JLCPCB places the small parts, and both new types are Basic. | **Do not build.** Replaced by R14 |
| R12 | 29 Dec 05:32, order notes 14:34, parts list 17:30 | 12 Infineon IPTC020N13NM6 MOSFETs (135 V) instead of 18 IRF7769L1 (100 V). Gate resistors now 33 ohm on and 10 ohm off. Large capacitors stay in place with leads bent 4 to 5 mm outward. Phase pads 3.8 mm further out. Compared with R11-TOLT, only the MOSFET silkscreen moved. Later the gate corner and pads were checked against Infineon's pin table and three published footprints, with no board change. The outer pad ends are 0.87 mm shorter than Infineon's on purpose, because of the board edge. Parts list updated 29 Dec 17:30 with direct swaps the owner approved, with no board or order file change: Rubycon 100ZLJ220M12.5X25 is now the main large capacitor and Chemi-Con the alternate. There is one upload file per supplier. | More voltage margin (simulated spikes of 101 to 108 V on 135 V parts) and less MOSFET heat (about 134 W against 163 W at 150 A). Battery copper loses about 2 W more than R11 at 100 A. MOSFET leads sit 1.3 mm from the board edge; the owner agreed to ease the 2 mm rule for this layout. | Replaced by R13 |
| R11 | 29 Dec 03:50, capacitor change 04:46 | Added a 1.5 ohm resistor and 4.7 nF capacitor per phase (R201 to R203, C211 to C213). Nothing else moved. Then the six large capacitors changed from Rubycon 220 uF to Chemi-Con EKYC101ELL331MK25S (330 uF, 100 V), same holes, with the Rubycon kept as the alternate. The fab zip did not change. | The simulated bench test showed spikes of about 98 to 108 V on 100 V MOSFETs. These parts help the lower MOSFETs only. The owner approved the capacitor change. | Replaced by R12 |
| R10 | 29 Dec 02:43, value fix 03:26 | Rebuilt to Luna's placement. Gate drivers moved onto this board, grouped by the signal connector. One 20-pin and one 6-pin connector. Battery input moved to Luna's end. R180, R181 and R182 later corrected from 10k to 2k. Order files turned 61 degrees to fit 99.2 x 99.2 mm. | The owner: copy Luna's placement, use the Shrimp's circuit, keep it easy to manufacture. The wrong resistors could have damaged the processor. | Replaced by R11 |
| R10 study | 29 Dec 01:01 | Idea with one gate driver beside each phase. | Dropped: small parts too tightly packed to manufacture easily. | Study only |
| R9 | 29 Dec 00:00 | Capacitors out another 1 mm, battery input to the bottom left, copper redone. | The owner's request, to make room for the logic board. | Replaced |
| R8 | 28 Dec 23:23 | R7 with 20 mm tall capacitors (150 uF). | A lower option for the height limit. Not needed once 27 mm was accepted. | Option, not used |
| R7 | 28 Dec 23:21 | Screw terminals removed, wires solder on. New capacitors. | The owner's request. | Replaced |
| R6 | 28 Dec 22:48 | First board with copper. One connector per phase plus a supply connector. Capacitors out 1 mm. | First full layout, with current and heat estimates. | Replaced |
| R5 study | 28 Dec 22:12 | All three phases share one identical pattern. Standoff and connector positions mapped. | The owner's request. | Study only |
| R4 study | 28 Dec 22:00 | MOSFETs and capacitors packed tighter, 2 mm to the edge and between phases. | The owner's spacing rules. | Study only |
| R3 study | 28 Dec 21:44 | Capacitors moved right beside the MOSFETs. | Shorter path from capacitor to MOSFET. | Study only |
| R2 | 28 Dec 21:35 | Six capacitors, new outline from the BBSHD CAD. | Match Luna's six. | Never routed |
| R1 | 28 Dec 21:25 | Shrimp power board with 18 MOSFETs instead of 12. | Match Luna's MOSFET count. | Never routed |

R1 here is the first revision made in this project. It is not the older "BBSHD-R1" folder.

## Logic board

| Rev | Date (UTC) | What changed | Why | State |
|---|---|---|---|---|
| **V15** | 30 Dec 04:33 | Larger parts on the motor side: no 0402 part is left to solder by hand, 9 are 0603 and the other small ones are 0805. The chips keep their footprints, and IC101, D113 and R135 moved 0.75 mm. The order files now include a motor side paste stencil and soldering steps. Circuit values, outline, connectors and screws are the same as V14, so the simulations were not run again. KiCad shows 0 errors and 0 unconnected. | The owner solders the motor side at home with hot air and a hot plate. JLCPCB still places the 112 parts on the power board side, none of them Extended. | **Current**, not cleared to order |
| V14 | 30 Dec 04:00 | More parts changed to types JLCPCB doesn't charge extra for, and some circuits changed to suit them. If JLCPCB solders only the power board side, none of its parts are Extended, and 56 parts per board are soldered by hand. The surge protectors are rated 200 W instead of 400 W, the 12 V supply now runs at about 12.4 V (simulated), and two capacitors near the 84 V coil are a less heat-tolerant type. The changed circuits passed simulation. Shape, connectors, screws and wire holes are the same as V13. | To bring JLCPCB's Extended part fee as close to zero as the circuit allows. | Replaced by V15 |
| V13 | 30 Dec 03:36 | One regular 2.54 mm programming header (P7) replaces the two sets of programming pads, P7 and P8. The CAN chip and many small parts are now JLCPCB Basic parts. R166 is 1k, R167 3.3k, R202 12k and D103 12 V. D109, D119 and D201 are BAV21W, and the KEY circuit passed simulation again with them. About 30 connections were rerouted. Shape, connectors, screws, wire holes, jumpers and all other part positions are the same as V12. | The old pads didn't match the standard cable. Extended part types at JLCPCB drop from 55 to 30, which lowers its fee. | Replaced by V14 |
| V12 | 29 Dec 21:05 | V11 with a new Bluetooth module, the KAGA FEI EJ2832AA2 (U2), in place of the EYSGJNZWY. Pad 6 is now unconnected, as in the maker's datasheet. All 28 pads were checked against its drawing. Everything else is the same as V11, including shape, connectors, screws, wire holes and jumpers. | The old module is discontinued. **The two modules can't be swapped:** the new one doesn't fit V11 and the old one doesn't fit V12. | Replaced by V13 |
| V11 | 29 Dec 19:45 | A jumper (SJ7) puts battery voltage or 5 V on the display wire. A second jumper (SJ6) bypasses KEY, so the controller is always on. The 12 V converter is LM5164DDAR again (1 A), and U104 limits the display's 5 V to about 1.2 to 1.3 A. D202, D203, C206, C207, R212 and R213 support and protect that limiter. Shape, connectors, screws and wire holes did not move. | The owner wants the choice of battery voltage or 5 V, a way to bypass KEY, and enough supply for a 1 A display. | Replaced by V12 |
| V10 | 29 Dec 17:52 | 10 ohm resistors on the six current sensing inputs (R205 to R210), 1 nF on each hall signal (C202 to C204), and speed sensor resistor R167 from 2k to 3.6k. New 5 V converter (U103, SCT2330TVBR) with a new coil (L102). D101 and D102 removed. The 12 V converter chip is now bought as LM5163DDAR and its coil L101 as Bourns SRR1050A-680Y, on the same pads. Parts list uses the direct swaps, with a Mouser file for R125. The KEY circuit and jumpers are the same as V9. Shape, connectors, screws and wire holes did not move. Notes added to the schematic at 17:57, with no board change. | Cleaner current, hall and speed sensor signals. The old 5 V converter (RT8259) is discontinued. Cheaper, easier parts. The $0.10 coil first suggested for L101 is only rated for 30 V and would see over 70 V, so don't use it. | Replaced by V11 |
| V9 | 29 Dec 15:42 | New KEY jumpers, a clamp diode (D201) on the processor pin, and a different KEY transistor (AO3407A). With KEY on HELD, the calculated draw when off is about 3 uA typical and 15 uA at most. On BTN it is about 200 uA. Both passed the KEY simulation rerun. Shape, connectors, screws and wire holes are the same as V8. | In simulation, V8 could stay on after the display switched it off, and a wrong KEY jumper could damage the processor. | Replaced by V10 |
| V8 | 29 Dec 14:39 | Solder jumpers choose a CAN or UART display and how KEY works (held on by the display, or a button to ground). The KEY button circuit is now fitted, with 200 V diodes. Phase wire slots about 1.6 mm deeper. The 12 V converter shifted to make room. Connectors, screws and wire holes did not move. | Either of the owner's displays works, a Bafang CAN display or the Waveshare 1.75, and 8 AWG phase wires fit. | **Do not build.** Replaced by V9 because of KEY circuit faults |
| V7 | 29 Dec 03:14, parts list 03:33 | Display wire carries battery voltage through its own fuse. KEY is a held on/off input at battery voltage. | The owner's decision on how the display switches the controller. | Replaced by V8 |
| V6 | 29 Dec 02:58 | Wires grouped by cable: main (8), hall, pedal sensor, speed sensor, USB. 6 layers instead of 8. | Cleaner wiring, simpler board. | Replaced |
| V5 | 29 Dec 02:15, copper fix 02:31 | Straight parallel traces, parts in rows, about 24% less board area, hall pins beside the other wires. Copper cleared under the Bluetooth antenna. | The owner: traces looked jagged and placement looked random. | Replaced |
| V4 | 29 Dec 01:42 | First fully routed version. Luna's placement, the Shrimp's circuit, 8 layers. | The owner's overall rule for both boards. | Replaced |
| V3 | 29 Dec 01:09 | Placement following Luna, gate drivers moved to the power board. | The owner's decision to follow Luna. | Placement only |
| V2 | 29 Dec 00:07 | Larger outline with a slot for each phase wire. | V1 did not use the available area. | Placement only |
| V1 | 28 Dec 23:40 | First reshaped Shrimp logic board. | Fit the space beside the phase wires. | Placement only |

## Still open

- **Display:** set V15's jumpers for the display used, from V15's own "Jumper settings.png". Earlier boards' settings are different. SJ4 and SJ5 must never be closed together. Don't set DATA to CAN with the Waveshare. With SJ7 on 5 V, the display has no power while the controller is off, so close SJ6 or use a switch that puts battery voltage on KEY. Closing SJ6 means the controller draws power all the time. For a Bafang CAN display, first measure whether KEY gives battery voltage or pulls to ground.
- **Phase wires:** 8 AWG chosen. The CAD leaves about 0.4 mm between a 6.5 mm thick wire and the cover wall, so measure the wire's outside diameter. On R14, C145 and R118 lie below the far end of the phase A wire, so leave that wire arched and don't strip it there. In CAD, with assumed 6.5 mm wire and guessed routes, the parts moved on R14 are at least 1.58 mm from the insulation and 2.5 mm from bare copper.
- **Capacitors:** measure from a cover screw hole centre to the recess edge. About 5.5 mm means the 25 mm capacitors fit, about 9 mm means they hit.
- **Cover standoffs:** whether four holes can be tapped in the cover.
- **Layer spacing:** 2 oz inner copper is thought to be possible. The board maker still has to confirm the insulation thickness between layers on R14. The design assumes 0.1 mm between layers 1-2, 3-4 and 5-6.
- **JLCPCB, logic board V15:** its files are not cleared to order. There are two sets, one where JLCPCB solders the power board side only and one where it solders both sides. The owner chose the first (30 Dec). Don't use V14's files, because the bare board is different. The motor side is soldered at home, as in "Soldering steps.txt", and its paste stencil is ordered separately. Check pin 1 of the parts named in "READ FIRST.txt" in JLCPCB's preview. The board is unchanged V15 in a new frame with rails.
- **JLCPCB, power board R14:** its files are not cleared to order. JLCPCB must first confirm the layer stack (the question to send is in "Order notes and question for JLCPCB.txt"), and the part directions must be checked in its placement preview. JLCPCB places the component side only. Only the twelve MOSFETs on the other side are soldered by hand, as in "Soldering the MOSFET side.txt". The board is unchanged R14 in a new frame with rails.
- **Voltage spikes:** simulated only, so check R14 with a scope at slowly rising current.
- **Firmware:** the supplied Shrimp settings stop at 64 V and need changing for an 84 V pack.
- **Standby draw:** the display's own draw and the large capacitors' leakage are not in the figures above, so measure them.
- **Dead time:** keep it at 600 ns in the firmware. At 150 A, the gate drivers' phase pin also dips below -2 V for longer than its maker rates (about 180 ns against 100 ns, simulated), so check that with a scope.
- **Firmware setup:** this board still needs its own VESC firmware target. With KEY on BTN, the board only stays on if the firmware holds it on.
- **KEY on BTN:** moisture in a connector that leaks KEY to ground could wake the controller. HELD is not affected.
- **Part numbers:** the R14 schematic still shows some part numbers from before the swaps. Buy from the parts lists.
- **V15 supplies:** they passed in simulation on V14, which has the same values. The 12 V supply is now about 12.4 V, and at most 13.0 V. Calculated and simulated, that is within the limits of the power board's gate drivers and MOSFETs. The 12 V converter must be LM5164DDAR, not the LM5163DDAR used on V10. The next figures come from V11. A 1 A display on 5 V gets about 4.3 to 4.45 V at the board, so keep its cable under 0.25 ohm in total, both wires counted. As a rough estimate, the 12 V converter runs 32 to 68 C above its surroundings at 84 V with that display, so measure it on the bench.
- **V15 assembly:** don't put a washer under the logic board screw beside the two coils. Diode D202 is only 0.52 mm from a 4 mm screw head there, in the CAD.
- **Bluetooth module:** it needs its firmware loaded once with an SWD programmer, such as a J-Link, through header P7. Take the jumper wires off P7 before stacking the boards. Fit P7 on the power board side only: on the motor side it would almost touch LED D3 and make the stack 28.2 mm.
- **Sensors:** firmware should correct current readings that come out 0.8% low, and turn off the processor's own pull-ups on the hall inputs.

## Adding a revision

1. Never edit a finished revision. Make the next number instead.
2. Move the replaced board to older-revisions/ and put the new one in power-board/ or logic-board/.
3. Add a row at the top of the board's table: date, what changed, why.
4. Update "Use these" and "Which revisions go together".
5. A side experiment is named after the revision it split from and goes in the Branches table.
