"""Deterministic mechanical-engineering calculations with explicit SI units."""
import argparse, json


def calculate(operation: str, **values) -> dict:
    if operation == "force":
        mass = float(values["mass_kg"]); acceleration = float(values["acceleration_m_s2"])
        if mass < 0: raise ValueError("mass_kg must be non-negative")
        return {"force_N": mass * acceleration, "formula": "F = m*a"}
    if operation == "stress":
        force = float(values["force_N"]); area = float(values["area_m2"])
        if area <= 0: raise ValueError("area_m2 must be positive")
        return {"stress_Pa": force / area, "formula": "sigma = F/A"}
    if operation == "kinetic_energy":
        mass = float(values["mass_kg"]); velocity = float(values["velocity_m_s"])
        if mass < 0: raise ValueError("mass_kg must be non-negative")
        return {"energy_J": 0.5 * mass * velocity ** 2, "formula": "E = 0.5*m*v^2"}
    raise ValueError("Supported operations: force, stress, kinetic_energy")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("operation", choices=("force", "stress", "kinetic_energy"))
    p.add_argument("--mass-kg", type=float)
    p.add_argument("--acceleration-m-s2", type=float)
    p.add_argument("--force-n", type=float)
    p.add_argument("--area-m2", type=float)
    p.add_argument("--velocity-m-s", type=float)
    a = p.parse_args()
    values = {"mass_kg": a.mass_kg, "acceleration_m_s2": a.acceleration_m_s2,
              "force_N": a.force_n, "area_m2": a.area_m2, "velocity_m_s": a.velocity_m_s}
    print(json.dumps(calculate(a.operation, **{k:v for k,v in values.items() if v is not None}), indent=2))


if __name__ == "__main__":
    main()
