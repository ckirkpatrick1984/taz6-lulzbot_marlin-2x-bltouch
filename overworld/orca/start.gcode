; LulzBot TAZ 6 + BLTouch start (Overworld TAZ 6, Printables 556902 mount), rev 1 2026-12-07
; Firmware: overworld-taz6 branch (BLTouch, Z homes at bed center with the probe).
; No stock washer/home-button moves (G1 X-19 Y258, G1 X-10 Y293) and no G12 wipe:
; the nozzle is not the probe any more. Temperatures come from the filament preset.
M73 P0 ; clear LCD progress bar
M75 ; start LCD print timer
M107 ; part fan off
M420 S0 ; leveling off until the new mesh
G90 ; absolute positioning
M82 ; absolute extrusion
G92 E0 ; reset extruder
M140 S{bed_temperature_initial_layer[0]} ; bed toward first-layer temp
M104 S{nozzle_temperature_initial_layer[0] - 50} ; nozzle warm but below oozing
G28 ; home X, Y, then Z with the BLTouch at bed center
G1 Z10 F480 ; lift
M117 Heating bed...
M190 S{bed_temperature_initial_layer[0]} ; mesh at printing bed temp
M117 Leveling...
G29 ; BLTouch mesh
M420 S1 ; mesh on
G1 Z10 F480 ; lift
G1 X5 Y3 F3000 ; front-left corner for the purge line
M117 Heating nozzle...
M109 S{nozzle_temperature_initial_layer[0]} ; first-layer nozzle temp
G1 Z0.3 F480 ; purge height
G92 E0
G1 X100 E6 F600 ; purge line along the front edge
G92 E0
G1 Z2 F480 ; lift before the print starts
M117 Printing...
