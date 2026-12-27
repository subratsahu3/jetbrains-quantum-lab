"""Automated verification tests for JetBrains Quantum Lab Research OS."""

from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "api"))
from server import init_db, simulate_lyapunov, simulate_raman  # noqa: E402


class TestQuantumLabAPI(unittest.TestCase):
    def test_sqlite_schema_and_seed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            conn = init_db(Path(tmp) / "test.sqlite")
            count = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
            runs = conn.execute("SELECT COUNT(*) FROM simulation_runs").fetchone()[0]
            conn.close()
            self.assertEqual(count, 4)
            self.assertEqual(runs, 5)

    def test_lyapunov_monotonic_decay(self) -> None:
        res = simulate_lyapunov(k_f=0.35, k_r=0.25, t_end=10.0, dt=0.1)
        f_vals = [p["F"] for p in res["points"]]
        self.assertGreater(f_vals[0], 10.0)
        self.assertLess(f_vals[-1], 1e-4)
        self.assertTrue(all(b <= a + 1e-9 for a, b in zip(f_vals, f_vals[1:])))

    def test_raman_spectrum_peak(self) -> None:
        res = simulate_raman([(1000.0, 2.0, 20.0)])
        idx = res["wavenumbers"].index(1000)
        self.assertAlmostEqual(res["intensity"][idx], 2.0, places=5)


if __name__ == "__main__":
    unittest.main()
