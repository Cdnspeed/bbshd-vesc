# BBSHD VESC controller

A VESC-based motor controller meant to fit in the stock controller's space on a Bafang BBSHD mid-drive. It is two stacked boards: a power board and a logic board.

> **Not ready to build. Do not order either board yet.**
> Neither board has been built or tested. Two checks are still open for R12: whether the large capacitors fit in the motor recess, and whether the board maker can hold the layer spacing with 2 oz inner copper. V8 still needs a review and a bench test. Results so far come from KiCad checks and simulation only.

![Power board R12](<power-board/R12 board, component side.png>)

![Logic board V8](<logic-board/Logic board V8, motor side.png>)

## Current boards

| Board | Revision | Folder | State |
|---|---|---|---|
| Power board | R12, 6 layers, 2 oz copper | [power-board](power-board) | Routed. Order files exist but are not cleared for ordering. |
| Logic board | V8, 6 layers | [logic-board](logic-board) | Routed. Needs review and a bench test. No order files yet. |

R12 and V8 go together. [REVISIONS.md](REVISIONS.md) records every revision, what changed and why.

## Design targets

These are goals, not measured ratings.

- 84 V battery (20s), 100 A battery current
- 150 A peak phase current for 5 seconds
- 12 Infineon IPTC020N13NM6 MOSFETs (135 V), four per phase
- Boards and parts other than the large capacitors under 25 mm in total height

## Open checks

- Have the board maker confirm the layer spacing with 2 oz inner copper.
- Measure the motor recess to confirm that the large capacitors fit.
- Measure how a Bafang CAN display drives its KEY wire, then set the V8 jumpers. `logic-board/Jumper settings.png` shows them.
- Change the firmware settings. The Shrimp's supplied settings stop at 64 V, below an 84 V battery.
- Check the voltage spikes with a scope, raising the current slowly.

The R12 MOSFET footprint matches the pin list in Infineon's datasheet and three published footprints for the same package. Infineon's own package drawing has not been viewed.

## Folders

- `power-board/` and `logic-board/`: KiCad projects, parts lists, pictures and the scripts used to make them
- `simulation/`: simulated bench test. The picture shows power board R10, which had 100 V MOSFETs, not R12.
- `older-revisions/`: routed boards that were replaced. Reference only, never order from here. They have known faults, and their part libraries are left out.

Open the `.kicad_pro` files in KiCad 10. The boards and schematics contain their own footprints and symbols. Parts show without 3D models because the models are not included. The scripts are working files with paths from the machine they ran on, so they will not run as they are.

## Safety

High-voltage lithium batteries at these currents can cause fire and serious injury. There is no warranty of any kind.

## Credits and license

The circuits come from the INNOTRACE Shrimp VESC controller, published on the Endless Sphere forum. VESC is Benjamin Vedder's open source motor controller project. [THIRD-PARTY.md](THIRD-PARTY.md) lists what comes from others and what was left out.

This project's own contributions are licensed under CC BY-SA 4.0, the license of Vedder's VESC hardware. The boards are modified copies of the Shrimp, and **the terms for the Shrimp-derived parts are unconfirmed**, so the license does not cover them. See [LICENSE.md](LICENSE.md).
