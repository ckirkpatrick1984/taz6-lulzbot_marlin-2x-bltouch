"""First BLTouch home: G28, wait for it to finish, then report position and endstops."""
import sys, time, serial

port = sys.argv[1]
t0 = time.monotonic()


def stamp():
    return f"[{time.monotonic() - t0:6.1f}s]"


with serial.Serial(port, 250000, timeout=0.2) as ser:
    buf = b""

    def pump(seconds, until_ok=False):
        global buf
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            buf += ser.read(4096).replace(b"\x00", b"")
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                text = line.decode("ascii", "replace").rstrip()
                if not text or text.startswith("Cap:") or text.startswith("echo:  ") or text.startswith("echo:") and ":" in text[5:] and "busy" not in text and "rror" not in text and "Marlin" not in text:
                    continue
                print(f"{stamp()} {text}", flush=True)
                if until_ok and text.startswith("ok"):
                    return True
        return False

    def send(cmd, wait=2.0, until_ok=False):
        print(f"{stamp()} >>> {cmd}", flush=True)
        ser.write((cmd + "\n").encode())
        return pump(wait, until_ok)

    pump(9)  # boot banner and stored-settings dump
    done = send("G28", 180, until_ok=True)
    print(f"{stamp()} ### G28 finished: {done}", flush=True)
    send("M114", 2, until_ok=True)
    send("M119", 2, until_ok=True)
