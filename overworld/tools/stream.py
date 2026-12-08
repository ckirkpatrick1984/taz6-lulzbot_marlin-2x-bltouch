"""Stream a G-code file over USB (line numbers + checksums, resend handling).

Live control: append lines to CTRL file while it runs.
  - any G-code line (e.g. "M290 Z-0.05", "M500", "M851") is sent between print lines,
    and after the print finishes the port stays open waiting for more;
  - "ABORT" works at ANY moment, even in the middle of G29 or a heat-up wait:
    it closes and reopens the port, which resets the board (all motion stops,
    heaters drop out), then sends heaters off / fan off / steppers off;
  - "QUIT" closes the port (after the print finishes).
Heaters are switched off if the script dies with an error.
"""
import os, re, sys, time, serial

port, gfile, ctrl = sys.argv[1], sys.argv[2], sys.argv[3]
t0 = time.monotonic()


def stamp():
    return f"[{time.monotonic() - t0:7.1f}s]"


def log(s):
    print(f"{stamp()} {s}", flush=True)


class Abort(Exception):
    pass


lines = []
for raw in open(gfile, encoding="utf-8", errors="replace"):
    s = raw.split(";", 1)[0].strip()
    if s:
        lines.append(s)
log(f"{len(lines)} commands to send from {gfile}")

open(ctrl, "a").close()
ctrl_pos = os.path.getsize(ctrl)
pending = []  # live commands waiting to be sent between print lines
quit_seen = False


def poll_ctrl():
    """Read new control lines. ABORT raises at once; others are queued."""
    global ctrl_pos, quit_seen
    with open(ctrl) as f:
        f.seek(ctrl_pos)
        new = f.read()
        ctrl_pos = f.tell()
    for c in (c.strip() for c in new.splitlines()):
        if not c:
            continue
        if c.upper() == "ABORT":
            raise Abort()
        if c.upper() == "QUIT":
            quit_seen = True
        else:
            pending.append(c)


ser = serial.Serial(port, 250000, timeout=0.1)
buf = b""
lineno = 0
sent = {}  # N -> framed line


def readlines():
    global buf
    buf += ser.read(4096).replace(b"\x00", b"")
    out = []
    while b"\n" in buf:
        l, buf = buf.split(b"\n", 1)
        t = l.decode("ascii", "replace").rstrip()
        if t:
            out.append(t)
    return out


def frame(cmd):
    global lineno
    lineno += 1
    body = f"N{lineno} {cmd}"
    cs = 0
    for ch in body.encode():
        cs ^= ch
    f = f"{body}*{cs}"
    sent[lineno] = f
    return f


def send_wait(cmd, numbered=True, quiet=False, max_silent=900, abortable=True):
    """Send one command and wait for its ok. Handles Resend. Checks ABORT while waiting."""
    f = frame(cmd) if numbered else cmd
    if not quiet:
        log(f">>> {cmd}")
    ser.write((f + "\n").encode())
    last = time.monotonic()
    while True:
        if abortable:
            poll_ctrl()
        for t in readlines():
            last = time.monotonic()
            if t.startswith("echo:busy"):
                continue
            m = re.match(r"(?:Resend|rs):\s*N?(\d+)", t)
            if m:
                n = int(m.group(1))
                log(f"!!! printer asked to resend N{n}")
                ser.write((sent[n] + "\n").encode())
                continue
            if t.startswith("ok"):
                if not quiet:
                    log(t)
                return t
            log(t)
            if "Error:" in t and ("Printer halted" in t or "Thermal" in t or "Heating failed" in t
                                  or "Probing Failed" in t or "MINTEMP" in t or "MAXTEMP" in t):
                raise SystemExit(f"printer error: {t}")
        if time.monotonic() - last > max_silent:
            raise SystemExit(f"no reply for {max_silent}s after {cmd}")


def boot_wait(seconds=9):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        for t in readlines():
            if not t.startswith("echo:  ") and not t.startswith("Cap:"):
                log(t)


def safe_off():
    for c in ("M104 S0", "M140 S0", "M107", "M84"):
        try:
            send_wait(c, numbered=False, abortable=False, max_silent=30)
        except BaseException as e:
            log(f"(safe_off {c}: {e})")


def reset_board():
    """Close and reopen the port: the DTR pulse resets the RAMBo."""
    global ser, buf
    log("### RESETTING BOARD (close + reopen port)")
    ser.close()
    time.sleep(0.5)
    ser = serial.Serial(port, 250000, timeout=0.1)
    buf = b""
    boot_wait(9)


def send_pending():
    while pending:
        c = pending.pop(0)
        log(f"### LIVE: {c}")
        send_wait(c)


ok = False
try:
    boot_wait(9)
    send_wait("M110 N0", numbered=False)
    lineno = 0
    send_wait("M851")  # starting probe Z offset, for the record
    for i, cmd in enumerate(lines, 1):
        poll_ctrl()
        send_pending()
        important = cmd.split()[0] in ("G28", "G29", "M190", "M109", "M420", "M117", "M851")
        send_wait(cmd, quiet=not important)
        if i % 200 == 0:
            log(f"... {i}/{len(lines)} commands sent")
    log(f"### PRINT FILE DONE ({len(lines)} commands)")
    send_wait("M400")
    send_wait("M851")
    ok = True
    log("### waiting on control file (M500 to save, QUIT to close)")
    while not quit_seen:
        poll_ctrl()
        send_pending()
        for t in readlines():
            if not t.startswith("echo:busy"):
                log(t)
        time.sleep(0.5)
except Abort:
    log("### ABORT requested")
    reset_board()
    safe_off()
    send_wait("M105", numbered=False, abortable=False, max_silent=30)
    ok = True
    log("### ABORTED: board reset, heaters/fan/steppers off")
finally:
    if not ok:
        log("### stopping on error: heaters off")
        safe_off()
    ser.close()
    log("### port closed")
