"""Run a default simulation from the command line or a notebook."""
from pathlib import Path
from simulation import run_simulation
from visualization import plot_metrics


def main():
    params = {
        "number": 4,
        "mass": 1.0,
        "radius": 0.35,
        "speed": 2.0,
        "restitution": 0.9,
        "friction": 0.25,
        "dt": 0.005,
        "duration": 6.0,
    }
    result = run_simulation(params)
    results_dir = Path("results")
    results_dir.mkdir(exist_ok=True)
    result["metrics"].to_csv(results_dir / "simulation_metrics.csv", index=False)
    result["events"].to_csv(results_dir / "collision_events.csv", index=False)
    print("Simulation completed.")
    print(f"Disk count: {params['number']}")
    print(f"Recorded contact responses: {len(result['events'])}")
    print(f"Initial kinetic energy: {result['metrics']['kinetic_energy'].iloc[0]:.6f} J")
    print(f"Final kinetic energy: {result['metrics']['kinetic_energy'].iloc[-1]:.6f} J")
    print("CSV files saved in the results/ folder.")
    plot_metrics(result["metrics"])


if __name__ == "__main__":
    main()
