# UAV Pre-Flight Engineering & Safety Checklist

Practical bench-to-field safety protocol for DIY flight controllers (`ESP32` / `STM32` / `Pixhawk` / `ArduPilot` / `PX4`) and autonomous UAV testing.

## 1. Bench Testing (MANDATORY: Propellers Removed)
- [ ] **Remove all propellers** before connecting USB or LiPo power during firmware flashing, PID tuning, or motor-direction checks.
- [ ] Verify **smoke stopper** (current-limiting fuse) on first power-up after any soldering or ESC wiring change.
- [ ] Confirm IMU (`MPU6050` / `ICM-42688-P`) pitch, roll, and yaw signs match the frame convention in Ground Station telemetry.
- [ ] Verify individual motor spin directions (`CW` / `CCW`) match the Quad-X motor map before mounting propellers.

## 2. Battery & Power System Safety
- [ ] Check individual LiPo cell voltages with a cell checker (fully charged: `4.20V/cell`, minimum landing load: `>= 3.50V/cell`, storage: `3.80V–3.85V/cell`).
- [ ] Inspect battery packs for puffing, damaged balance leads, or loose XT60/XT30 connectors.
- [ ] Confirm at least **20% battery reserve** in mission planning (`python3 tools/mission_planner.py --demo`).

## 3. Failsafe & Geofence Verification
- [ ] **RC Loss Failsafe:** Verify transmitter power-off triggers `RTL` (Return to Launch) or `LAND`, never uncontrolled hover/flyaway.
- [ ] **Low-Battery Failsafe:** Set warning threshold (`~3.6V/cell`) and critical RTL/Land threshold (`~3.5V/cell`).
- [ ] **Geofence:** Enable maximum altitude ceiling (default `<= 120m AGL` or lower per local airspace clearance) and horizontal radius fence.
- [ ] **GPS Lock:** Wait for `3D Fix` with `>= 8` satellites and `HDOP < 1.5` before arming in GPS-assisted or autonomous modes.

## 4. Field & Regulatory Discipline (Bangladesh / General Airspace)
- [ ] Check applicable civil aviation rules (e.g., **CAAB** drone registration/permission requirements in Bangladesh for commercial, heavy, or restricted-zone flights).
- [ ] Maintain **VLOS** (Visual Line of Sight) and stay clear of airports, heliports, military installations, power lines, and crowds.
- [ ] Verify wind speed is within airframe limits and keep a clear 5–10 m takeoff/landing perimeter.
- [ ] Keep an emergency **Kill / Disarm switch** mapped and tested on the RC transmitter.
