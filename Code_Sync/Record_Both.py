import time
from emotibit_recorder_code1 import EmotiBitRecorder
from lidar_recorder_code2 import LidarRecorder

SAVE_DIR        = "./data"
SESSION         = "session_01"        # change each run so it doesn't overwrite
PI_BROADCAST_IP = "192.168.1.255"     # your Pi subnet .255  (hostname -I)
DURATION        = 180                 # seconds

emotibit = EmotiBitRecorder(save_dir=SAVE_DIR, session_name=SESSION,
                            ip_address=PI_BROADCAST_IP, timeout=20)
lidar    = LidarRecorder(save_dir=SAVE_DIR, session_name=SESSION,
                         port="/dev/serial0", fs=25)

emotibit.start()
lidar.start()
print(f"[INFO] recording {DURATION}s ...")

try:
    start = time.time()
    while time.time() - start < DURATION:
        print(f"  ... {int(DURATION - (time.time() - start))}s left", end="\r")
        time.sleep(1)
except KeyboardInterrupt:
    print("\n[INFO] stopped early")

print("\n[INFO] stopping...")
print("Saved:", emotibit.stop() + lidar.stop())