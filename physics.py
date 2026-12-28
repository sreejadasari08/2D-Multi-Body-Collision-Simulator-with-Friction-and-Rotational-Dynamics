"""Core disk model and system-level physical quantities."""
from dataclasses import dataclass
from typing import List, Tuple
import numpy as np

# Simulation configuration constants
WIDTH = 10.0
HEIGHT = 7.0
SOLVER_ITERATIONS = 8
POSITION_CORRECTION = 0.8
POSITION_SLOP = 1e-5
COLORS = [
    "tab:blue", "tab:orange", "tab:green", "tab:red",
    "tab:purple", "tab:brown", "tab:pink", "tab:cyan"
]

@dataclass
class Disk:
    disk_id: int
    position: np.ndarray
    velocity: np.ndarray
    radius: float
    mass: float
    omega: float = 0.0
    restitution: float = 0.9
    friction: float = 0.25
    color: str = "tab:blue"
    angle: float = 0.0

    def __post_init__(self):
        self.position = np.asarray(self.position, dtype=float)
        self.velocity = np.asarray(self.velocity, dtype=float)
        if self.position.shape != (2,) or self.velocity.shape != (2,):
            raise ValueError("Position and velocity must be 2D vectors.")
        if not np.all(np.isfinite(self.position)) or not np.all(np.isfinite(self.velocity)):
            raise ValueError("Position and velocity must contain finite values.")
        if self.mass <= 0 or self.radius <= 0:
            raise ValueError("Mass and radius must be positive.")
        if not 0 <= self.restitution <= 1:
            raise ValueError("Restitution must be between 0 and 1.")
        if self.friction < 0:
            raise ValueError("Friction cannot be negative.")
        if not np.isfinite(self.omega):
            raise ValueError("Angular velocity must be finite.")

    @property
    def inertia(self) -> float:
        return 0.5 * self.mass * self.radius**2

def create_disks(number: int, mass: float, radius: float,
                 speed: float, restitution: float, friction: float) -> List[Disk]:
    """Create a reproducible ring of disks moving generally toward the centre."""
    if not 2 <= number <= len(COLORS):
        raise ValueError(f"Number of disks must be between 2 and {len(COLORS)}.")
    if mass <= 0 or radius <= 0 or speed < 0:
        raise ValueError("Mass and radius must be positive; speed cannot be negative.")
    if not 0 <= restitution <= 1 or friction < 0:
        raise ValueError("Restitution must be in [0, 1] and friction non-negative.")

    centre = np.array([WIDTH / 2, HEIGHT / 2], dtype=float)
    ring_radius = 2.2
    disks = []
    for i in range(number):
        theta = 2 * np.pi * i / number
        radial = np.array([np.cos(theta), np.sin(theta)])
        tangent = np.array([-radial[1], radial[0]])
        position = centre + ring_radius * radial
        direction = -radial + 0.12 * ((-1)**i) * tangent
        direction /= np.linalg.norm(direction)
        velocity = speed * direction
        disks.append(Disk(
            disk_id=i + 1,
            position=position,
            velocity=velocity,
            radius=radius,
            mass=mass,
            omega=0.2 * (-1)**i,
            restitution=restitution,
            friction=friction,
            color=COLORS[i]
        ))

    # Ensure the initial layout is valid and non-overlapping.
    for i, disk in enumerate(disks):
        x, y = disk.position
        if not (disk.radius <= x <= WIDTH - disk.radius and
                disk.radius <= y <= HEIGHT - disk.radius):
            raise ValueError("A disk starts outside the container. Reduce radius or change layout.")
        for other in disks[:i]:
            if np.linalg.norm(disk.position - other.position) < disk.radius + other.radius:
                raise ValueError("Initial disks overlap. Reduce radius or number of disks.")
    return disks

def calculate_system_metrics(disks: List[Disk]) -> Tuple[float, np.ndarray, float]:
    """Return total kinetic energy, linear momentum and angular momentum about origin."""
    total_energy = 0.0
    total_momentum = np.zeros(2, dtype=float)
    total_angular_momentum = 0.0
    for disk in disks:
        vx, vy = disk.velocity
        x, y = disk.position
        total_energy += 0.5 * disk.mass * (vx*vx + vy*vy)
        total_energy += 0.5 * disk.inertia * disk.omega**2
        total_momentum += disk.mass * disk.velocity
        total_angular_momentum += disk.mass * (x*vy - y*vx)
        total_angular_momentum += disk.inertia * disk.omega
    return total_energy, total_momentum, total_angular_momentum
