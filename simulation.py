"""Time integration and simulation history collection."""
from typing import Dict, Any
import numpy as np
import pandas as pd
from physics import create_disks, calculate_system_metrics
from collision_detection import resolve_wall_collisions, resolve_disk_collisions
from physics import WIDTH, HEIGHT

def run_simulation(params: Dict[str, Any]) -> Dict[str, Any]:
    """Run a simulation and return histories, metrics, events and final disks."""
    number = int(params["number"])
    mass = float(params["mass"])
    radius = float(params["radius"])
    speed = float(params["speed"])
    restitution = float(params["restitution"])
    friction = float(params["friction"])
    dt = float(params["dt"])
    duration = float(params["duration"])

    if dt <= 0 or duration <= 0:
        raise ValueError("Time step and duration must be positive.")
    if dt > 0.05:
        raise ValueError("For this prototype, choose a time step of 0.05 s or smaller.")

    disks = create_disks(number, mass, radius, speed, restitution, friction)
    num_steps = max(1, int(round(duration / dt)))
    frame_stride = max(1, int(round(0.04 / dt)))
    max_displacement = 0.25 * min(d.radius for d in disks)
    events = []

    position_history = [np.array([d.position.copy() for d in disks])]
    angle_history = [np.array([d.angle for d in disks])]
    history_times = [0.0]

    def metric_row(t):
        energy, momentum, angular_momentum = calculate_system_metrics(disks)
        return {"time": t, "kinetic_energy": energy,
                "momentum_x": momentum[0], "momentum_y": momentum[1],
                "angular_momentum": angular_momentum}

    metrics = [metric_row(0.0)]
    max_substeps_used = 0

    for step in range(1, num_steps + 1):
        remaining = dt
        substeps = 0
        while remaining > dt * 1e-12:
            max_speed = max(float(np.linalg.norm(d.velocity)) for d in disks)
            sub_dt = remaining if max_speed < 1e-12 else min(remaining, max_displacement / max_speed)
            if sub_dt <= 1e-12:
                raise RuntimeError("Adaptive substep became too small; reduce speed or time step.")
            substeps += 1
            if substeps > 1000:
                raise RuntimeError("Too many adaptive substeps in one time step.")
            current_time = (step - 1) * dt + (dt - remaining) + sub_dt
            for d in disks:
                d.position += d.velocity * sub_dt
                d.angle += d.omega * sub_dt
            resolve_wall_collisions(disks, WIDTH, HEIGHT, current_time, events)
            resolve_disk_collisions(disks, current_time, events)
            remaining -= sub_dt
        max_substeps_used = max(max_substeps_used, substeps)

        if step % frame_stride == 0 or step == num_steps:
            position_history.append(np.array([d.position.copy() for d in disks]))
            angle_history.append(np.array([d.angle for d in disks]))
            history_times.append(step * dt)
            metrics.append(metric_row(step * dt))

    return {
        "positions": np.asarray(position_history),
        "angles": np.asarray(angle_history),
        "times": np.asarray(history_times),
        "metrics": pd.DataFrame(metrics),
        "events": pd.DataFrame(events),
        "disks": disks,
        "max_substeps_used": max_substeps_used,
        "dt": dt,
        "duration_actual": num_steps * dt
    }
