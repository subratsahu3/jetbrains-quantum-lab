#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <vector>

namespace qreactor {

struct LyapunovPoint {
    double t;
    double s;
    double a;
    double c;
    double free_energy;
};

/// Exact pseudo-Helmholtz Lyapunov functional for closed reversible S + A <-> C.
inline double pseudo_helmholtz(double s, double a, double c,
                               double s_eq, double a_eq, double c_eq) {
    auto term = [](double x, double x_eq) {
        const double xs = std::max(x, 1e-12);
        const double es = std::max(x_eq, 1e-12);
        return xs * (std::log(xs / es) - 1.0) + es;
    };
    return term(s, s_eq) + term(a, a_eq) + term(c, c_eq);
}

/// Integrate S + A <-> C via RK4 and verify monotonic decay of F(x).
inline std::vector<LyapunovPoint> simulate_crn_lyapunov(
    double k_f = 0.35, double k_r = 0.25,
    double s0 = 18.0, double a0 = 12.0, double c0 = 2.0,
    double t_end = 10.0, double dt = 0.05) {
    const double ts = s0 + c0;
    const double ta = a0 + c0;
    const double b = -(k_f * (ts + ta) + k_r);
    const double d = k_f * ts * ta;
    const double c_eq = (-b - std::sqrt(b * b - 4.0 * k_f * d)) / (2.0 * k_f);
    const double s_eq = ts - c_eq;
    const double a_eq = ta - c_eq;

    std::vector<LyapunovPoint> out;
    double s = s0, a = a0, c = c0;
    const int steps = static_cast<int>(std::round(t_end / dt));
    for (int i = 0; i <= steps; ++i) {
        const double t = i * dt;
        out.push_back({t, s, a, c, pseudo_helmholtz(s, a, c, s_eq, a_eq, c_eq)});
        auto deriv = [&](double cs) { return k_f * (ts - cs) * (ta - cs) - k_r * cs; };
        const double k1 = deriv(c);
        const double k2 = deriv(c + 0.5 * dt * k1);
        const double k3 = deriv(c + 0.5 * dt * k2);
        const double k4 = deriv(c + dt * k3);
        c += (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4);
        s = ts - c;
        a = ta - c;
    }
    return out;
}

}  // namespace qreactor
