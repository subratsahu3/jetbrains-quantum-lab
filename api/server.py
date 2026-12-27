"""Zero-dependency Research OS API + SQLite database (PyCharm Pro / DataGrip)."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
from pathlib import Path
import sqlite3
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "db" / "research_os.sqlite"
SCHEMA_PATH = ROOT / "db" / "schema.sql"
WEB_INDEX = ROOT / "web" / "index.html"

SEED_PAPERS = [
    (
        "qmpemba-2026",
        "Schur-Horn Unitary Bounds on the Quantum Mpemba Effect and Non-Markovian Memory Acceleration in Interacting Spin Chains",
        "Quantum Physics",
        "2026-12-20",
        "10.5281/zenodo.25453598",
        "https://zenodo.org/records/25453598",
        "https://github.com/subratsahu3/qmpemba-paper",
        "Exact 64x64 Davies Liouvillian study achieving 41.76% slow-mode suppression and verified BLP non-Markovian backflow.",
    ),
    (
        "gibbsswarm-2026",
        "Thermodynamic and Chemical-Reaction-Network Consensus in Autonomous Multi-Agent AI Swarms",
        "Chemistry x AI",
        "2026-12-16",
        None,
        "https://zenodo.org/records/25294988",
        "https://github.com/subratsahu3/gibbsswarm-paper",
        "Boltzmann routing, Hill allosteric backpressure, and 40-seed shock benchmarks achieving 99.45% completion and 3.71 s p95 latency.",
    ),
    (
        "frontier-2026",
        "Zero-Backend Deterministic Scientific Simulation Workbenches",
        "Scientific Computing",
        "2026-12-06",
        "10.5281/zenodo.25093272",
        "https://zenodo.org/records/25093272",
        "https://github.com/subratsahu3/frontier-science-paper",
        "Nine zero-backend deterministic TypeScript simulators verified with 23/23 Vitest assertions inside a 60 Hz frame budget.",
    ),
    (
        "speclab-2026",
        "SpecLab: Open-Source IR and Raman Spectroscopy Analyzer",
        "Computational Chemistry",
        "2026-11-01",
        None,
        "https://pypi.org/project/speclab-spectrum-analyzer/",
        "https://github.com/subratsahu3/SpecLab-Spectrum-Analyzer",
        "Python spectroscopy toolkit (v0.2.0 on PyPI) with automated baseline correction and peak fitting.",
    ),
]

SEED_RUNS = [
    ("qmpemba-2026", "qmpemba-scipy", "slow_mode_reduction_pct", 41.76, "%"),
    ("qmpemba-2026", "qmpemba-scipy", "blp_backflow", 0.00212, "trace"),
    ("gibbsswarm-2026", "gibbsswarm-py", "p95_latency_tuned", 3.71, "s"),
    ("gibbsswarm-2026", "gibbsswarm-py", "compute_waste_tuned", 10.75, "%"),
    ("frontier-2026", "vitest-node24", "acoustic_defect_reduction", 57.3, "%"),
]


def init_db(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    conn.executemany(
        "INSERT OR IGNORE INTO papers (id, title, domain, published_date, doi, record_url, github_url, summary) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        SEED_PAPERS,
    )
    existing = conn.execute("SELECT COUNT(*) FROM simulation_runs").fetchone()[0]
    if existing == 0:
        conn.executemany(
            "INSERT INTO simulation_runs (paper_id, engine, metric_name, metric_value, unit) VALUES (?, ?, ?, ?, ?)",
            SEED_RUNS,
        )
    conn.commit()
    return conn


def simulate_lyapunov(k_f: float = 0.35, k_r: float = 0.25, t_end: float = 10.0, dt: float = 0.1) -> dict[str, object]:
    s0, a0, c0 = 18.0, 12.0, 2.0
    ts, ta = s0 + c0, a0 + c0
    b = -(k_f * (ts + ta) + k_r)
    d = k_f * ts * ta
    c_eq = (-b - math.sqrt(max(0.0, b * b - 4.0 * k_f * d))) / (2.0 * k_f)
    s_eq, a_eq = ts - c_eq, ta - c_eq

    def term(x: float, x_eq: float) -> float:
        xs, es = max(x, 1e-12), max(x_eq, 1e-12)
        return xs * (math.log(xs / es) - 1.0) + es

    points = []
    c = c0
    steps = int(round(t_end / dt))
    for i in range(steps + 1):
        t = round(i * dt, 3)
        s, a = ts - c, ta - c
        f_val = term(s, s_eq) + term(a, a_eq) + term(c, c_eq)
        points.append({"t": t, "S": round(s, 4), "C": round(c, 4), "F": round(f_val, 6)})
        k1 = k_f * (ts - c) * (ta - c) - k_r * c
        k2 = k_f * (ts - (c + 0.5 * dt * k1)) * (ta - (c + 0.5 * dt * k1)) - k_r * (c + 0.5 * dt * k1)
        k3 = k_f * (ts - (c + 0.5 * dt * k2)) * (ta - (c + 0.5 * dt * k2)) - k_r * (c + 0.5 * dt * k2)
        k4 = k_f * (ts - (c + dt * k3)) * (ta - (c + dt * k3)) - k_r * (c + dt * k3)
        c += (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return {"equilibrium": {"S": round(s_eq, 4), "A": round(a_eq, 4), "C": round(c_eq, 4)}, "points": points}


def simulate_raman(peaks_raw: list[tuple[float, float, float]] | None = None) -> dict[str, object]:
    peaks = peaks_raw or [(670.0, 0.55, 28.0), (1000.0, 1.0, 32.0), (1380.0, 0.65, 36.0), (1605.0, 0.85, 30.0)]
    xs = list(range(400, 1801, 20))
    ys = [
        round(sum(amp / (1.0 + ((nu - ctr) / hwhm) ** 2) for ctr, amp, hwhm in peaks), 5)
        for nu in xs
    ]
    return {"wavenumbers": xs, "intensity": ys, "peaks": peaks}


def make_handler(db_path: Path):
    class Handler(BaseHTTPRequestHandler):
        def _send_json(self, code: int, payload: object) -> None:
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def log_message(self, format: str, *args) -> None:  # noqa: A002
            return

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path
            qs = parse_qs(parsed.query)
            if path == "/":
                raw = WEB_INDEX.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
            elif path == "/api/papers":
                conn = init_db(db_path)
                rows = [dict(r) for r in conn.execute("SELECT * FROM papers ORDER BY published_date DESC").fetchall()]
                conn.close()
                self._send_json(200, rows)
            elif path == "/api/runs":
                conn = init_db(db_path)
                rows = [dict(r) for r in conn.execute("SELECT * FROM simulation_runs ORDER BY id").fetchall()]
                conn.close()
                self._send_json(200, rows)
            elif path == "/api/sim/lyapunov":
                k_f = float(qs.get("k_f", ["0.35"])[0])
                k_r = float(qs.get("k_r", ["0.25"])[0])
                self._send_json(200, simulate_lyapunov(k_f=k_f, k_r=k_r))
            elif path == "/api/sim/raman":
                self._send_json(200, simulate_raman())
            else:
                self._send_json(404, {"error": "not found"})

    return Handler


def main() -> None:
    init_db().close()
    server = ThreadingHTTPServer(("127.0.0.1", 8899), make_handler(DB_PATH))
    print("JetBrains Quantum Lab Research OS running at http://127.0.0.1:8899")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
