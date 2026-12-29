# Drone Programmer Roadmap 2026 — 12-Phase Learning Checklist

A self-contained, offline-friendly progress tracker complementing the [Interactive Roadmap](https://spiffy-biscuit-abed3d.netlify.app) and [`Drone-Research.md`](./Drone-Research.md).

## Phase 1–4: Foundations & Flight Control
- [ ] **Phase 1 — Programming & Linux Core**: Modern C/C++ (C++17), Python 3, Git, Linux CLI, Bash scripting
- [ ] **Phase 2 — Electronics & Power Systems**: LiPo safety (80% discharge rule, C-rating), ESCs, BLDC motors, BECs, soldering & multimeter diagnostics
- [ ] **Phase 3 — Embedded Firmware (ESP32 / STM32)**: GPIO, PWM/DShot, I2C, SPI, UART, timers, FreeRTOS tasks, PlatformIO
- [ ] **Phase 4 — Sensors & Control Loops**: MPU6050/ICM-42688P IMU calibration, complementary/Kalman filter, discrete PID tuning & anti-windup

## Phase 5–8: Flight Stacks, Telemetry & Simulation
- [ ] **Phase 5 — MAVLink & Ground Control**: MAVLink v2 messages, heartbeat/failsafe, telemetry links, QGroundControl / custom GCS
- [ ] **Phase 6 — PX4 & ArduPilot Architecture**: Mixer, EKF2, flight modes, parameter tuning, Blackbox/ULog analysis
- [ ] **Phase 7 — ROS 2 & `uXRCE-DDS` Bridge**: ROS 2 Humble/Jazzy nodes, topics, TF2, `px4_msgs`, offboard control
- [ ] **Phase 8 — Modern Simulation**: Gazebo Harmonic, Colosseum, or NVIDIA Isaac Sim + Pegasus SITL/HITL testing

## Phase 9–12: Autonomy, Edge AI & Production
- [ ] **Phase 9 — Computer Vision & Edge AI**: OpenCV, YOLO/ONNX/TensorRT on Jetson/Raspberry Pi, ArUco precision landing
- [ ] **Phase 10 — SLAM & Path Planning**: Visual-Inertial Odometry (VIO), OctoMap, A*/RRT* obstacle avoidance
- [ ] **Phase 11 — AI-Assisted Engineering Workflow**: Automated log analysis, unit/SITL regression tests, hardware-in-the-loop CI
- [ ] **Phase 12 — Safety, CAAB Compliance & Field Deployment**: Preflight checklists, geofencing, RTL failsafes, CAAB category rules & flight logs
