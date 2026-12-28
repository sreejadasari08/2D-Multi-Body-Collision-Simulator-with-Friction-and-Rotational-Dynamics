"""Interactive ipywidgets dashboard. In Colab, run: from dashboard import display_dashboard; display_dashboard()"""
import time
import ipywidgets as widgets
from IPython.display import display, clear_output
from simulation import run_simulation
from visualization import create_animation, plot_metrics


def build_dashboard():
    number_slider = widgets.IntSlider(value=4, min=2, max=8, step=1,
                                      description="Disks:", continuous_update=False)
    mass_slider = widgets.FloatSlider(value=1.0, min=0.5, max=3.0, step=0.1,
                                      description="Mass (kg):", continuous_update=False)
    radius_slider = widgets.FloatSlider(value=0.35, min=0.20, max=0.45, step=0.01,
                                        description="Radius (m):", readout_format=".2f", continuous_update=False)
    restitution_slider = widgets.FloatSlider(value=0.9, min=0.0, max=1.0, step=0.05,
                                             description="Restitution:", continuous_update=False)
    friction_slider = widgets.FloatSlider(value=0.25, min=0.0, max=1.0, step=0.05,
                                          description="Friction:", continuous_update=False)
    speed_slider = widgets.FloatSlider(value=2.0, min=0.0, max=5.0, step=0.1,
                                       description="Speed (m/s):", continuous_update=False)
    dt_slider = widgets.FloatSlider(value=0.005, min=0.001, max=0.02, step=0.001,
                                    description="Time step:", readout_format=".3f", continuous_update=False)
    duration_slider = widgets.FloatSlider(value=6.0, min=2.0, max=10.0, step=0.5,
                                          description="Duration (s):", continuous_update=False)

    run_button = widgets.Button(description="Run simulation", button_style="success", icon="play")
    reset_button = widgets.Button(description="Reset controls", button_style="warning", icon="refresh")
    output_area = widgets.Output()
    status_label = widgets.HTML(value="<i>Choose parameters, then click Run simulation.</i>")

    def on_run_clicked(_):
        run_button.disabled = True
        status_label.value = "<b>Running simulation...</b>"
        try:
            params = {
                "number": number_slider.value,
                "mass": mass_slider.value,
                "radius": radius_slider.value,
                "restitution": restitution_slider.value,
                "friction": friction_slider.value,
                "speed": speed_slider.value,
                "dt": dt_slider.value,
                "duration": duration_slider.value,
            }
            start = time.perf_counter()
            result = run_simulation(params)
            runtime = time.perf_counter() - start
            with output_area:
                clear_output(wait=True)
                metrics = result["metrics"]
                events = result["events"]
                disk_events = int((events["type"] == "disk-disk").sum()) if not events.empty else 0
                wall_events = int((events["type"] == "wall").sum()) if not events.empty else 0
                print("SIMULATION SUMMARY")
                print("------------------")
                print(f"Disks: {params['number']}")
                print(f"Disk-disk contact responses logged: {disk_events}")
                print(f"Wall impacts logged: {wall_events}")
                print(f"Maximum adaptive substeps in one time step: {result['max_substeps_used']}")
                print(f"Runtime: {runtime:.3f} seconds")
                print(f"Initial kinetic energy: {metrics['kinetic_energy'].iloc[0]:.6f} J")
                print(f"Final kinetic energy: {metrics['kinetic_energy'].iloc[-1]:.6f} J")
                print("Note: wall impacts are external impulses for the disks-only system.")
                print("\nANIMATION")
                display(create_animation(result))
                print("\nPHYSICS GRAPHS")
                plot_metrics(metrics)
                metrics.to_csv("simulation_metrics.csv", index=False)
                events.to_csv("collision_events.csv", index=False)
                print("Saved simulation_metrics.csv and collision_events.csv")
                if not events.empty:
                    print("\nFIRST 15 COLLISION LOG ENTRIES")
                    display(events.head(15))
            status_label.value = "<span style='color:green'><b>Simulation completed.</b></span>"
        except Exception as exc:
            with output_area:
                clear_output(wait=True)
                print("Simulation error:", str(exc))
            status_label.value = "<span style='color:#b45309'><b>Simulation did not finish.</b> Check the error above.</span>"
        finally:
            run_button.disabled = False

    def on_reset_clicked(_):
        number_slider.value = 4
        mass_slider.value = 1.0
        radius_slider.value = 0.35
        restitution_slider.value = 0.9
        friction_slider.value = 0.25
        speed_slider.value = 2.0
        dt_slider.value = 0.005
        duration_slider.value = 6.0
        with output_area:
            clear_output()
        status_label.value = "<i>Controls reset. Choose parameters, then click Run simulation.</i>"

    run_button.on_click(on_run_clicked)
    reset_button.on_click(on_reset_clicked)

    return widgets.VBox([
        widgets.HTML("<h2>2D Multi-Body Collision Simulator</h2><p>Adjust parameters and run an experiment.</p>"),
        widgets.HBox([number_slider, mass_slider]),
        widgets.HBox([radius_slider, restitution_slider]),
        widgets.HBox([friction_slider, speed_slider]),
        widgets.HBox([dt_slider, duration_slider]),
        widgets.HBox([run_button, reset_button]),
        status_label,
        output_area,
    ])


def display_dashboard():
    """Build and display the interactive dashboard."""
    dashboard = build_dashboard()
    display(dashboard)
    return dashboard
