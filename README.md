# Drone Programmer Roadmap 2026

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Interactive Roadmap](https://img.shields.io/badge/Live%20Roadmap-Netlify-00C7B7)](https://spiffy-biscuit-abed3d.netlify.app)

AI Agent-সহায়তায় **Flight Controller**, **Autonomous UAV** ও **Robotics** শেখা এবং তৈরির সম্পূর্ণ ২০২৬ রোডম্যাপ, বাংলাদেশ ড্রোন ইন্ডাস্ট্রি রিসার্চ রিপোর্ট এবং রানযোগ্য UAV ইঞ্জিনিয়ারিং ক্যালকুলেটর।

## Interactive Roadmap & Offline Checklist

- **Live Web App:** [spiffy-biscuit-abed3d.netlify.app](https://spiffy-biscuit-abed3d.netlify.app)
- **Offline Progress Tracker:** [`ROADMAP_CHECKLIST.md`](./ROADMAP_CHECKLIST.md) (১২টি Phase-এর চেকলিস্ট)

তিনটি মূল ভিউতে পুরো রোডম্যাপ সাজানো আছে:
- **সব Phase (১২টি Phase):** প্রতিটি ধাপের বিস্তারিত সিলেবাস ও প্রজেক্ট গাইডলাইন।
- **Priority Order:** কোন বিষয় আগে শিখতে হবে এবং প্রতিটি ধাপের আনুমানিক সময়।
- **2026 Tech Stack:** বর্তমান ইন্ডাস্ট্রি স্ট্যান্ডার্ড, নতুন টুলস ও Deprecated টেকনোলজির তুলনা।

## Key 2026 Stack Updates

- **ROS 2 Only:** ROS 1 ইতিমধ্যে End-of-Life (EOL)—নতুন সব রোবোটিক্স ও UAV প্রজেক্টে ROS 2 ব্যবহার করতে হবে।
- **PX4 ↔ ROS 2 Bridge:** `uXRCE-DDS` এখন স্ট্যান্ডার্ড কমিউনিকেশন ব্রিজ।
- **Simulation:** AirSim ডেপ্রিকেটেড—আধুনিক সিমুলেশনের জন্য **Colosseum** অথবা **NVIDIA Isaac Sim + Pegasus** ব্যবহার করা হচ্ছে।
- **AI-First Workflow:** শেষ ধাপ পর্যন্ত অপেক্ষা না করে শুরু থেকেই AI কোডিং এজেন্ট ব্যবহার করে দ্রুত প্রোটোটাইপিং ও ডিবাগিং শেখা।

## UAV Engineering Calculators (`tools/uav_calculators.py`)

ড্রোন ডিজাইন ও ফ্লাইট-কন্ট্রোল প্র্যাকটিসের জন্য জিরো-ডিপেন্ডেন্সি Python ইউটিলিটি:
- **Thrust-to-Weight Ratio (TWR)** ও ফ্লাইট-ক্লাস বিশ্লেষণ
- **LiPo Flight Time Estimator** (৮০% সেফ ডিসচার্জ রুলসহ)
- **LiPo Cell Voltage Safety Checker** (Full / Nominal / RTL / Critical)
- **Discrete PID Controller Step** (Integral Anti-Windup ও আউটপুট ক্ল্যাম্পিংসহ)

```bash
python3 tools/uav_calculators.py
python3 -m unittest discover -s tests -v
```

## Bangladesh Drone Industry Research Report 2026

এই রিপোজিটরিতে NexCore Technologies-এর স্বাধীন ইন্ডাস্ট্রি রিসার্চ রিপোর্ট [`Drone-Research.md`](./Drone-Research.md) অন্তর্ভুক্ত আছে, যেখানে রয়েছে:

1. **Market Size & Growth** (Global, Asia-Pacific & Bangladesh)
2. **Sector-Wise Opportunity Analysis** (Agriculture, Construction, Film/Media, Disaster Management, Logistics, Training)
3. **Competitive Landscape** (Local & International Operators)
4. **Regulatory Framework** (CAAB Regulations, Drone Categories, Licensing, Prohibited Zones & Penalties)
5. **Financial Analysis & Unit Economics** (Startup Costs, Revenue Projections & Break-Even)
6. **Import Duty, Supply Chain & Startup Funding Ecosystem**
7. **SWOT Analysis, 3-Phase Business Model & Risk Mitigation**

## Related Repositories

- [`drone-flight-controller`](https://github.com/MahediIslamNadim/drone-flight-controller) — ESP8266 quadcopter flight controller firmware
- [`ground-station-gui`](https://github.com/MahediIslamNadim/ground-station-gui) — NexCore Ground Station GUI with MAVLink telemetry & 3D attitude view
- [`esp32`](https://github.com/MahediIslamNadim/esp32) — ESP32 flight controller firmware (PlatformIO)
- [`Part-11-Drones-and-Aerodynamics`](https://github.com/MahediIslamNadim/Part-11-Drones-and-Aerodynamics) — Zero-to-PhD+ Drones & Aerodynamics curriculum

## Repository Structure

```text
Drone-Programmer-Roadmap-2026/
├── tools/
│   └── uav_calculators.py       # TWR, LiPo flight time, voltage & PID anti-windup toolkit
├── tests/
│   └── test_uav_calculators.py  # Automated unittest suite
├── Drone-Research.md            # Bangladesh Drone Industry Research Report 2026
├── ROADMAP_CHECKLIST.md         # Offline 12-Phase Drone Programmer checklist
├── .gitignore
├── LICENSE                      # MIT License
└── README.md
```

## Author & License

Maintained by **Mahedi Islam Nadim**. Licensed under the MIT License — see [LICENSE](./LICENSE) for details.
