"""Animation and plots for simulation results."""
from typing import Any, Dict
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Circle
from IPython.display import HTML
from physics import WIDTH, HEIGHT

def create_animation(result: Dict[str, Any]):
    """Create an HTML5/JavaScript animation from saved simulation history."""
    positions = result["positions"]
    angles = result["angles"]
    times = result["times"]
    disks = result["disks"]

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, WIDTH)
    ax.set_ylim(0, HEIGHT)
    ax.set_aspect("equal")
    ax.set_xlabel("x position (m)")
    ax.set_ylabel("y position (m)")
    ax.set_title("2D Multi-Body Collision Simulator")
    ax.grid(True, alpha=0.25)

    ax.plot([0, WIDTH, WIDTH, 0, 0], [0, 0, HEIGHT, HEIGHT, 0], color="black")
    circles, markers = [], []
    for d in disks:
        circle = Circle((0, 0), d.radius, facecolor=d.color, edgecolor="black", linewidth=1.2)
        ax.add_patch(circle)
        circles.append(circle)
        marker, = ax.plot([], [], color="black", linewidth=2)
        markers.append(marker)
    time_text = ax.text(0.02, 0.96, "", transform=ax.transAxes)

    def update(frame):
        for i, d in enumerate(disks):
            x, y = positions[frame, i]
            angle = angles[frame, i]
            circles[i].center = (x, y)
            length = 0.72 * d.radius
            markers[i].set_data([x, x + length*np.cos(angle)],
                                [y, y + length*np.sin(angle)])
        time_text.set_text(f"Time: {times[frame]:.2f} s")
        return circles + markers + [time_text]

    anim = FuncAnimation(fig, update, frames=len(times), interval=40, blit=True)
    html = HTML(anim.to_jshtml())
    plt.close(fig)
    return html

def plot_metrics(metrics: pd.DataFrame):
    fig, axes = plt.subplots(3, 1, figsize=(9, 9), sharex=True)
    axes[0].plot(metrics["time"], metrics["kinetic_energy"])
    axes[0].set_ylabel("Energy (J)")
    axes[0].set_title("Total translational + rotational kinetic energy")
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(metrics["time"], metrics["momentum_x"], label="Px")
    axes[1].plot(metrics["time"], metrics["momentum_y"], label="Py")
    axes[1].set_ylabel("Momentum (kg m/s)")
    axes[1].set_title("Total linear momentum of disks")
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    axes[2].plot(metrics["time"], metrics["angular_momentum"])
    axes[2].set_xlabel("Time (s)")
    axes[2].set_ylabel("Angular momentum (kg m²/s)")
    axes[2].set_title("Total angular momentum about the origin")
    axes[2].grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()
