import os, time, csv, threading, datetime
import serial


class LidarRecorder:
    def __init__(self, save_dir, port="/dev/serial0", fs=25, session_name=None):
        self.save_dir = os.path.abspath(save_dir)
        os.makedirs(self.save_dir, exist_ok=True)
        self.port = port or "/dev/serial0"
        self.fs = fs
        self.recording_name = session_name or f"sub01_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.path = os.path.join(self.save_dir, f"{self.recording_name}_lidar.csv")
        self._stop = threading.Event()
        self._thread = None

    def start(self):
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        print(f"[INFO] [LiDAR] Recording started -> {self.recording_name}")

    def _run(self):
        ser = serial.Serial(self.port, 115200, timeout=0.05)
        if not ser.is_open:
            ser.open()
        ser.reset_input_buffer()
        dt = 1.0 / self.fs
        next_t = time.monotonic()
        last = None
        with open(self.path, "w", newline="") as fp:
            w = csv.writer(fp); w.writerow(["Timestamp", "strength", "dist"])
            while not self._stop.is_set():
                s = d = None
                while ser.in_waiting >= 9:
                    if ser.read(1) != b'\x59': continue
                    if ser.read(1) != b'\x59': continue
                    b = ser.read(7)
                    if len(b) != 7: continue
                    if (0x59 + 0x59 + sum(b[:6])) & 0xFF != b[6]: continue
                    s = b[2] + b[3]*256; d = b[0] + b[1]*256
                if s is not None: last = (s, d)
                if last is not None:
                    w.writerow([time.time(), last[0], last[1]])
                next_t += dt
                sl = next_t - time.monotonic()
                if sl > 0: time.sleep(sl)
        ser.close()

    def stop(self):
        self._stop.set()
        if self._thread: self._thread.join()
        print(f"[LiDAR] Recording stopped -> {self.path}")
        return [self.path]