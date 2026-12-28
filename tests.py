"""Basic validation tests for the collision solver. Run: python tests.py"""
import numpy as np
from physics import Disk, calculate_system_metrics
from collision_detection import resolve_disk_collisions



def make_pair(e, mu, va, vb):
    """Create two equal solid disks at contact, with A left of B."""
    mass, radius = 1.0, 0.5
    return [
        Disk(1, [2.0, 2.0], va, radius, mass,
             restitution=e, friction=mu),
        Disk(2, [2.0 + 2 * radius, 2.0], vb, radius, mass,
             restitution=e, friction=mu),
    ]


def run_pair_test(name, e, mu, va, vb, expect_energy_conservation):
    pair = make_pair(e, mu, va, vb)
    before = calculate_system_metrics(pair)
    events = []
    resolve_disk_collisions(pair, 0.0, events, solver_iterations=20)
    after = calculate_system_metrics(pair)

    energy_before, momentum_before, angular_before = before
    energy_after, momentum_after, angular_after = after

    momentum_ok = np.allclose(momentum_before, momentum_after, atol=1e-8)
    angular_ok = np.isclose(angular_before, angular_after, atol=1e-7)
    if expect_energy_conservation:
        energy_ok = np.isclose(energy_before, energy_after, atol=1e-7)
    else:
        energy_ok = energy_after <= energy_before + 1e-7

    print(f"\n{name}")
    print(f"  Linear momentum conserved: {momentum_ok}")
    print(f"  Angular momentum conserved: {angular_ok}")
    print(f"  Energy condition satisfied: {energy_ok}")
    print(f"  KE before/after: {energy_before:.6f} / {energy_after:.6f} J")
    return momentum_ok and angular_ok and energy_ok


def run_tests():
    test_elastic = run_pair_test(
        "Test 1: Elastic, frictionless head-on collision",
        e=1.0, mu=0.0, va=[1.0, 0.0], vb=[-1.0, 0.0],
        expect_energy_conservation=True,
    )
    test_inelastic = run_pair_test(
        "Test 2: Perfectly inelastic normal impact",
        e=0.0, mu=0.0, va=[1.0, 0.0], vb=[-1.0, 0.0],
        expect_energy_conservation=False,
    )
    test_friction = run_pair_test(
        "Test 3: Oblique frictional collision",
        e=1.0, mu=1.0, va=[1.0, 1.0], vb=[-1.0, -1.0],
        expect_energy_conservation=False,
    )
    all_passed = all([test_elastic, test_inelastic, test_friction])
    print("\nOVERALL:", "PASS" if all_passed else "FAIL")
    if not all_passed:
        raise AssertionError("One or more physics validation tests failed.")
    return True


if __name__ == "__main__":
    run_tests()
