"""Unit tests for UAV mission waypoint validator and pre-flight safety docs."""

from pathlib import Path
import unittest

from tools.mission_planner import (
    MissionLimits,
    Waypoint,
    analyze_mission,
    export_qgc_wpl_110,
    haversine_distance_m,
    initial_bearing_deg,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestGeodesicMath(unittest.TestCase):
    def test_haversine_one_degree_latitude(self) -> None:
        # 1 degree of latitude on a sphere of R=6371km is ~111,194.9 m
        dist = haversine_distance_m(0.0, 0.0, 1.0, 0.0)
        self.assertAlmostEqual(dist, 111_194.9, delta=15.0)

    def test_cardinal_bearings(self) -> None:
        self.assertAlmostEqual(initial_bearing_deg(24.0, 91.0, 25.0, 91.0), 0.0, delta=0.1)
        self.assertAlmostEqual(initial_bearing_deg(24.0, 91.0, 23.0, 91.0), 180.0, delta=0.1)
        self.assertAlmostEqual(initial_bearing_deg(0.0, 91.0, 0.0, 92.0), 90.0, delta=0.1)
        self.assertAlmostEqual(initial_bearing_deg(0.0, 91.0, 0.0, 90.0), 270.0, delta=0.1)


class TestMissionValidation(unittest.TestCase):
    def test_valid_short_mission_passes(self) -> None:
        wps = [
            Waypoint(24.8949, 91.8687, 0.0, label="Home"),
            Waypoint(24.8958, 91.8687, 30.0, hold_s=5.0, label="North"),
            Waypoint(24.8958, 91.8697, 30.0, hold_s=5.0, label="NE"),
        ]
        report = analyze_mission(wps)
        self.assertTrue(report.passed)
        self.assertEqual(report.violations, ())
        self.assertGreater(report.horizontal_distance_m, 250.0)
        self.assertGreater(report.total_3d_distance_m, report.horizontal_distance_m)

    def test_altitude_and_geofence_violations_flagged(self) -> None:
        wps = [
            Waypoint(24.8949, 91.8687, 0.0, label="Home"),
            Waypoint(24.9049, 91.8687, 150.0, label="TooHighAndFar"),  # ~1.1km & 150m
        ]
        report = analyze_mission(wps, limits=MissionLimits(max_altitude_m=120.0, max_geofence_radius_m=500.0))
        self.assertFalse(report.passed)
        self.assertEqual(len(report.violations), 2)
        self.assertTrue(any("altitude" in v for v in report.violations))
        self.assertTrue(any("geofence" in v for v in report.violations))

    def test_battery_budget_violation_flagged(self) -> None:
        wps = [
            Waypoint(24.8949, 91.8687, 0.0, label="Home"),
            Waypoint(24.8979, 91.8687, 30.0, hold_s=120.0, label="LongHover"),
        ]
        limits = MissionLimits(usable_battery_min=2.0, reserve_fraction=0.20)
        report = analyze_mission(wps, limits=limits)
        self.assertFalse(report.passed)
        self.assertTrue(any("battery" in v for v in report.violations))

    def test_invalid_waypoint_raises(self) -> None:
        with self.assertRaises(ValueError):
            Waypoint(95.0, 91.0, 10.0)
        with self.assertRaises(ValueError):
            Waypoint(24.0, 91.0, -5.0)


class TestQGCExportAndDocs(unittest.TestCase):
    def test_qgc_wpl_110_format(self) -> None:
        wps = [
            Waypoint(24.8949, 91.8687, 0.0),
            Waypoint(24.8959, 91.8687, 40.0, hold_s=3.0),
        ]
        text = export_qgc_wpl_110(wps, append_rtl=True)
        lines = text.strip().splitlines()
        self.assertEqual(lines[0], "QGC WPL 110")
        self.assertEqual(len(lines), 4)  # header + 2 WPs + RTL
        self.assertIn("\t20\t", lines[-1])  # MAV_CMD_NAV_RETURN_TO_LAUNCH

    def test_preflight_checklist_exists(self) -> None:
        doc = (REPO_ROOT / "docs" / "PREFLIGHT_AND_CAAB_SAFETY_CHECKLIST.md").read_text(
            encoding="utf-8"
        )
        for keyword in ("Propellers Removed", "Failsafe", "Geofence", "CAAB"):
            self.assertIn(keyword, doc)


if __name__ == "__main__":
    unittest.main()
