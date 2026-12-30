# BBSHD VESC controller

A VESC-based motor controller meant to fit in the stock controller's space on a Bafang BBSHD mid-drive. It is two stacked boards: a power board and a logic board.

> **Not ready to build. Do not order either board yet.**
> Neither board has been built or tested. Two checks are still open for R14: whether the large capacitors fit in the motor recess, and whether the board maker can hold the layer spacing with 2 oz inner copper. V15's circuits passed in simulation on earlier revisions with the same values, but it still needs a review, firmware for this board and a bench test. Results so far come from KiCad checks and simulation only.

![Power board R14](<power-board/R14 board, component side.png>)

![Logic board V15](<logic-board/Logic board V15, motor side.png>)

## Current boards

| Board | Revision | Folder | State |
|---|---|---|---|
| Power board | R14, 6 layers, 2 oz copper | [power-board](power-board) | Routed. Order files exist but are not cleared for ordering. |
| Logic board | V15, 6 layers | [logic-board](logic-board) | Routed. Needs a review, firmware for this board and a bench test. JLCPCB order files exist, for assembly on one side or both, but are not cleared for ordering. |

R14 and V15 go together. [REVISIONS.md](REVISIONS.md) records every revision, what changed and why.

## Design targets

These are goals, not measured ratings.

- 84 V battery (20s), 100 A battery current
- 150 A peak phase current for 5 seconds
- 12 Infineon IPTC020N13NM6 MOSFETs (135 V), four per phase
- Boards and parts other than the large capacitors under 25 mm in total height

## Open checks

- Have the board maker confirm the layer spacing with 2 oz inner copper. `power-board/JLCPCB order files, not cleared/` has a set of files for JLCPCB and the question to send them first.
- Measure the motor recess to confirm that the large capacitors fit.
- Measure how a Bafang CAN display drives its KEY wire, then set the V15 jumpers. `logic-board/Jumper settings.png` shows them. Set POWER before connecting a display: BAT puts full battery voltage on its supply wire and destroys a 5 V display.
- Make firmware for this board. The closest VESC build found, for the Luna BBSHD, does not match all of its pins. The settings supplied with the source design stop at 64 V, below an 84 V battery.
- Check the voltage spikes with a scope, raising the current slowly.

The R14 MOSFET footprint matches the pin list in Infineon's datasheet and three published footprints for the same package. Infineon's own package drawing has not been viewed.

For R14, buy parts from `power-board/parts-list`, because its schematic still shows some part numbers from before the swaps. For V15, the parts lists are in `logic-board/JLCPCB order files, not cleared/`, and `logic-board/parts-list` holds only the parts to solder by hand.

## Folders

- `power-board/` and `logic-board/`: KiCad projects, parts lists, pictures and the scripts used to make them
- `simulation/`: simulated bench test. The picture shows power board R10, which had 100 V MOSFETs, not R14.
- `older-revisions/`: routed boards that were replaced. Reference only, never order from here. They have known faults, and their part libraries are left out. In particular, do not build logic board V8: it may not switch off, and a wrong KEY jumper could damage the processor. Do not build power board R13 either: two of its capacitors are in the way of the phase wires.

Open the `.kicad_pro` files in KiCad 10. The boards and schematics contain their own footprints and symbols. Parts show without 3D models because the models are not included. The scripts are working files with paths from the machine they ran on, so they will not run as they are.

## Safety

High-voltage lithium batteries at these currents can cause fire and serious injury. There is no warranty of any kind.

## Credits and license

Licensed under CC BY-SA 4.0, the license of Benjamin Vedder's VESC hardware. The project owner's understanding is that the circuit is based on that reference hardware, which has not been independently verified. See [LICENSE.md](LICENSE.md) for the terms and [THIRD-PARTY.md](THIRD-PARTY.md) for credits.
