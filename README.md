# Non-Contact EDA Estimation using LiDAR

Exploring whether forehead reflectivity, measured with a single-point LiDAR
sensor, carries information related to electrodermal activity (EDA) — enabling
contactless arousal sensing without skin electrodes.

## Overview

Electrodermal activity is a standard marker of sympathetic arousal but normally
requires skin-contact electrodes. This project investigates a non-contact
alternative: a near-infrared LiDAR sensor aimed at the forehead, whose
backscattered signal strength may vary with sweat-gland activity and skin
hydration. A wrist-worn EmotiBit provides simultaneous contact EDA as a
reference. Both signals are recorded on a single Raspberry Pi so they share one
clock, then aligned for analysis.

## Hardware

- Benewake TFmini Plus (single-point LiDAR, UART) — forehead signal strength
- EmotiBit (BrainFlow over WiFi) — reference EDA, PPG, temperature, motion
- Raspberry Pi (acquisition host, shared clock)
- 3D-printed visor mount holding the LiDAR at a fixed forehead standoff

## Repository contents

| File | Purpose |
|------|---------|
| `emotibit_recorder.py` | EmotiBit recorder (BrainFlow), saves EDA / PPG / motion |
| `lidar_recorder.py` | TFmini Plus LiDAR recorder, logs signal strength at 25 Hz |
| `record_both.py` | Starts both sensors together on one Pi clock |
| `merge.py` | Aligns LiDAR + EDA onto a common 20 Hz grid |
| `lidar_visor_mount.scad` | Parametric 3D-printable sensor mount (OpenSCAD) |
| `requirements.txt` | Python dependencies |

## Method

1. **Acquisition** — LiDAR forehead strength and EmotiBit EDA recorded
   simultaneously on the Raspberry Pi, each sample timestamped on the same clock.
2. **Synchronisation** — signals share the host clock; the merge step interpolates
   both onto a common 20 Hz timeline.
3. **Preprocessing** — cleaning, filtering, and phasic/tonic EDA decomposition
   (NeuroKit2).
4. **Analysis** — examine the relationship between LiDAR signal strength and the
   EDA-derived arousal measures, and evaluate whether the LiDAR signal can
   estimate them.

## Usage

Install dependencies (in a virtual environment):

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Record a session:

```bash
python record_both.py
```

Merge a session to a 20 Hz table:

```bash
python merge.py session_01
```

## Setup notes (Raspberry Pi)

- Enable the GPIO UART for the LiDAR (`/dev/serial0`) and disable the serial
  login console.
- EmotiBit connects over WiFi via BrainFlow; set the broadcast IP to your
  subnet (e.g. `192.168.1.255`).
- On 64-bit Raspberry Pi OS, BrainFlow may need to be built from source for ARM.

## Status

Acquisition and synchronisation are implemented and validated. Current work
focuses on data collection with a stable forehead mount and a stimulus protocol,
followed by the signal-relationship analysis.

## Notes

This is exploratory research. Results depend heavily on sensor mounting,
measurement site, and individual physiology, and are expected to vary across
setups and subjects.

## License

For research use.
