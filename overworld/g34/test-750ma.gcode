; G34 + G29 test with both Z drivers at 750 mA (live M907, lost on reset), 2026-12-08
M280 P0 S160 ; BLTouch alarm release
M907 Z135 B135 ; Z and E1 (=Z2) digipots to 750 mA: (750-750)/5+135
M140 S55
G28
G34
M190 S55
G29 V3
M400
M114
M84 ; motors off
M140 S0
