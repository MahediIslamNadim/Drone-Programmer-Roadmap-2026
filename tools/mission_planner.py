"""Zero-dependency UAV Mission Waypoint, Geofence & QGC WPL 110 Validator/Exporter.

Provides geodesic (Haversine) distance and bearing math, 3D climb/descent
flight-time estimation, geofence radius & altitude safety checks, battery
reserve validation, and ArduPilot/QGroundControl `QGC WPL 110` mission export.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import math
from typing import List, Optional, Sequence, Tuple

EARTH_RADIUS_M = 6_371_000.0


@dataclass(frozen=True)
class Waypoint:
    """Single 3D GPS waypoint in WGS-84 coordinates and relative AGL altitude."""

    lat: float
    lon: float
    alt_m: float
    hold_s: float = 0.0
    label: str = ""

    def __post_init__(self) -> None:
        if not (-90.0 <= self.lat <= 90.0):
            raise ValueError(f"Latitude must be in [-90, 90], got {self.lat}")
        if not (-180.0 <= self.lon <= 180.0):
            raise ValueError(f"Longitude must be in [-180, 180], got {self.lon}")
        if self.alt_m < 0.0:
            raise ValueError(f"Altitude (AGL) must be >= 0 m, got {self.alt_m}")
        if self.hold_s < 0.0:
            raise ValueError(f"Hold duration must be >= 0 s, got {self.hold_s}")


@dataclass(frozen=True)
class MissionLimits:
    """Operational safety envelope and performance assumptions."""

    max_altitude_m: float = 120.0
    max_geofence_radius_m: float = 500.0
    cruise_speed_mps: float = 8.0
    climb_rate_mps: float = 3.0
    descent_rate_mps: float = 2.0
    usable_battery_min: float = 18.0
    reserve_fraction: float = 0.20


@dataclass(frozen=True)
class MissionReport:
    """Computed metrics and safety validation findings for a waypoint mission."""

    waypoint_count: int
    horizontal_distance_m: float
    total_3d_distance_m: float
    max_altitude_m: float
    max_radius_from_home_m: float
    estimated_duration_s: float
    battery_budget_s: float
    passed: bool
    violations: Tuple[str, ...]


def haversine_distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute great-circle ground distance in meters between two WGS-84 points."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))
    return EARTH_RADIUS_M * c


def initial_bearing_deg(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute initial compass bearing in degrees [0, 360) from point 1 to point 2."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dlam = math.radians(lon2 - lon1)
    y = math.sin(dlam) * math.cos(phi2)
    x = math.cos(phi1) * math.sin(phi2) - math.sin(phi1) * math.cos(phi2) * math.cos(
        dlam
    )
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0


def analyze_mission(
    waypoints: Sequence[Waypoint],
    limits: Optional[MissionLimits] = None,
    return_to_home: bool = True,
) -> MissionReport:
    """Evaluate distances, flight time, and geofence/altitude/battery compliance."""
    if len(waypoints) < 2:
        raise ValueError("A mission requires at least 2 waypoints (including Home).")

    cfg = limits or MissionLimits()
    if cfg.cruise_speed_mps <= 0 or cfg.climb_rate_mps <= 0 or cfg.descent_rate_mps <= 0:
        raise ValueError("Speeds and climb/descent rates must be positive.")
    if not (0.0 <= cfg.reserve_fraction < 1.0):
        raise ValueError("reserve_fraction must be in [0.0, 1.0).")

    home = waypoints[0]
    path: List[Waypoint] = list(waypoints)
    if return_to_home and (
        path[-1].lat != home.lat or path[-1].lon != home.lon or path[-1].alt_m != 0.0
    ):
        path.append(Waypoint(home.lat, home.lon, 0.0, label="RTL"))

    horiz_total = 0.0
    dist_3d_total = 0.0
    duration_s = 0.0
    max_alt = max(wp.alt_m for wp in waypoints)
    max_radius = 0.0
    violations: List[str] = []

    for idx, wp in enumerate(waypoints):
        radius = haversine_distance_m(home.lat, home.lon, wp.lat, wp.lon)
        max_radius = max(max_radius, radius)
        if wp.alt_m > cfg.max_altitude_m:
            violations.append(
                f"WP#{idx} ({wp.label or 'unnamed'}) altitude {wp.alt_m:.1f}m "
                f"exceeds max {cfg.max_altitude_m:.1f}m."
            )
        if radius > cfg.max_geofence_radius_m:
            violations.append(
                f"WP#{idx} ({wp.label or 'unnamed'}) radius {radius:.1f}m "
                f"exceeds geofence {cfg.max_geofence_radius_m:.1f}m."
            )

    for prev_wp, next_wp in zip(path, path[1:]):
        horiz = haversine_distance_m(
            prev_wp.lat, prev_wp.lon, next_wp.lat, next_wp.lon
        )
        dz = next_wp.alt_m - prev_wp.alt_m
        dist_3d = math.hypot(horiz, dz)
        horiz_total += horiz
        dist_3d_total += dist_3d

        t_horiz = horiz / cfg.cruise_speed_mps
        t_vert = (
            abs(dz) / cfg.climb_rate_mps if dz >= 0 else abs(dz) / cfg.descent_rate_mps
        )
        duration_s += max(t_horiz, t_vert) + next_wp.hold_s

    battery_budget_s = cfg.usable_battery_min * 60.0 * (1.0 - cfg.reserve_fraction)
    if duration_s > battery_budget_s:
        violations.append(
            f"Estimated duration {duration_s / 60.0:.2f} min exceeds safe battery "
            f"budget {battery_budget_s / 60.0:.2f} min (with {int(cfg.reserve_fraction * 100)}% reserve)."
        )

    return MissionReport(
        waypoint_count=len(waypoints),
        horizontal_distance_m=round(horiz_total, 2),
        total_3d_distance_m=round(dist_3d_total, 2),
        max_altitude_m=round(max_alt, 2),
        max_radius_from_home_m=round(max_radius, 2),
        estimated_duration_s=round(duration_s, 2),
        battery_budget_s=round(battery_budget_s, 2),
        passed=len(violations) == 0,
        violations=tuple(violations),
    )


def export_qgc_wpl_110(waypoints: Sequence[Waypoint], append_rtl: bool = True) -> str:
    """Serialize waypoints into QGroundControl / ArduPilot `QGC WPL 110` text format."""
    if not waypoints:
        raise ValueError("Cannot export an empty waypoint list.")

    lines = ["QGC WPL 110"]
    for idx, wp in enumerate(waypoints):
        current = 1 if idx == 0 else 0
        # Frame 0 = Global (Home), Frame 3 = Global Relative Alt; Command 16 = NAV_WAYPOINT
        frame = 0 if idx == 0 else 3
        cmd = 16
        lines.append(
            f"{idx}\t{current}\t{frame}\t{cmd}\t"
            f"{wp.hold_s:.1f}\t0.0\t0.0\t0.0\t"
            f"{wp.lat:.7f}\t{wp.lon:.7f}\t{wp.alt_m:.2f}\t1"
        )

    if append_rtl:
        # MAV_CMD_NAV_RETURN_TO_LAUNCH = 20
        lines.append(
            f"{len(waypoints)}\t0\t3\t20\t0.0\t0.0\t0.0\t0.0\t0.0000000\t0.0000000\t0.00\t1"
        )

    return "\n".join(lines) + "\n"


def run_demo() -> None:
    """Run a sample agricultural survey mission analysis and print QGC WPL output."""
    demo_mission = [
        Waypoint(24.894900, 91.868700, 0.0, label="Home"),
        Waypoint(24.896200, 91.868700, 35.0, hold_s=5.0, label="Field-North"),
        Waypoint(24.896200, 91.870500, 35.0, hold_s=5.0, label="Field-NE"),
        Waypoint(24.894900, 91.870500, 35.0, hold_s=5.0, label="Field-East"),
    ]
    report = analyze_mission(demo_mission)
    print("=== UAV Mission Safety Analysis ===")
    print(f"Waypoints:           {report.waypoint_count}")
    print(f"Horizontal Distance: {report.horizontal_distance_m:.1f} m")
    print(f"3D Path Distance:    {report.total_3d_distance_m:.1f} m")
    print(f"Max Altitude (AGL):  {report.max_altitude_m:.1f} m")
    print(f"Max Geofence Radius: {report.max_radius_from_home_m:.1f} m")
    print(f"Est. Duration:       {report.estimated_duration_s / 60.0:.2f} min")
    print(f"Status:              {'PASS' if report.passed else 'FAIL'}")
    if report.violations:
        for v in report.violations:
            print(f"  [!] {v}")
    print("\n=== QGC WPL 110 Preview ===")
    print(export_qgc_wpl_110(demo_mission).strip())


def main() -> None:
    parser = argparse.ArgumentParser(
        description="UAV Mission Waypoint Validator & QGC WPL 110 Exporter."
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run a sample UAV survey mission analysis and export preview.",
    )
    args = parser.parse_args()
    if args.demo:
        run_demo()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
