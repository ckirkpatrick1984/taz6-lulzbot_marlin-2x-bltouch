"""Rebuild Teaching Tech's first-layer test for the Overworld TAZ 6, offline.

Same steps as processGcode() in https://teachingtechyt.github.io/js/gcodeprocessing.js
(first-layer form), with the form values below. Template data: their js/firstlayer.js and
js/commongcode.js, passed as arguments. Output matches the website's own file byte for byte
(checked by SHA-256 on 2026-12-08, before M75/M77 were added), plus one change of ours: lift Z before the final X home.

    python3 build_firstlayer.py firstlayer.js commongcode.js > FL_TT_OW.gcode
"""
import re
import sys

FORM = dict(
    nozzle_layer="50_30",  # 0.50 mm nozzle / 0.30 mm layer
    bed_x=280, bed_y=280, margin=20, offset_x=0.0, offset_y=0.0,  # squares X/Y 34-246, inside the G29 grid
    hotend=195, bed=55,  # PLA, same as the 2026-12-07 Orca test
    ret_dist=2.5, ret_extra=0, ret_speed=25 * 60,  # x0.38 from M221 S38 = ~0.95 mm actual
    base_feed=30,  # mm/s; halves the template's speeds, time to adjust Z live
)
CUSTOM_START = """M75 ; Overworld: start print timer, so the LCD shows Tune (live Z) during a USB print
M420 S1 ; Overworld: turn the new G29 mesh on
G1 Z10 F480 ; lift
G1 X5 Y3 F3000 ; front-left, purge line
G1 Z0.3 F480
G92 E0
G1 X100 E6 F600 ; purge line along the front edge (2.85 mm, before M221)
G92 E0
G1 Z2 F480
M221 S38 ; Teaching Tech: compensate 2.85 mm filament (generator assumes 1.75 mm)"""
CUSTOM_END = """M221 S100 ; Overworld: flow back to 100% so the next print isn't at 38%
M77 ; Overworld: stop print timer"""
# Ours, not Teaching Tech's: their end homes X at Z0.3, dragging the nozzle over the squares.
END_LIFT = "G91\nG1 Z10 F480 ; Overworld: lift clear of the squares\nG90\n"


def js_template(src, key):
    return re.search(r'%s\s*=\s*`(.*?)`' % re.escape(key), src, re.S).group(1)


def js_num(v):
    return str(int(v)) if float(v).is_integer() else repr(v)


def main(firstlayer_js, common_js):
    fl, common = open(firstlayer_js).read(), open(common_js).read()
    f = FORM
    start, end = js_template(common, "var commonStart"), js_template(common, "var commonEnd")
    bed_x, bed_y, m, xy = f["bed_x"] - 60, f["bed_y"] - 60, f["margin"], 30
    offsets = [xy - 60 + m, xy - 60 + m,  xy - 60 + m, bed_y - xy - m,  bed_x / 2 - 30, bed_y / 2 - 30,
               bed_x - xy - m, xy - 60 + m,  bed_x - xy - m, bed_y - xy - m]
    feed_mod = f["base_feed"] * 60 / 3600

    g = start
    g = g.replace(";bed0a", f"M140 S{f['bed']} ; custom bed temp")
    g = g.replace(";bed0b", f"M190 S{f['bed']} ; custom bed temp")
    g = g.replace(";temp0a", f"M104 S{f['hotend'] - 50} T0 ; custom hot end temp minus 50 degrees")
    g = g.replace(";temp0b", f"M109 S{f['hotend']} T0 ; custom hot end temp")
    g = g.replace(";G29 ; probe ABL", "G29 ; probe ABL", 1)  # abl = 1

    template = js_template(fl, 'firstlayer["%s"]' % f["nozzle_layer"])
    squares = ""
    for i in range(5):
        lines = ("\n; square %d" % (i + 1) + template).split("\n")
        for axis, off, extra in (("X", offsets[i * 2], f["offset_x"]), ("Y", offsets[i * 2 + 1], f["offset_y"])):
            pat = re.compile(axis + r"[0-9.]+")
            for n, line in enumerate(lines):
                if axis in line:
                    v = float(pat.search(line).group(0)[1:]) + off + extra
                    lines[n] = pat.sub(axis + f"{v:.4f}", line, count=1)
        squares += "\n".join(lines)
    g += squares

    if feed_mod != 1:
        lines = g.split("\n")
        for n, line in enumerate(lines):
            mo = re.search(r"F[0-9]+", line)
            if mo and float(mo.group(0)[1:]) != 1200:
                lines[n] = line.replace(mo.group(0), "F" + js_num(float(mo.group(0)[1:]) * feed_mod)
                                        + " ; custom feedrate", 1)
        g = "\n".join(lines)
    g = re.sub(r";retract1\nG1 Z[0-9.]+ F1200", ";retract1\n;zhop1", g)
    g = g.replace(";retract1", f"G1 E-{js_num(f['ret_dist'])} F{f['ret_speed']} ; custom retraction")
    g = g.replace(";unretract1", f"G1 E{f['ret_extra']} F{f['ret_speed']} ; custom un-retraction/prime")
    g += end
    g = g.replace(";customstart", "; custom start gcode\n" + CUSTOM_START, 1)
    g = g.replace(";customend", "; custom end gcode\n" + CUSTOM_END, 1)
    if "--website" not in sys.argv:
        g = g.replace("\nG28 X0 ; home X axis", "\n" + END_LIFT + "G28 X0 ; home X axis", 1)
        # Cory, 2026-12-08: heat bed and nozzle together (theirs waits for the bed, then warms the
        # nozzle to temp-50). Nozzle goes straight to print temp and finishes during G28/G29.
        warm = f"M104 S{f['hotend'] - 50} T0 ; custom hot end temp minus 50 degrees\n"
        g = g.replace(warm, "", 1).replace(
            f"M190 S{f['bed']} ; custom bed temp",
            f"M104 S{f['hotend']} T0 ; Overworld: nozzle to print temp with the bed\n"
            f"M190 S{f['bed']} ; custom bed temp", 1)
    sys.stdout.write(g)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
