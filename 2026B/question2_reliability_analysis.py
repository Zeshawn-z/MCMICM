"""
Question 2: Reliability Analysis for Lunar Transportation Systems
- Coriolis force effects on space elevator tether
- Markov chain reliability model for rockets and elevators
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import rcParams
from scipy.integrate import odeint
from scipy.linalg import expm
import os
import sys

# 导入统一配色配置
sys.path.insert(0, 'h:/Projects/MCMICM/2026B')
from plot_config import COLORS, PALETTE, setup_plot_style

# 设置绘图样式
setup_plot_style('paper')

os.makedirs('question2_results', exist_ok=True)

# ===================== PART 1: Coriolis Force Analysis =====================
print("="*70)
print("PART 1: Coriolis Force Effects on Space Elevator Tether")
print("="*70)

# Physical constants
G = 6.674e-11  # Gravitational constant
M_E = 5.972e24  # Earth mass (kg)
R_E = 6.371e6  # Earth radius (m)
omega_E = 7.292e-5  # Earth rotation rate (rad/s)
R_GEO = 42164e3  # GEO radius (m)
R_apex = 100000e3  # Apex anchor distance (m)

# Tether properties
rho_tether = 1300  # kg/m^3 (carbon nanotube)
A_tether = 1e-4  # Cross-section area (m^2) - equivalent
E_tether = 1e12  # Young's modulus (Pa) - CNT
L_tether = R_apex - R_E  # Total length

# Climber properties
m_climber = 20000  # kg (20 tons)
v_climber = 200  # m/s (climbing speed)

def coriolis_acceleration(v, r, omega=omega_E):
    """Coriolis acceleration for radially moving climber"""
    # a_coriolis = -2 * omega × v
    # For radial motion, Coriolis is tangential
    return 2 * omega * v

def centripetal_acceleration(r, omega=omega_E):
    """Centripetal acceleration at radius r"""
    return omega**2 * r

def gravity_acceleration(r):
    """Gravitational acceleration at radius r"""
    return G * M_E / r**2

# Calculate Coriolis effects along the tether
r_array = np.linspace(R_E, R_apex, 1000)
h_array = (r_array - R_E) / 1000  # Height in km

a_coriolis = np.array([coriolis_acceleration(v_climber, r) for r in r_array])
a_gravity = np.array([gravity_acceleration(r) for r in r_array])
a_centripetal = np.array([centripetal_acceleration(r) for r in r_array])

# Lateral force on tether due to Coriolis
F_coriolis = m_climber * a_coriolis

# Maximum lateral deflection model (simplified beam theory)
# Treating tether segment as a loaded cable
def tether_deflection(F_lateral, tension, length_segment):
    """Simplified deflection for a tensioned cable"""
    # delta = F * L / (2 * T) for small deflections
    return F_lateral * length_segment / (2 * tension)

# Tension profile along tether (simplified)
def tether_tension(r):
    """Approximate tension in tether at radius r"""
    # Tension increases with height due to centrifugal loading
    # Simplified model: T(r) ∝ integral of (centripetal - gravity) * dm
    T_base = 1e8  # Base tension at anchor (N)
    # Above GEO, net outward force increases tension
    if r > R_GEO:
        return T_base * (1 + (r - R_GEO) / (R_apex - R_GEO))
    else:
        return T_base * (0.5 + 0.5 * r / R_GEO)

# Calculate deflection profile
tension_profile = np.array([tether_tension(r) for r in r_array])
segment_length = 10000  # 10 km segments
deflection = F_coriolis * segment_length / (2 * tension_profile)

print(f"Climber mass: {m_climber/1000:.1f} t")
print(f"Climbing speed: {v_climber} m/s")
print(f"Max Coriolis acceleration: {max(a_coriolis)*1000:.3f} mm/s²")
print(f"Max Coriolis force: {max(F_coriolis)/1000:.2f} kN")
print(f"Max lateral deflection (per 10km segment): {max(deflection):.2f} m")

# ===================== Tether Oscillation Model =====================
print("\n--- Tether Oscillation Analysis ---")

# Natural frequency of tether lateral oscillation
# Simplified as a tensioned string
def natural_frequency(n, L, T, mu):
    """nth mode natural frequency of a tensioned string"""
    return n / (2 * L) * np.sqrt(T / mu)

mu_tether = rho_tether * A_tether  # Linear mass density (kg/m)
T_avg = 5e7  # Average tension (N)

# First few modes
modes = [1, 2, 3, 4, 5]
frequencies = [natural_frequency(n, L_tether, T_avg, mu_tether) for n in modes]
periods = [1/f for f in frequencies]

print(f"Tether linear mass density: {mu_tether:.2f} kg/m")
print(f"Average tension: {T_avg/1e6:.1f} MN")
print("\nNatural oscillation modes:")
for n, f, T in zip(modes, frequencies, periods):
    print(f"  Mode {n}: f = {f*1000:.4f} mHz, Period = {T/3600:.1f} hours")

# Critical damping requirement
zeta_critical = 0.05  # Target damping ratio
Q_factor = 1 / (2 * zeta_critical)
print(f"\nRequired damping ratio for stability: ζ ≥ {zeta_critical}")
print(f"Quality factor Q ≤ {Q_factor:.0f}")

# ===================== Weather and Debris Impact =====================
print("\n--- External Perturbation Analysis ---")

# Solar radiation pressure
P_solar = 4.56e-6  # Solar radiation pressure (N/m²)
A_projected = L_tether * 0.01  # Projected area (10mm wide tether)
F_solar = P_solar * A_projected
print(f"Solar radiation force: {F_solar:.1f} N")

# Lunar gravitational perturbation (simplified)
M_moon = 7.342e22  # kg
d_moon = 384400e3  # m (average)
# Tidal force on tether (differential gravity)
delta_a_moon = 2 * G * M_moon * L_tether / d_moon**3
F_tidal_moon = mu_tether * L_tether * delta_a_moon
print(f"Lunar tidal force on tether: {F_tidal_moon:.1f} N")

# ===================== PLOT: Coriolis Effects =====================
fig, axes = plt.subplots(2, 2, figsize=(12, 10))

# (a) Coriolis acceleration vs height
ax1 = axes[0, 0]
ax1.plot(h_array/1000, a_coriolis*1000, color=COLORS['elevator'], linewidth=2)
ax1.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
ax1.axvline(x=(R_GEO-R_E)/1e6, color='orange', linestyle='--', alpha=0.7, label='GEO')
ax1.set_xlabel('Altitude (×10³ km)')
ax1.set_ylabel('Coriolis Acceleration (mm/s²)')
ax1.set_title('(a) Coriolis Acceleration vs Altitude')
ax1.legend()
ax1.grid(True, alpha=0.3)

# (b) Force comparison
ax2 = axes[0, 1]
ax2.semilogy(h_array/1000, a_gravity, label='Gravity', color=COLORS['rocket'], linewidth=2)
ax2.semilogy(h_array/1000, a_centripetal, label='Centripetal', color=COLORS['hybrid'], linewidth=2)
ax2.semilogy(h_array/1000, a_coriolis, label='Coriolis', color=COLORS['elevator'], linewidth=2)
ax2.axvline(x=(R_GEO-R_E)/1e6, color='orange', linestyle='--', alpha=0.7, label='GEO')
ax2.set_xlabel('Altitude (×10³ km)')
ax2.set_ylabel('Acceleration (m/s²)')
ax2.set_title('(b) Acceleration Components (Log Scale)')
ax2.legend()
ax2.grid(True, alpha=0.3)

# (c) Tension profile
ax3 = axes[1, 0]
ax3.plot(h_array/1000, tension_profile/1e6, color=COLORS['nominal'], linewidth=2)
ax3.axvline(x=(R_GEO-R_E)/1e6, color='orange', linestyle='--', alpha=0.7, label='GEO')
ax3.set_xlabel('Altitude (×10³ km)')
ax3.set_ylabel('Tether Tension (MN)')
ax3.set_title('(c) Tension Profile Along Tether')
ax3.legend()
ax3.grid(True, alpha=0.3)

# (d) Lateral deflection
ax4 = axes[1, 1]
ax4.plot(h_array/1000, deflection, color=COLORS['degraded'], linewidth=2)
ax4.axvline(x=(R_GEO-R_E)/1e6, color='orange', linestyle='--', alpha=0.7, label='GEO')
ax4.set_xlabel('Altitude (×10³ km)')
ax4.set_ylabel('Lateral Deflection per 10km (m)')
ax4.set_title('(d) Coriolis-Induced Deflection')
ax4.legend()
ax4.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('question2_results/coriolis_analysis.png', dpi=250, bbox_inches='tight')
plt.savefig('question2_results/coriolis_analysis.pdf', bbox_inches='tight')
plt.close()
print("\nSaved: coriolis_analysis.png/pdf")

# ===================== PART 2: Markov Chain Reliability Model =====================
print("\n" + "="*70)
print("PART 2: Markov Chain Reliability Analysis")
print("="*70)

# ===================== 2.1 Space Elevator Markov Model =====================
print("\n--- Space Elevator Reliability Model ---")

# States: 0=Operational, 1=Degraded (reduced capacity), 2=Failed (offline)
# Transition rates (per year)
lambda_OD = 0.05  # Operational → Degraded (5% annual rate)
lambda_OF = 0.005  # Operational → Failed (0.5% catastrophic failure)
lambda_DF = 0.10  # Degraded → Failed (10% if not repaired)
mu_DO = 0.50  # Degraded → Operational (repair rate: 50% annual)
mu_FO = 0.10  # Failed → Operational (major repair: 10% annual - long rebuild)

# Transition rate matrix Q for elevator
Q_elev = np.array([
    [-(lambda_OD + lambda_OF), lambda_OD, lambda_OF],
    [mu_DO, -(mu_DO + lambda_DF), lambda_DF],
    [mu_FO, 0, -mu_FO]
])

# Steady-state distribution (solve π·Q = 0, Σπ = 1)
def steady_state(Q):
    n = Q.shape[0]
    A = np.vstack([Q.T, np.ones(n)])
    b = np.zeros(n + 1)
    b[-1] = 1
    pi = np.linalg.lstsq(A, b, rcond=None)[0]
    return pi

pi_elev = steady_state(Q_elev)
print(f"Elevator transition rates (per year):")
print(f"  Operational→Degraded: {lambda_OD:.1%}")
print(f"  Operational→Failed: {lambda_OF:.1%}")
print(f"  Degraded→Failed: {lambda_DF:.1%}")
print(f"  Degraded→Operational: {mu_DO:.1%}")
print(f"  Failed→Operational: {mu_FO:.1%}")
print(f"\nSteady-state probabilities:")
print(f"  P(Operational): {pi_elev[0]:.2%}")
print(f"  P(Degraded): {pi_elev[1]:.2%}")
print(f"  P(Failed): {pi_elev[2]:.2%}")

# Effective capacity factor
capacity_operational = 1.0
capacity_degraded = 0.5  # 50% capacity when degraded
capacity_failed = 0.0

effective_capacity_elev = (pi_elev[0] * capacity_operational + 
                          pi_elev[1] * capacity_degraded + 
                          pi_elev[2] * capacity_failed)
print(f"\nEffective capacity factor: {effective_capacity_elev:.2%}")

# Time evolution of state probabilities
def state_evolution(Q, p0, t_array):
    """Calculate state probabilities over time using matrix exponential"""
    results = []
    for t in t_array:
        P_t = expm(Q * t)
        p_t = p0 @ P_t
        results.append(p_t)
    return np.array(results)

t_years = np.linspace(0, 50, 500)
p0_elev = np.array([1.0, 0.0, 0.0])  # Start in operational state
p_evolution_elev = state_evolution(Q_elev, p0_elev, t_years)

# ===================== 2.2 Rocket System Markov Model =====================
print("\n--- Rocket Fleet Reliability Model ---")

# For rockets: model individual launch success/failure
# States: 0=Ready, 1=In-flight, 2=Success, 3=Failed
# But more useful: fleet-level availability model

# Launch success probability
P_success_launch = 0.985  # 98.5% success rate (mature Starship)
P_failure_launch = 1 - P_success_launch

# Fleet states: proportion of fleet that is operational
# Model: each rocket can be Ready, In-Turnaround, or Lost
lambda_turnaround = 12  # Turnaround rate (12/year = ~1 month cycle)
lambda_loss = P_failure_launch * 52  # Loss rate based on launch frequency

# Effective fleet availability
# Average time in turnaround: 1/lambda_turnaround years
# Loss probability per launch: P_failure_launch
# Expected launches per rocket lifetime: N_life = 100

N_life_rocket = 80  # Design lifetime (launches)
P_survive_lifetime = P_success_launch ** N_life_rocket
print(f"Rocket launch success rate: {P_success_launch:.1%}")
print(f"Design lifetime: {N_life_rocket} launches")
print(f"P(survive full lifetime): {P_survive_lifetime:.1%}")

# Expected launches before failure
expected_launches = 1 / P_failure_launch
print(f"Expected launches before loss: {expected_launches:.1f}")

# Fleet attrition model
# If we start with S rockets and launch at rate λ, fleet size decays
def fleet_size_evolution(S0, launch_rate, P_fail, t_array):
    """Model fleet size evolution with attrition"""
    # dS/dt = -P_fail * launch_rate
    # But need replacement rate too
    replacement_rate = P_fail * launch_rate  # Maintain fleet size
    # With replacement: fleet stays constant on average
    # Without replacement: exponential decay
    S_no_replace = S0 * np.exp(-P_fail * launch_rate * t_array)
    return S_no_replace

# Rocket Markov model: Ready/Turnaround/Lost
# More sophisticated: track rockets through their lifecycle
Q_rocket = np.array([
    [-52, 52, 0],  # Ready → Launch (52/year)
    [lambda_turnaround * P_success_launch, -lambda_turnaround, lambda_turnaround * P_failure_launch],
    [0, 0, 0]  # Lost is absorbing (for individual rocket)
])

# For fleet-level: use birth-death process
# But simpler: just track availability factor
fleet_availability = 0.85  # 85% of fleet available at any time (turnaround, maintenance)
effective_capacity_rocket = P_success_launch * fleet_availability

print(f"\nFleet availability factor: {fleet_availability:.1%}")
print(f"Combined success × availability: {effective_capacity_rocket:.2%}")

# ===================== 2.3 Mission-Level Monte Carlo =====================
print("\n--- Monte Carlo Mission Simulation ---")

np.random.seed(42)

def simulate_mission_elevator(M_total, W_year, T_max, Q, capacity_degraded=0.5):
    """Simulate elevator mission with state transitions"""
    M_delivered = 0
    state = 0  # Start operational
    year = 0
    dt = 1/12  # Monthly timestep
    
    history = {'year': [], 'delivered': [], 'state': [], 'capacity': []}
    
    while M_delivered < M_total and year < T_max:
        # Determine current capacity
        if state == 0:
            capacity = 1.0
        elif state == 1:
            capacity = capacity_degraded
        else:
            capacity = 0.0
        
        # Deliver cargo
        M_this_step = W_year * capacity * dt
        M_delivered += M_this_step
        
        # State transition (using transition probabilities from Q matrix)
        P_transition = expm(Q * dt)
        state = np.random.choice([0, 1, 2], p=P_transition[state])
        
        # Record history
        if int(year) != int(year + dt) or year == 0:
            history['year'].append(year)
            history['delivered'].append(M_delivered)
            history['state'].append(state)
            history['capacity'].append(capacity)
        
        year += dt
    
    return year, M_delivered, history

def simulate_mission_rocket(M_total, m_pay, launches_per_year, P_success, T_max):
    """Simulate rocket mission with launch failures"""
    M_delivered = 0
    year = 0
    dt = 1/launches_per_year  # Time between launches
    
    total_launches = 0
    successful_launches = 0
    failed_launches = 0
    
    history = {'year': [], 'delivered': [], 'launches': [], 'failures': []}
    
    while M_delivered < M_total and year < T_max:
        # Attempt launch
        total_launches += 1
        if np.random.random() < P_success:
            M_delivered += m_pay
            successful_launches += 1
        else:
            failed_launches += 1
        
        # Record (yearly)
        if int(year) != int(year + dt) or year == 0:
            history['year'].append(year)
            history['delivered'].append(M_delivered)
            history['launches'].append(total_launches)
            history['failures'].append(failed_launches)
        
        year += dt
    
    return year, M_delivered, total_launches, failed_launches, history

# Parameters
M_total = 1e8  # tons
W_elevator = 0.9 * 3 * 179000  # t/year
m_pay_rocket = 122.96  # tons per launch

# Rocket launch rate for T=100 year mission
T_target = 100
M_rocket_needed = M_total - W_elevator * T_target  # In hybrid scenario
if M_rocket_needed > 0:
    launches_needed = M_rocket_needed / m_pay_rocket
    launches_per_year = launches_needed / T_target
else:
    launches_per_year = 0

print(f"\nSimulating {100} mission realizations...")

# Run Monte Carlo for elevator (pure elevator scenario)
n_simulations = 100
elev_durations = []
for i in range(n_simulations):
    duration, delivered, _ = simulate_mission_elevator(M_total, W_elevator, 500, Q_elev)
    elev_durations.append(duration)

elev_mean = np.mean(elev_durations)
elev_std = np.std(elev_durations)
print(f"\nElevator-only mission (100 realizations):")
print(f"  Nominal duration: {M_total/W_elevator:.1f} years")
print(f"  Mean actual duration: {elev_mean:.1f} years")
print(f"  Std deviation: {elev_std:.1f} years")
print(f"  Duration increase: {(elev_mean - M_total/W_elevator)/(M_total/W_elevator)*100:.1f}%")

# Run Monte Carlo for rocket (simplified)
rocket_launches_per_year = M_total / m_pay_rocket / 100  # Target 100 years
rocket_durations = []
rocket_total_launches = []
for i in range(n_simulations):
    duration, delivered, total_l, failed_l, _ = simulate_mission_rocket(
        M_total, m_pay_rocket, rocket_launches_per_year, P_success_launch, 200)
    rocket_durations.append(duration)
    rocket_total_launches.append(total_l)

rocket_mean = np.mean(rocket_durations)
rocket_std = np.std(rocket_durations)
rocket_launches_mean = np.mean(rocket_total_launches)
print(f"\nRocket-only mission (100 realizations, target T=100yr):")
print(f"  Mean actual duration: {rocket_mean:.1f} years")
print(f"  Std deviation: {rocket_std:.1f} years")
print(f"  Mean total launches: {rocket_launches_mean:.0f}")
print(f"  Expected nominal launches: {M_total/m_pay_rocket:.0f}")
print(f"  Extra launches due to failures: {rocket_launches_mean - M_total/m_pay_rocket:.0f}")

# ===================== 2.4 Cost Impact Analysis =====================
print("\n" + "="*70)
print("PART 3: Cost Impact of Reliability Factors")
print("="*70)

# Elevator cost parameters (from paper)
C_build_elev = 300e9
T_return = 100
W_year_elev = 3 * 179000
beta = 0.9
C_infra_0 = C_build_elev / (T_return * W_year_elev)
alpha = 0.4
C_usage = alpha * C_infra_0
C_elec = 4911  # USD/t
C_transit = 18294  # USD/t
c_elev_var = C_usage + C_elec + C_transit

# Rocket cost parameters
c_flight = 4.52e6  # USD per launch (original params)
C_pad = 400e6  # USD per pad
L_pad = 52  # launches per pad per year
m_pay = 122.96

# Nominal costs
C1_nominal = 2.81e12  # Trillion USD (from paper)

# Adjusted costs with reliability factors
# Elevator: reduced effective capacity → longer mission → may exceed T_return
# Extra cost = additional operating years beyond T_return

# Effective duration increase
duration_factor_elev = elev_mean / (M_total / W_elevator)
print(f"\nElevator duration factor: {duration_factor_elev:.3f}")

# If mission extends beyond T_return, additional operating costs accrue
T_nominal_elev = M_total / W_elevator
T_actual_elev = T_nominal_elev * duration_factor_elev

# Extra operating cost (usage + electricity + transit for extra cargo cycles)
# But total cargo is same, just takes longer
# Main impact: if some cargo has to be re-transported due to failures
retry_factor_elev = 1 / effective_capacity_elev
print(f"Elevator effective retry factor: {retry_factor_elev:.3f}")

# Adjusted elevator cost
C1_adjusted = C1_nominal * retry_factor_elev
print(f"\nElevator cost adjustment:")
print(f"  Nominal: ${C1_nominal/1e12:.2f}T")
print(f"  Adjusted: ${C1_adjusted/1e12:.2f}T")
print(f"  Increase: {(C1_adjusted - C1_nominal)/C1_nominal*100:.1f}%")

# Rocket cost adjustment
# Extra launches needed to compensate for failures
retry_factor_rocket = 1 / P_success_launch
N_total_nominal = M_total / m_pay
N_total_adjusted = N_total_nominal * retry_factor_rocket
extra_launches = N_total_adjusted - N_total_nominal

# Additional cost = extra launches * cost per launch + replacement rockets
C_rocket_nominal = N_total_nominal * c_flight + (N_total_nominal / (T_target * L_pad)) * C_pad
C_rocket_adjusted = N_total_adjusted * c_flight + (N_total_adjusted / (T_target * L_pad)) * C_pad

# Also account for lost cargo value (optional, usually ignored in transport costing)
print(f"\nRocket cost adjustment:")
print(f"  Nominal launches: {N_total_nominal:.0f}")
print(f"  Adjusted launches: {N_total_adjusted:.0f}")
print(f"  Extra launches: {extra_launches:.0f}")
print(f"  Nominal cost: ${C_rocket_nominal/1e12:.2f}T")
print(f"  Adjusted cost: ${C_rocket_adjusted/1e12:.2f}T")
print(f"  Increase: {(C_rocket_adjusted - C_rocket_nominal)/C_rocket_nominal*100:.1f}%")

# ===================== Sensitivity Analysis =====================
print("\n--- Sensitivity to Reliability Parameters ---")

# Vary elevator degradation rate
lambda_OD_range = np.linspace(0.01, 0.20, 20)
elev_cost_sensitivity = []
for lam in lambda_OD_range:
    Q_temp = np.array([
        [-(lam + lambda_OF), lam, lambda_OF],
        [mu_DO, -(mu_DO + lambda_DF), lambda_DF],
        [mu_FO, 0, -mu_FO]
    ])
    pi_temp = steady_state(Q_temp)
    eff_cap = pi_temp[0] * 1.0 + pi_temp[1] * 0.5 + pi_temp[2] * 0.0
    cost_factor = 1 / eff_cap
    elev_cost_sensitivity.append(C1_nominal * cost_factor / 1e12)

# Vary rocket success rate
P_success_range = np.linspace(0.95, 0.999, 20)
rocket_cost_sensitivity = []
for P in P_success_range:
    retry = 1 / P
    N_adj = N_total_nominal * retry
    cost = N_adj * c_flight + (N_adj / (T_target * L_pad)) * C_pad
    rocket_cost_sensitivity.append(cost / 1e12)

# ===================== PLOTS =====================

# Figure 2: Markov state evolution
fig, axes = plt.subplots(2, 2, figsize=(12, 10))

# (a) Elevator state probability evolution
ax1 = axes[0, 0]
ax1.plot(t_years, p_evolution_elev[:, 0], label='Operational', color=COLORS['nominal'], linewidth=2)
ax1.plot(t_years, p_evolution_elev[:, 1], label='Degraded', color=COLORS['degraded'], linewidth=2)
ax1.plot(t_years, p_evolution_elev[:, 2], label='Failed', color=COLORS['failed'], linewidth=2)
ax1.axhline(y=pi_elev[0], color=COLORS['nominal'], linestyle='--', alpha=0.5)
ax1.axhline(y=pi_elev[1], color=COLORS['degraded'], linestyle='--', alpha=0.5)
ax1.axhline(y=pi_elev[2], color=COLORS['failed'], linestyle='--', alpha=0.5)
ax1.set_xlabel('Time (years)')
ax1.set_ylabel('State Probability')
ax1.set_title('(a) Elevator State Evolution (Markov Chain)')
ax1.legend()
ax1.grid(True, alpha=0.3)
ax1.set_xlim(0, 50)

# (b) Mission duration histogram - Elevator
ax2 = axes[0, 1]
ax2.hist(elev_durations, bins=20, color=COLORS['elevator'], alpha=0.7, edgecolor='white')
ax2.axvline(x=M_total/W_elevator, color='red', linestyle='--', linewidth=2, label=f'Nominal: {M_total/W_elevator:.0f} yr')
ax2.axvline(x=elev_mean, color='green', linestyle='-', linewidth=2, label=f'Mean: {elev_mean:.0f} yr')
ax2.set_xlabel('Mission Duration (years)')
ax2.set_ylabel('Frequency')
ax2.set_title('(b) Elevator Mission Duration Distribution')
ax2.legend()
ax2.grid(True, alpha=0.3)

# (c) Cost sensitivity - Elevator
ax3 = axes[1, 0]
ax3.plot(lambda_OD_range * 100, elev_cost_sensitivity, color=COLORS['elevator'], linewidth=2)
ax3.axhline(y=C1_nominal/1e12, color='gray', linestyle='--', alpha=0.7, label='Nominal Cost')
ax3.axvline(x=lambda_OD * 100, color='red', linestyle='--', alpha=0.7, label=f'Baseline: {lambda_OD*100:.0f}%')
ax3.set_xlabel('Degradation Rate $\\lambda_{OD}$ (%/year)')
ax3.set_ylabel('Adjusted Cost (Trillion USD)')
ax3.set_title('(c) Elevator Cost Sensitivity')
ax3.legend()
ax3.grid(True, alpha=0.3)

# (d) Cost sensitivity - Rocket
ax4 = axes[1, 1]
ax4.plot(P_success_range * 100, rocket_cost_sensitivity, color=COLORS['rocket'], linewidth=2)
ax4.axhline(y=C_rocket_nominal/1e12, color='gray', linestyle='--', alpha=0.7, label='Nominal Cost')
ax4.axvline(x=P_success_launch * 100, color='red', linestyle='--', alpha=0.7, label=f'Baseline: {P_success_launch*100:.1f}%')
ax4.set_xlabel('Launch Success Rate (%)')
ax4.set_ylabel('Adjusted Cost (Trillion USD)')
ax4.set_title('(d) Rocket Cost Sensitivity')
ax4.legend()
ax4.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('question2_results/markov_analysis.png', dpi=250, bbox_inches='tight')
plt.savefig('question2_results/markov_analysis.pdf', bbox_inches='tight')
plt.close()
print("\nSaved: markov_analysis.png/pdf")

# Figure 3: Comparative summary
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# (a) Cost comparison bar chart
ax1 = axes[0]
categories = ['Elevator', 'Rocket']
nominal_costs = [C1_nominal/1e12, C_rocket_nominal/1e12]
adjusted_costs = [C1_adjusted/1e12, C_rocket_adjusted/1e12]

x = np.arange(len(categories))
width = 0.35

bars1 = ax1.bar(x - width/2, nominal_costs, width, label='Nominal', color=[COLORS['elevator'], COLORS['rocket']], alpha=0.6)
bars2 = ax1.bar(x + width/2, adjusted_costs, width, label='Reliability-Adjusted', color=[COLORS['elevator'], COLORS['rocket']], alpha=1.0, edgecolor='black')

ax1.set_ylabel('Total Cost (Trillion USD)')
ax1.set_title('Cost Impact of Reliability Factors')
ax1.set_xticks(x)
ax1.set_xticklabels(categories)
ax1.legend()
ax1.grid(True, alpha=0.3, axis='y')

# Add value labels
for bar, val in zip(bars1, nominal_costs):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, f'${val:.2f}T', ha='center', va='bottom', fontsize=10)
for bar, val in zip(bars2, adjusted_costs):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, f'${val:.2f}T', ha='center', va='bottom', fontsize=10)

# (b) Reliability comparison
ax2 = axes[1]
metrics = ['Effective\nCapacity', 'Cost\nIncrease', 'Duration\nExtension']
elev_metrics = [effective_capacity_elev * 100, (C1_adjusted/C1_nominal - 1) * 100, (duration_factor_elev - 1) * 100]
rocket_metrics = [P_success_launch * 100, (C_rocket_adjusted/C_rocket_nominal - 1) * 100, 0]  # Rocket duration is flexible

x = np.arange(len(metrics))
bars1 = ax2.bar(x - width/2, elev_metrics, width, label='Elevator', color=COLORS['elevator'])
bars2 = ax2.bar(x + width/2, rocket_metrics, width, label='Rocket', color=COLORS['rocket'])

ax2.set_ylabel('Percentage (%)')
ax2.set_title('Reliability Performance Metrics')
ax2.set_xticks(x)
ax2.set_xticklabels(metrics)
ax2.legend()
ax2.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('question2_results/reliability_comparison.png', dpi=250, bbox_inches='tight')
plt.savefig('question2_results/reliability_comparison.pdf', bbox_inches='tight')
plt.close()
print("Saved: reliability_comparison.png/pdf")

# ===================== Summary Table =====================
print("\n" + "="*70)
print("SUMMARY: RELIABILITY IMPACT ON TRANSPORTATION SOLUTIONS")
print("="*70)

print("\n┌─────────────────────────────────────────────────────────────────────┐")
print("│                    SPACE ELEVATOR RELIABILITY                       │")
print("├─────────────────────────────────────────────────────────────────────┤")
print(f"│ Steady-state availability:     {pi_elev[0]*100:6.2f}% Operational              │")
print(f"│                                {pi_elev[1]*100:6.2f}% Degraded                 │")
print(f"│                                {pi_elev[2]*100:6.2f}% Failed                   │")
print(f"│ Effective capacity factor:     {effective_capacity_elev*100:6.2f}%                          │")
print(f"│ Cost increase:                 {(C1_adjusted/C1_nominal-1)*100:6.1f}%                          │")
print(f"│ Duration extension:            {(duration_factor_elev-1)*100:6.1f}%                          │")
print("├─────────────────────────────────────────────────────────────────────┤")
print("│                    ROCKET FLEET RELIABILITY                         │")
print("├─────────────────────────────────────────────────────────────────────┤")
print(f"│ Launch success rate:           {P_success_launch*100:6.2f}%                          │")
print(f"│ Fleet availability:            {fleet_availability*100:6.2f}%                          │")
print(f"│ Extra launches needed:         {extra_launches:6.0f}                           │")
print(f"│ Cost increase:                 {(C_rocket_adjusted/C_rocket_nominal-1)*100:6.2f}%                          │")
print("└─────────────────────────────────────────────────────────────────────┘")

print("\n" + "="*70)
print("All analyses complete. Results saved to question2_results/")
print("="*70)
