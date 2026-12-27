//! Pure-Rust stochastic chemical reaction simulator (Gillespie SSA) & Raman peak generator.

/// Deterministic SplitMix64 PRNG so simulations are 100% reproducible with zero dependencies.
#[derive(Clone, Debug)]
pub struct Rng {
    state: u64,
}

impl Rng {
    pub fn new(seed: u64) -> Self {
        Self { state: seed.wrapping_add(0x9E37_79B9_7F4A_7C15) }
    }

    pub fn next_u64(&mut self) -> u64 {
        self.state = self.state.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = self.state;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        z ^ (z >> 31)
    }

    pub fn next_f64(&mut self) -> f64 {
        let bits = (self.next_u64() >> 11) as f64;
        (bits / ((1u64 << 53) as f64)).max(1e-15)
    }
}

#[derive(Clone, Copy, Debug)]
pub struct KineticsState {
    pub t: f64,
    pub substrate: u64,
    pub complex: u64,
    pub product: u64,
}

/// Simulate reversible Michaelis-Menten kinetics: S + E <-> C -> P + E.
pub fn run_gillespie_mm(
    seed: u64,
    t_end: f64,
    s0: u64,
    e_total: u64,
    k_f: f64,
    k_r: f64,
    k_cat: f64,
) -> Vec<KineticsState> {
    let mut rng = Rng::new(seed);
    let mut t = 0.0;
    let mut s = s0;
    let mut c = 0u64;
    let mut p = 0u64;
    let mut out = vec![KineticsState { t, substrate: s, complex: c, product: p }];

    while t < t_end {
        let e_free = e_total.saturating_sub(c);
        let a_bind = k_f * (s as f64) * (e_free as f64);
        let a_unbind = k_r * (c as f64);
        let a_cat = k_cat * (c as f64);
        let a0 = a_bind + a_unbind + a_cat;
        if a0 <= 1e-12 {
            break;
        }
        t += -rng.next_f64().ln() / a0;
        let pick = rng.next_f64() * a0;
        if pick < a_bind && s > 0 {
            s -= 1;
            c += 1;
        } else if pick < a_bind + a_unbind && c > 0 {
            c -= 1;
            s += 1;
        } else if c > 0 {
            c -= 1;
            p += 1;
        }
        out.push(KineticsState { t, substrate: s, complex: c, product: p });
    }
    out
}

/// Generate a Lorentzian Raman/IR spectrum over the supplied wavenumbers (cm^-1).
pub fn lorentzian_spectrum(wavenumbers: &[f64], peaks: &[(f64, f64, f64)]) -> Vec<f64> {
    wavenumbers
        .iter()
        .map(|&nu| {
            peaks
                .iter()
                .map(|&(center, amp, hwhm)| {
                    let dx = (nu - center) / hwhm.max(1e-6);
                    amp / (1.0 + dx * dx)
                })
                .sum()
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn mass_conservation_holds() {
        let s0 = 120;
        let traj = run_gillespie_mm(42, 20.0, s0, 15, 0.08, 0.15, 0.9);
        assert!(traj.len() > 10);
        for st in &traj {
            assert_eq!(st.substrate + st.complex + st.product, s0);
        }
        assert!(traj.last().unwrap().product > 0);
    }

    #[test]
    fn lorentzian_peak_hits_amplitude() {
        let xs = vec![990.0, 1000.0, 1010.0];
        let ys = lorentzian_spectrum(&xs, &[(1000.0, 2.5, 10.0)]);
        assert!((ys[1] - 2.5).abs() < 1e-12);
        assert!((ys[0] - 1.25).abs() < 1e-12);
        assert!((ys[2] - 1.25).abs() < 1e-12);
    }
}
