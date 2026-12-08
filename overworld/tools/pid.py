"""PID autotune: nozzle (E0) then bed (E-1), apply (U1), save (M500).
Heaters are switched off at the end and on any error or abort."""
import sys, time, serial

port = sys.argv[1]
NOZ, BED, CYCLES = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
t0 = time.monotonic()


def stamp():
    return f"[{time.monotonic() - t0:7.1f}s]"


with serial.Serial(port, 250000, timeout=0.2) as ser:
    buf = b""

    def pump(seconds, until=None):
        """Print lines; return the first line containing any string in `until`."""
        global buf
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            buf += ser.read(4096).replace(b"\x00", b"")
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                text = line.decode("ascii", "replace").rstrip()
                if not text or text.startswith("echo:busy"):
                    continue
                print(f"{stamp()} {text}", flush=True)
                if until and any(u in text for u in until):
                    return text
        return None

    def send(cmd, wait=2.0, until=None):
        print(f"{stamp()} >>> {cmd}", flush=True)
        ser.write((cmd + "\n").encode())
        return pump(wait, until)

    def heaters_off():
        send("M104 S0", 1, ["ok"])
        send("M140 S0", 1, ["ok"])

    done = ["finished", "failed", "Failed", "TIMEOUT", "too high", "Error", "Killed", "Stopped"]
    try:
        pump(9)  # boot banner
        send("M105", 2, ["ok"])
        r = send(f"M303 E0 S{NOZ} C{CYCLES} U1", 1200, done)
        print(f"{stamp()} ### NOZZLE RESULT: {r}", flush=True)
        if not r or "finished" not in r:
            raise SystemExit("nozzle autotune did not finish")
        send("M104 S0", 1, ["ok"])
        r = send(f"M303 E-1 S{BED} C{CYCLES} U1", 2400, done)
        print(f"{stamp()} ### BED RESULT: {r}", flush=True)
        if not r or "finished" not in r:
            raise SystemExit("bed autotune did not finish")
        heaters_off()
        send("M500", 3, ["ok"])
        send("M503", 6)
        send("M105", 2, ["ok"])
    finally:
        heaters_off()
        print(f"{stamp()} ### heaters off, done", flush=True)
