# Material from others

## Used in this design

- **INNOTRACE Shrimp**, a VESC-based controller for mid-drive motors. Both boards are modified copies of its KiCad files. They keep its circuits, many of its symbols and footprints, and its author's schematic notes. Source: https://endless-sphere.com/sphere/threads/vesc-based-most-power-dense-controller-innotrace-shrimp-for-middrive-motors.130251/ . No license was found in the downloaded files.
- **VESC hardware by Benjamin Vedder**, https://github.com/vedderb/bldc-hardware , CC BY-SA 4.0. This project follows its license for its own contributions.
- **Luna BBSHD controller.** Part placement follows it, worked out from pictures. No Luna files or pictures are included.
- **SamacSys and part makers.** Some symbols and footprints inside the KiCad files came from them.

## Where the Shrimp's circuit came from

This is not confirmed.

- VESC's hardware license reaches the Shrimp only if the Shrimp was adapted from Vedder's hardware design. Running VESC firmware does not by itself put a board design under that license.
- No mention of Vedder or his hardware design was found in the Shrimp's KiCad files.
- The Shrimp's schematic notes refer to Luna's M600 firmware and to parts of a Luna board. They suggest that some of the circuit follows a Luna controller, but they do not say so directly.

If you hold rights in any of this material and want it credited differently or removed, please open an issue.

## Left out of this repository

- The original Shrimp and M600 VESC project files, pictures and firmware. The controller firmware is based on https://github.com/vedderb/bldc .
- Luna pictures.
- Bafang motor and cover CAD, and the assembled 3D models made with it.
- 3D models of parts, and the SamacSys symbol files.
- Earlier drafts made from the M600 VESC files.
