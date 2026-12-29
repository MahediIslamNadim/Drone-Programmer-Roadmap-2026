"""Zero-dependency UAV engineering calculators for Drone Programmer Roadmap 2026."""


def thrust_to_weight_ratio(total_thrust_g: float, all_up_weight_g: float) -> tuple[float, str]:
    """Compute Thrust-to-Weight Ratio (TWR) and return flight-envelope classification."""
    if total_thrust_g <= 0 or all_up_weight_g <= 0:
        raise ValueError("total_thrust_g and all_up_weight_g must be positive.")
    twr = total_thrust_g / all_up_weight_g
    if twr < 1.5:
        profile = "Underpowered (unsafe hover margin)"
    elif twr < 2.2:
        profile = "Camera / Cruising UAV (stable hover)"
    elif twr < 4.0:
        profile = "Agile / Payload-capable UAV"
    else:
        profile = "High-performance FPV / Acro UAV"
    return twr, profile


def estimate_flight_time_min(
    battery_mah: float,
    average_current_a: float,
    usable_fraction: float = 0.80,
) -> float:
    """Estimate safe flight time in minutes using the LiPo usable-capacity rule (default 80%)."""
    if battery_mah <= 0 or average_current_a <= 0:
        raise ValueError("battery_mah and average_current_a must be positive.")
    if not (0 < usable_fraction <= 1.0):
        raise ValueError("usable_fraction must be in (0, 1].")
    usable_ah = (battery_mah / 1000.0) * usable_fraction
    return (usable_ah / average_current_a) * 60.0


def lipo_voltage_status(total_voltage: float, cell_count: int) -> dict[str, object]:
    """Evaluate LiPo battery health per cell and return recommended flight action."""
    if total_voltage <= 0 or cell_count <= 0:
        raise ValueError("total_voltage and cell_count must be positive.")
    v_cell = total_voltage / cell_count
    if v_cell > 4.25:
        status = "Overcharged (check cell_count or charger)"
    elif v_cell >= 4.10:
        status = "Full"
    elif v_cell >= 3.70:
        status = "Nominal"
    elif v_cell >= 3.50:
        status = "Low — Return to Launch (RTL)"
    else:
        status = "Critical — Land Immediately (risk of cell damage)"
    return {"cell_voltage": round(v_cell, 3), "status": status}


def pid_step(
    setpoint: float,
    measurement: float,
    kp: float,
    ki: float,
    kd: float,
    dt: float,
    integral: float = 0.0,
    prev_error: float = 0.0,
    output_limits: tuple[float, float] = (-1.0, 1.0),
) -> tuple[float, float, float]:
    """Compute one discrete PID step with output clamping and integral anti-windup.

    Returns (output, new_integral, error).
    """
    if dt <= 0:
        raise ValueError("dt must be positive.")
    low, high = output_limits
    if low >= high:
        raise ValueError("output_limits must satisfy low < high.")

    error = setpoint - measurement
    p_term = kp * error
    d_term = kd * ((error - prev_error) / dt)

    candidate_integral = integral + error * dt
    raw_output = p_term + (ki * candidate_integral) + d_term
    clamped = max(low, min(high, raw_output))

    # Anti-windup: freeze integral accumulation if output is saturated in the same direction
    if raw_output != clamped and ((raw_output > high and error > 0) or (raw_output < low and error < 0)):
        new_integral = integral
    else:
        new_integral = candidate_integral

    output = max(low, min(high, p_term + (ki * new_integral) + d_term))
    return output, new_integral, error


def main() -> None:
    twr, profile = thrust_to_weight_ratio(total_thrust_g=2400, all_up_weight_g=1000)
    flight_min = estimate_flight_time_min(battery_mah=2200, average_current_a=12.0)
    batt = lipo_voltage_status(total_voltage=11.4, cell_count=3)
    out, integ, err = pid_step(setpoint=10.0, measurement=7.5, kp=0.4, ki=0.1, kd=0.05, dt=0.02)

    print("UAV Engineering Quick Check")
    print("=" * 42)
    print(f"TWR          : {twr:.2f}:1 ({profile})")
    print(f"Flight Time  : {flight_min:.1f} min (80% LiPo discharge)")
    print(f"3S Battery   : {batt['cell_voltage']} V/cell -> {batt['status']}")
    print(f"PID Step     : output={out:.3f}, integral={integ:.4f}, error={err:.2f}")


if __name__ == "__main__":
    main()
