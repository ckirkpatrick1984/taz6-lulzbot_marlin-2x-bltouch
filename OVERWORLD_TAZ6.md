# Overworld TAZ 6: stock TAZ 6 + BLTouch (branch `overworld-taz6`)

This branch is the firmware and notes for **one specific printer**, the "Overworld" TAZ 6.
`master` is a different TAZ 6 (Titan Aero toolhead, other BLTouch mount, offsets -4/-46).
Don't merge one into the other.

Last updated: 2026-12-08. Work done on the printer 2026-12-07.

## The printer

| | |
|---|---|
| Machine | LulzBot TAZ 6, stock |
| Toolhead | Stock single extruder (`TOOLHEAD_Tilapia_SingleExtruder`), 0.5 mm nozzle, 2.85 mm filament |
| Board | RAMBo **rev 1.3L** (mounted with USB on the **left**) |
| Probe | BLTouch on the Printables model 556902 mount ("BLTouch mount for LulzBot TAZ 6") |
| Firmware before this | LulzBot Marlin 2.0.9.0.13 (Mar 21 2022), backed up in `overworld/backup/` |
| Firmware now | This branch: LulzBot Marlin 2.0.0.144 fork with `LULZBOT_USE_BLTOUCH` |

Inferred: this is also the printer used for the stock-calibration baseline (same steps,
X 100.70 / E 838.5).

## Firmware changes on this branch (vs `master`)

- `Configuration_LulzBot.h`: toolhead `TOOLHEAD_CecropiaSilk_SingleExtruderAeroV2` ->
  `TOOLHEAD_Tilapia_SingleExtruder`. `LULZBOT_USE_BLTOUCH` stays on.
- `Conditionals_LulzBot.h`, BLTouch block:
  - Probe offsets **X +35, Y -49** (mount designer's X35.01 Y-48.99, rounded: the fork
    requires integers). Probe is 35 mm RIGHT of and 49 mm IN FRONT of the nozzle.
  - Z offset default **-1.65** (designer's published M851; not yet measured on this printer).
  - Grid boundaries (probe positions): **LEFT 30**, RIGHT 270, FRONT 10, BACK 245.
    - LEFT can't go below 15 (X_MIN_POS -20 + 35), or G29 aborts "out of bounds".
    - LEFT was 20 at first. That put the nozzle at X-15 Y59 for the first point, right on the
      left wiper pad (nozzle X-17, Y25-95), and the nozzle pressed into the pad while probing.
      LEFT 30 puts the nozzle at X-5. A full G29 ran with LEFT 30 on 2026-12-07; clearing the
      pad was not explicitly confirmed by eye yet, so watch the first point next time.
- `firmware.hex` (repo root) = the BLTouch build of this branch, the one that is flashed.
  sha1 `c0abea55fdb45255b4b0d58a6145206f68759778`, 167,960 bytes
  (Flash 65.1 %, RAM 68.5 %; stock build of the same tree 63.8 % / 66.1 %).

## Wiring as installed (board in the printer, USB on the LEFT, motor plugs at the bottom)

LulzBot's photos show the board the other way round (USB on the right). Directions here are
for the board as it sits in this printer.

- **BLTouch servo plug (3 wires) -> MX1**, the **bottom** row of the 5x3 "MOTOR EXT 1" block.
  Left to right: unused, unused, **S** (D22, `SERVO0_PIN`), **-**, **+** (5 V).
  Yellow on S, brown on -, red on + (re-pinned; the plug came as brown/red/yellow).
- **BLTouch trigger (2 wires) -> Z-MIN**, the **top-right** plug of the endstop block
  (top row MIN, bottom row MAX; columns X, Y, Z left to right). Pins left to right: + - S.
  White on S, black on -.
- **LCD**: 20-pos housing on **EXT2**, 8-pos housing on the **SPI** 2x4 header (up-left of
  MOTOR EXT 1, by the "RAMBo rev 1.3L" print). The 8-pos plug had been put on MOTOR EXT
  MX1/MX2 by mistake; that blanked the SD/SPI side and left no room for the BLTouch.
- **Nozzle thermistor -> T0**, the top header of the thermistor column on the right side.
  It was unplugged at the start (nozzle read 0.00 C).
- Note: `BLTOUCH_PINOUT.md` in this repo says "MX1 left to right: GND, VCC, Signal". That
  doesn't match the silkscreen in its own close-up photo. Go by the silkscreen. (That file
  is intentionally left unedited.)

## Stored settings (EEPROM, read back 2026-12-07 after the last flash)

```
M92 X100.70 Y100.00 Z1600.00 E838.50
M301 P58.16 I6.57 D128.64      ; nozzle PID, autotuned at 200 C (8 cycles)
M304 P177.79 I31.00 D679.70    ; bed PID, autotuned at 60 C (8 cycles)
M851 Z-1.65                    ; not yet calibrated
M900 K0.00
```

