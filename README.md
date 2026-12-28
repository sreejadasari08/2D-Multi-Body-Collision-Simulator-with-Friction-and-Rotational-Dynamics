# 2D Multi-Body Collision Simulator with Friction and Rotational Dynamics

## Project Overview

This project is a Python-based physics simulator that models multiple circular bodies moving and colliding inside a two-dimensional rectangular container.

It demonstrates fundamental concepts of classical mechanics, including linear momentum, coefficient of restitution, frictional impulses, rotational dynamics and kinetic energy.

The simulator includes an interactive dashboard that allows users to modify physical parameters and observe their effects on collision behaviour.

## Project Objectives

- Simulate multiple moving circular disks in two dimensions.
- Model elastic and inelastic collisions.
- Study the effects of friction on translational and rotational motion.
- Visualize collision behaviour through animation.
- Measure kinetic energy, linear momentum and angular momentum.
- Investigate the effects of numerical time-step selection.

## Physics and Mathematical Model

The simulator uses the following physical principles:

### 1. Linear Momentum

\[
\mathbf P=\sum_i m_i\mathbf v_i
\]

### 2. Coefficient of Restitution

The coefficient of restitution describes the ratio of relative separation speed to relative approach speed along the collision normal.

### 3. Collision Impulses

Normal and tangential impulses are used to update disk velocities during contact.

### 4. Friction

Coulomb friction is modelled using:

\[
|J_t|\leq\mu J_n
\]

### 5. Rotational Dynamics

For a uniform solid disk:

\[
I=\frac12mR^2
\]

### 6. Kinetic Energy

\[
KE=\frac12mv^2+\frac12I\omega^2
\]

## Main Features

- Multiple-body 2D collision simulation
- Adjustable mass and radius
- Adjustable coefficient of restitution
- Adjustable coefficient of friction
- Rotational motion of circular disks
- Wall collision handling
- Interactive simulation controls
- Collision event logging
- Energy and momentum graphs
- CSV data export
- Basic physics validation tests

## Technologies Used

- Python
- NumPy
- Pandas
- Matplotlib
- ipywidgets
- Google Colab
- GitHub

## Repository Structure

```text
2D-Multi-Body-Collision-Simulator/
│
├── README.md
├── .gitignore
│
├── notebooks/
│   └── 2D_Multi_Body_Collision_Simulator.ipynb
│
├── tests/
│   └── README.md
│
├── results/
│   └── README.md
│
└── report/
    └── README.md
```

## How to Run the Simulation

1. Open the project notebook in the `notebooks` folder.
2. Open it using Google Colab.
3. Run the notebook cells in order.
4. Adjust the interactive controls.
5. Start the simulation.
6. Observe the animation and generated graphs.
7. Export the simulation data as CSV files.

## Model Assumptions and Limitations

- Bodies are modelled as rigid, uniform solid circular disks.
- Gravity and air resistance are neglected.
- Container walls are frictionless.
- Disk-disk collisions use a sequential impulse solver.
- Simultaneous contact resolution is approximate and can depend on contact order.
- Collision detection uses discrete substeps; tunnelling is reduced but not guaranteed to be eliminated.

The simulator is an educational computational physics prototype. Its numerical accuracy and limitations are evaluated through testing.

## Results

The project produces:

- Animated disk trajectories
- Total kinetic energy graphs
- Linear momentum graphs
- Angular momentum graphs
- Collision event records
- CSV simulation data

Experimental results and analysis will be documented in this section as testing is completed.

## Team Information

**Team Name:** [Enter Team Name]

**Team Members:**
- [Member 1]
- [Member 2]
- [Member 3]
- [Add additional members if needed]

## Project Report

The final project report will be added to the `report` folder.

## Acknowledgements and References

The project uses the official documentation of Python, NumPy, Pandas, Matplotlib and ipywidgets.

- Python: https://docs.python.org/3/
- NumPy: https://numpy.org/doc/
- Pandas: https://pandas.pydata.org/docs/
- Matplotlib: https://matplotlib.org/stable/
- ipywidgets: https://ipywidgets.readthedocs.io/

---

*Developed as a computational physics project for Elan & nVision Simulation Rush preparation.*
