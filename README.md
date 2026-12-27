# JetBrains Quantum Lab — Polyglot Research OS

A single monorepo engineered to showcase **every major IDE** in the **JetBrains Educational Pack** (`XG9OYUMEXF`, active through **Dec 26, 2027**).

## IDE Map
| Module | JetBrains IDE | What It Does |
| :--- | :--- | :--- |
| `engines/chemrust/` | **RustRover** | Pure-Rust Gillespie SSA stochastic kinetics & Lorentzian Raman spectrum engine (with unit tests) |
| `engines/qreactor/` | **CLion** | Modern C++20 RK4 chemical reaction network & pseudo-Helmholtz Lyapunov stability verifier |
| `api/` | **PyCharm Pro** | Zero-dependency Python Research OS API & simulation server (`http://127.0.0.1:8899`) |
| `db/schema.sql` | **DataGrip** | SQLite schema & indexes tracking published papers and simulation benchmark runs |
| `web/index.html` | **WebStorm** | Dark-mode interactive studio plotting live Lyapunov decay & Raman spectra |
| `intellij-plugin/` | **IntelliJ IDEA Ultimate** | Gradle/Kotlin plugin turning highlighted paper snippets into runnable Python benchmark stubs |

## Run Locally (Verified with Python 3.14)
```powershell
# Run automated tests
python -m unittest discover -s D:\Subrat\jetbrains-quantum-lab\tests -v

# Start the Research OS API + Web UI (http://127.0.0.1:8899)
python D:\Subrat\jetbrains-quantum-lab\api\server.py
```

## Build Native Modules (After Installing RustRover / CLion / JDK 21)
```powershell
cargo test --manifest-path D:\Subrat\jetbrains-quantum-lab\engines\chemrust\Cargo.toml
cmake -S D:\Subrat\jetbrains-quantum-lab\engines\qreactor -B D:\Subrat\jetbrains-quantum-lab\engines\qreactor\build
```
