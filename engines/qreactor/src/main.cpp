#include "qreactor.hpp"

#include <cassert>
#include <iomanip>
#include <iostream>

int main() {
    const auto traj = qreactor::simulate_crn_lyapunov();
    assert(!traj.empty());
    for (size_t i = 1; i < traj.size(); ++i) {
        assert(traj[i].free_energy <= traj[i - 1].free_energy + 1e-10);
    }
    const auto& first = traj.front();
    const auto& last = traj.back();
    std::cout << std::fixed << std::setprecision(6)
              << "{\"engine\":\"qreactor-cpp20\",\"steps\":" << traj.size()
              << ",\"F0\":" << first.free_energy
              << ",\"F_end\":" << last.free_energy
              << ",\"C_eq\":" << last.c << "}\n";
    return 0;
}