Old PID values (for rollback): `M301 P28.79 I1.91 D108.51`, `M304 P162 I17 D378`.
The bed autotune's per-cycle Kp varied 113-189; Marlin keeps the last cycle (178).

## Bed mesh, 2026-12-07 (G29 at bed 55 C, mm)

```
      X30     X90    X150    X210    X270
Y10  -0.635  -0.314  -0.119  -0.011  -0.087
Y69  -0.526  -0.252  -0.081  +0.057  +0.054
Y128 -0.399  -0.149  -0.020  +0.099  +0.113
Y186 -0.366  -0.131  -0.018  +0.056  +0.017
Y245 -0.438  -0.143  -0.023  +0.028  -0.075
```

Left low, right high, ~0.75 mm across. Matches the earlier note that this printer's X gantry
is out of level (right side high). The mesh compensates; leveling the X axis would reduce it.

## Status

Verified on hardware:
- BLTouch self-test, deploy/stow, trigger on Z-MIN (M119), first G28 (Z homes at bed center).
- Firmware flashed and verified by avrdude; M115 reports 2.0.0.144, LulzBot TAZ 6, SingleExtruder.
- Nozzle and bed thermistors read room temperature; both PID autotunes finished and saved.
- G29 5x5 mesh completes with the LEFT 30 grid (pad clearance not yet confirmed by eye).
- LCD works.

Not done / open:
1. **Z offset (live-Z first-layer test)**. Run `overworld/orca/FL5SQ_OW.gcode`, adjust Z while
   it prints (LCD Z offset, or `M290 Z...`), then `M500`. Two runs were stopped before the first
   layer (wiper pad; then the filament broke and needs reloading).
2. G29 is slow: ~6.5 min for 25 points (~15 s a point). Worth looking at.
3. After the first G28 the head ended at X110 Y184; expected nozzle X105 Y189 (probe at
   X/Y center minus offset). 5 mm each way, harmless, not explained.
4. X gantry out of level (see mesh).
5. Orca preset (`overworld/orca/`) made 2026-12-07; not yet used for a real print.

## Flashing (Mac or Ubuntu)

The printer's main power must be ON (USB alone powers only the USB chip). Nothing else may
have the port open. Port: macOS `/dev/cu.usbmodem*`, Ubuntu usually `/dev/ttyACM0`
(your user needs to be in the `dialout` group).

```bash
avrdude -p atmega2560 -c wiring -P /dev/ttyACM0 -b 115200 -D -U flash:w:firmware.hex:i
```

Build: `pio run -e rambo`, then copy `.pioenvs/rambo/firmware.hex` to the repo root.
Grid bounds and offsets X/Y are compiled in; M851, PID and steps live in EEPROM and survive a flash.

**Rollback to the original firmware:** flash
`overworld/backup/taz6-rambo13-stock-2.0.9.0.13-backup-2026-12-07.hex`
(sha1 `f9e157000e73d30742e45386c5f4beb4b14ffc4a`, read off this printer with `avrdude -U flash:r`),
then `M502` / `M500` and re-enter the stored settings above.

## `overworld/` folder

| Path | What |
|---|---|
| `tools/stream.py` | Print a G-code file over USB. Live control by appending lines to a control file: any G-code (e.g. `M290 Z-0.05`, `M500`), `ABORT` (resets the board within ~2 s, even mid-G29; then heaters/fan/steppers off), `QUIT`. Port stays open after the print so `M500` doesn't reset the board. |
| `tools/probe.py` | Open the port, wait for boot, send comma-separated report commands (e.g. `"M115,M105,M503"`). |
| `tools/pid.py` | PID autotune nozzle then bed, apply (`U1`), `M500`. Heaters off at the end or on error. |
| `tools/bltest.py` | BLTouch pin test: deploy, poll `M119`, stow. No motion, no heat. |
| `tools/home.py` | `G28`, then `M114` and `M119`. |
| `orca/Lulzbot Taz 6 BLTouch (Overworld).json` | Orca printer preset (inherits the system `Lulzbot Taz 6 0.5 nozzle`; only the start G-code differs). Copy into Orca's `user/default/machine/` folder, then restart Orca. |
| `orca/start.gcode` | Its start G-code: G28 (BLTouch), bed to temp, G29, M420 S1, nozzle to temp, purge line. No washer moves, no G12 wipe. |
| `orca/first-layer-5sq-taz6.stl`, `orca/FL5SQ_OW.gcode` | Live-Z test: five 40 mm squares, one 0.425 mm layer, PLA 195 C / bed 55 C. |
| `logs/` | 2026-12-07 evidence: before/after flash reads, avrdude logs, PID autotune, pin test, first G28, mesh run. |
| `backup/` | The original 2.0.9.0.13 firmware read off this printer. |

Run the tools with `uv run --no-project --with pyserial python3 -I overworld/tools/<script> PORT ...`.
**Opening the port resets the board**, so never open it during an SD print.
