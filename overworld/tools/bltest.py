"""BLTouch pin test: deploy, poll Z-MIN for a window, then stow. No axis motion, no heating."""
import sys, time, serial

port, window = sys.argv[1], float(sys.argv[2])
t0 = time.monotonic()


def stamp():
    return f"[{time.monotonic() - t0:6.1f}s]"


with serial.Serial(port, 250000, timeout=0.2) as ser:
    buf = b""

    def pump(seconds):
        global buf
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            buf += ser.read(4096).replace(b"\x00", b"")
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                text = line.decode("ascii", "replace").rstrip()
                if text and not text.startswith("Cap:") and not text.startswith("echo:busy"):
                    print(f"{stamp()} {text}", flush=True)

    def send(cmd, wait=0.6):
        print(f"{stamp()} >>> {cmd}", flush=True)
        ser.write((cmd + "\n").encode())
        pump(wait)

    pump(6)  # boot banner
    send("M119", 1.0)
    send("M280 P0 S10", 1.5)  # deploy
    print(f"{stamp()} ### PIN SHOULD BE DOWN - push it up gently now", flush=True)
    end = time.monotonic() + window
    while time.monotonic() < end:
        send("M119", 1.5)
    send("M280 P0 S90", 1.5)  # stow
    send("M119", 1.0)
    print(f"{stamp()} done", flush=True)
