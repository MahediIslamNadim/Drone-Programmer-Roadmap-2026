"""Unit tests for tools/uav_calculators.py."""

import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("uav_calculators", ROOT / "tools/uav_calculators.py")
uav = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(uav)


class TestUAVCalculators(unittest.TestCase):
    def test_thrust_to_weight_ratio(self) -> None:
        twr, profile = uav.thrust_to_weight_ratio(2000, 1000)
        self.assertAlmostEqual(twr, 2.0)
        self.assertIn("Camera", profile)

        twr_low, profile_low = uav.thrust_to_weight_ratio(1200, 1000)
        self.assertAlmostEqual(twr_low, 1.2)
        self.assertIn("Underpowered", profile_low)

    def test_estimate_flight_time(self) -> None:
        # 2200 mAh * 0.8 = 1.76 Ah; at 11 A => 0.16 h => 9.6 min
        minutes = uav.estimate_flight_time_min(2200, 11.0, usable_fraction=0.80)
        self.assertAlmostEqual(minutes, 9.6)

    def test_lipo_voltage_status(self) -> None:
        self.assertEqual(uav.lipo_voltage_status(12.6, 3)["status"], "Full")
        self.assertIn("RTL", uav.lipo_voltage_status(10.8, 3)["status"])
        self.assertIn("Critical", uav.lipo_voltage_status(10.0, 3)["status"])

    def test_pid_step_and_anti_windup(self) -> None:
        out, integ, err = uav.pid_step(
            setpoint=100.0,
            measurement=0.0,
            kp=2.0,
            ki=1.0,
            kd=0.0,
            dt=0.1,
            integral=0.0,
            output_limits=(-1.0, 1.0),
        )
        self.assertEqual(out, 1.0)
        self.assertEqual(integ, 0.0)  # anti-windup prevented integral growth
        self.assertEqual(err, 100.0)

    def test_invalid_inputs_raise(self) -> None:
        with self.assertRaises(ValueError):
            uav.thrust_to_weight_ratio(0, 1000)
        with self.assertRaises(ValueError):
            uav.estimate_flight_time_min(2200, 10, usable_fraction=1.5)
        with self.assertRaises(ValueError):
            uav.lipo_voltage_status(11.1, 0)
        with self.assertRaises(ValueError):
            uav.pid_step(1, 0, 1, 0, 0, dt=0)


if __name__ == "__main__":
    unittest.main()
