use chemrust_sim::{lorentzian_spectrum, run_gillespie_mm};

fn main() {
    let traj = run_gillespie_mm(42, 12.0, 100, 12, 0.08, 0.15, 0.95);
    let last = traj.last().expect("non-empty trajectory");
    println!(
        "{{\"engine\":\"chemrust-sim\",\"events\":{},\"t_final\":{:.3},\"substrate\":{},\"complex\":{},\"product\":{}}}",
        traj.len(),
        last.t,
        last.substrate,
        last.complex,
        last.product
    );
    let nus: Vec<f64> = (400..=1800).step_by(200).map(|v| v as f64).collect();
    let spec = lorentzian_spectrum(&nus, &[(1000.0, 1.0, 40.0), (1600.0, 0.75, 35.0)]);
    println!("Sample Raman peak @1000 cm^-1: {:.4}", spec[3]);
}
