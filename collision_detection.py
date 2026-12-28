"""Wall and disk-disk collision detection and impulse resolution."""
import math
from typing import List, Dict, Any
import numpy as np
from physics import Disk, SOLVER_ITERATIONS, POSITION_CORRECTION, POSITION_SLOP

def resolve_wall_collisions(disks: List[Disk], width: float, height: float,
                            time_now: float, events: List[Dict[str, Any]]) -> None:
    """Resolve frictionless wall impacts using each disk's restitution."""
    for disk in disks:
        r, m, e = disk.radius, disk.mass, disk.restitution
        # x-axis walls
        if disk.position[0] < r:
            disk.position[0] = r
            if disk.velocity[0] < 0:
                old_v = disk.velocity[0]
                disk.velocity[0] = -e * old_v
                jn = m * (disk.velocity[0] - old_v)
                events.append({"time": time_now, "type": "wall", "body1": disk.disk_id,
                               "body2": None, "wall": "left", "normal_impulse": abs(jn),
                               "tangential_impulse": 0.0})
        if disk.position[0] > width - r:
            disk.position[0] = width - r
            if disk.velocity[0] > 0:
                old_v = disk.velocity[0]
                disk.velocity[0] = -e * old_v
                jn = m * (disk.velocity[0] - old_v)
                events.append({"time": time_now, "type": "wall", "body1": disk.disk_id,
                               "body2": None, "wall": "right", "normal_impulse": abs(jn),
                               "tangential_impulse": 0.0})
        # y-axis walls
        if disk.position[1] < r:
            disk.position[1] = r
            if disk.velocity[1] < 0:
                old_v = disk.velocity[1]
                disk.velocity[1] = -e * old_v
                jn = m * (disk.velocity[1] - old_v)
                events.append({"time": time_now, "type": "wall", "body1": disk.disk_id,
                               "body2": None, "wall": "bottom", "normal_impulse": abs(jn),
                               "tangential_impulse": 0.0})
        if disk.position[1] > height - r:
            disk.position[1] = height - r
            if disk.velocity[1] > 0:
                old_v = disk.velocity[1]
                disk.velocity[1] = -e * old_v
                jn = m * (disk.velocity[1] - old_v)
                events.append({"time": time_now, "type": "wall", "body1": disk.disk_id,
                               "body2": None, "wall": "top", "normal_impulse": abs(jn),
                               "tangential_impulse": 0.0})

def resolve_disk_collisions(disks: List[Disk], time_now: float,
                             events: List[Dict[str, Any]],
                             solver_iterations: int = SOLVER_ITERATIONS) -> None:
    """Resolve currently overlapping disk pairs with sequential accumulated impulses.

    Convention: n points from disk A to disk B; t = (-n_y, n_x).
    Jt is the tangential impulse applied to A in +t direction; B receives -Jt*t.
    With this convention, Jt_required = v_t_relative / k_t.
    """
    contacts = []
    for i in range(len(disks)):
        for j in range(i + 1, len(disks)):
            a, b = disks[i], disks[j]
            delta = b.position - a.position
            distance = float(np.linalg.norm(delta))
            min_distance = a.radius + b.radius
            if distance > min_distance + 1e-12:
                continue

            if distance < 1e-12:
                normal = np.array([1.0, 0.0])
            else:
                normal = delta / distance
            tangent = np.array([-normal[1], normal[0]])

            # Position correction prevents deep persistent overlap.
            penetration = min_distance - distance
            inv_mass_sum = 1.0/a.mass + 1.0/b.mass
            correction_mag = (max(penetration - POSITION_SLOP, 0.0)
                              * POSITION_CORRECTION / inv_mass_sum)
            a.position -= (correction_mag / a.mass) * normal
            b.position += (correction_mag / b.mass) * normal

            vn_before = float(np.dot(b.velocity - a.velocity, normal))
            vt_before = (float(np.dot(b.velocity - a.velocity, tangent))
                         - a.radius*a.omega - b.radius*b.omega)
            e = min(a.restitution, b.restitution)
            mu = math.sqrt(a.friction * b.friction)
            target_vn = -e * min(vn_before, 0.0)

            contacts.append({
                "i": i, "j": j, "normal": normal, "tangent": tangent,
                "target_vn": target_vn, "vn_before": vn_before,
                "vt_before": vt_before, "jn": 0.0, "jt": 0.0, "mu": mu
            })

    # Sequential impulse iterations for all detected contacts.
    for _ in range(max(1, solver_iterations)):
        for c in contacts:
            a, b = disks[c["i"]], disks[c["j"]]
            n, t = c["normal"], c["tangent"]
            inv_mass_sum = 1.0/a.mass + 1.0/b.mass

            # Normal impulse: apply -Jn*n to A and +Jn*n to B.
            vn = float(np.dot(b.velocity - a.velocity, n))
            delta_jn = (c["target_vn"] - vn) / inv_mass_sum
            new_jn = max(c["jn"] + delta_jn, 0.0)
            applied_jn = new_jn - c["jn"]
            if applied_jn != 0.0:
                a.velocity -= (applied_jn / a.mass) * n
                b.velocity += (applied_jn / b.mass) * n
                c["jn"] = new_jn

            # Tangential impulse includes translational and spin contributions.
            vt = (float(np.dot(b.velocity - a.velocity, t))
                  - a.radius*a.omega - b.radius*b.omega)
            k_t = (1.0/a.mass + 1.0/b.mass
                   + a.radius**2/a.inertia + b.radius**2/b.inertia)
            delta_jt = vt / k_t
            max_jt = c["mu"] * c["jn"]
            new_jt = float(np.clip(c["jt"] + delta_jt, -max_jt, max_jt))
            applied_jt = new_jt - c["jt"]
            if applied_jt != 0.0:
                a.velocity += (applied_jt / a.mass) * t
                b.velocity -= (applied_jt / b.mass) * t
                a.omega += a.radius * applied_jt / a.inertia
                b.omega += b.radius * applied_jt / b.inertia
                c["jt"] = new_jt

    # Record only contacts that had an approaching normal velocity.
    for c in contacts:
        if c["jn"] > 1e-12 and c["vn_before"] < -1e-8:
            a, b = disks[c["i"]], disks[c["j"]]
            events.append({
                "time": time_now, "type": "disk-disk",
                "body1": a.disk_id, "body2": b.disk_id, "wall": None,
                "normal_impulse": c["jn"], "tangential_impulse": c["jt"],
                "relative_normal_speed_before": c["vn_before"],
                "relative_tangent_speed_before": c["vt_before"]
            })
