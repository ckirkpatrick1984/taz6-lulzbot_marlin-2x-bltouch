"""Read-only serial probe: log raw bytes per second, send report-only G-codes after boot."""
import sys, time, serial

port, seconds = sys.argv[1], float(sys.argv[2])
QUERIES = sys.argv[3].split(",") if len(sys.argv) > 3 else ["M115", "M105", "M119", "M503"]  # report-only
t0 = time.monotonic()
buf = b""
nulls_this_sec, sec = 0, 0
started_at = None
sent = False
with serial.Serial(port, 250000, timeout=0.2) as ser:
    print(f"[{0:6.1f}s] opened {port}", flush=True)
    while time.monotonic() - t0 < seconds:
        data = ser.read(4096)
        now = time.monotonic() - t0
        if int(now) != sec:
            if nulls_this_sec:
                print(f"[{sec:6d}s] {nulls_this_sec} zero bytes", flush=True)
            nulls_this_sec, sec = 0, int(now)
        if data:
            nulls_this_sec += data.count(b"\x00")
            buf += data.replace(b"\x00", b"")
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                text = line.decode("ascii", "replace").rstrip()
                if text:
                    print(f"[{now:6.1f}s] {text}", flush=True)
                if text.strip() == "start":
                    started_at = now
        if started_at is not None and not sent and now - started_at > 4:
            for q in QUERIES:
                print(f"[{now:6.1f}s] >>> {q}", flush=True)
                ser.write((q + "\n").encode())
                time.sleep(0.5)
            sent = True
    if buf.strip():
        print(f"[end] partial: {buf.decode('ascii','replace')!r}")
    print(f"[{time.monotonic()-t0:6.1f}s] closed; boot seen: {started_at is not None}")
