"""
Scheme 3: Hybrid Transportation Cost Analysis
Strategy: Maximize space elevator utilization, supplement with rockets
C_total = C_elevator + C_rocket
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import rcParams
import os

# ===================== Plot Style Configuration =====================
plt.style.use('seaborn-v0_8-whitegrid')
rcParams['font.family'] = 'serif'
rcParams['font.serif'] = ['Times New Roman']
rcParams['mathtext.fontset'] = 'stix'
rcParams['axes.unicode_minus'] = False
rcParams['font.size'] = 13
rcParams['axes.labelsize'] = 14
rcParams['axes.titlesize'] = 15
rcParams['xtick.labelsize'] = 12
rcParams['ytick.labelsize'] = 12
rcParams['legend.fontsize'] = 11
rcParams['figure.dpi'] = 150

COLORS = {
    'elevator': '#2563EB',     # Blue
    'rocket': '#DC2626',       # Red  
    'hybrid': '#059669',       # Green
    'total': '#7C3AED',        # Purple
    'infra': '#D97706',        # Orange
}

# ===================== Mission Parameters =====================
M_total = 1e8  # t, total transport mass (100 million tonnes)

# ===================== Scheme 1: Space Elevator Parameters =====================
# (Consistent with paper_new.md Scheme 1)
W_year = 3 * 179000  # t/yr, 3 elevators total capacity
beta = 0.9  # lunar mission allocation ratio
W_elevator = beta * W_year  # t/yr, effective elevator capacity for lunar mission

# Elevator cost parameters
C_build = 300e9  # USD, total construction cost ($300B)
T_return = 100  # years, payback period
C_infra_0 = C_build / (T_return * W_year)  # USD/t, unit amortization cost
alpha = 0.4  # facility usage fee ratio
C_usage = alpha * C_infra_0  # USD/t

# Electricity cost
G = 6.674e-11  # gravitational constant
M_E = 5.972e24  # kg, Earth mass
R_E = 6.378e6  # m, Earth radius
R_GEO = 4.2164e7  # m, GEO radius
delta_phi_GEO = G * M_E * (1/R_E - 1/R_GEO)  # J/kg
eta_sys = 0.6  # system efficiency
P_elec = 0.2  # USD/kWh
# C_elec in USD/kg, then convert to USD/t
C_elec_kg = delta_phi_GEO / (3.6e6 * eta_sys) * P_elec  # USD/kg
C_elec = C_elec_kg * 1000  # USD/t

# OTV transit cost (Apex to Moon) - 与方案一保持一致
I_sp_otv = 450  # s
g0 = 9.8  # m/s^2
delta_v_AM = 2700  # m/s
kappa_otv = 0.3  # OTV structural coefficient
C_OTV = 1e9  # USD, OTV unit cost
N_life_otv = 1000  # OTV reuse lifetime
C_ops_otv = 0.5e6  # USD, per-mission ops cost
m_pay_otv = 1e5  # kg, OTV payload per mission (100 tonnes)

# Propellant cost (方案一使用地面价格，因为电梯运输推进剂成本很低)
P_prop = 3.0  # USD/kg (ground price, elevator transport cost negligible)
prop_ratio = (1 + kappa_otv) * (np.exp(delta_v_AM / (I_sp_otv * g0)) - 1)
C_prop = prop_ratio * P_prop  # USD/kg payload

# OTV depreciation + ops (per kg of payload)
C_veh = (C_OTV / N_life_otv + C_ops_otv) / m_pay_otv  # USD/kg

C_transit = C_prop + C_veh  # USD/kg
C_transit_t = C_transit * 1000  # USD/t

# Total elevator variable cost (all in USD/t for consistency)
c_elev_var_t = C_usage + C_elec + C_transit_t  # USD/t
c_elev_var = c_elev_var_t / 1000  # USD/kg for display

print("="*70)
print("SCHEME 1 (ELEVATOR) PARAMETERS")
print("="*70)
print(f"Effective elevator capacity: {W_elevator:,.0f} t/yr")
print(f"Unit amortization cost C_infra_0: ${C_infra_0/1000:.2f}/kg")
print(f"Unit usage fee C_usage: ${C_usage/1000:.2f}/kg")
print(f"Unit electricity cost C_elec: ${C_elec/1000:.2f}/kg")
print(f"Unit transit cost C_transit: ${C_transit:.2f}/kg")
print(f"Total variable cost: ${c_elev_var:.2f}/kg")
print(f"Expected total unit cost (with amortization): ~$28.1/kg")

# Elevator-only mission duration
T_elevator_only = M_total / W_elevator
print(f"\nElevator-only duration: {T_elevator_only:.1f} years")

# ===================== Scheme 2: Rocket Parameters =====================
# (Consistent with scheme2_cost_analysis.py)
I_sp = 350  # s
v_e = I_sp * g0  # m/s
delta_v_eff = 7500  # m/s, effective single-stage delta-v

m_base = 125  # t, baseline payload
m_dry = 100  # t, dry mass
kappa = m_dry / m_base
m_pay_avg = 122.96  # t, weighted average payload

# Economic parameters (2050 mature technology, consistent with scheme2)
P_fuel = 400  # USD/t
lambda_fuel = (1 + kappa) * (np.exp(delta_v_eff / v_e) - 1)
C_fuel_per_launch = lambda_fuel * m_pay_avg * P_fuel

C_rocket_build = 500e6  # USD
N_life = 80
C_ops = 3e6  # USD
C_hw_per_launch = C_rocket_build / N_life + C_ops
c_flight = C_fuel_per_launch + C_hw_per_launch

L_pad = 52  # launches/year per pad
C_pad = 1e9  # USD per pad

print("\n" + "="*70)
print("SCHEME 2 (ROCKET) PARAMETERS")
print("="*70)
print(f"Weighted avg payload: {m_pay_avg:.2f} t")
print(f"Propellant mass ratio: {lambda_fuel:.2f}")
print(f"Cost per launch: ${c_flight/1e6:.2f}M")
print(f"Unit transport cost (DOC only): ${c_flight/m_pay_avg:.2f}/t")

# ===================== Scheme 3: Hybrid Cost Function =====================
def hybrid_cost(T_target):
    """
    Calculate hybrid scheme cost for given target duration
    Returns: (C_elevator, C_rocket, C_total, M_elevator, M_rocket, N_rocket, N_pad, gamma)
    """
    # Elevator transport volume (maximize utilization)
    M_elevator = min(M_total, W_elevator * T_target)
    
    # Rocket transport volume (supplement)
    M_rocket = M_total - M_elevator
    
    # Mixing ratio
    gamma = M_elevator / M_total
    
    # === Elevator cost ===
    # Variable cost (c_elev_var_t is USD/t, M_elevator is t)
    C_elev_var = M_elevator * c_elev_var_t
    
    # Capital amortization (only within payback period)
    # C_infra_0 is USD/t
    M_paid = min(M_elevator, W_elevator * T_return)
    C_elev_cap = M_paid * C_infra_0
    
    C_elevator = C_elev_var + C_elev_cap
    
    # === Rocket cost ===
    if M_rocket > 0:
        N_rocket = M_rocket / m_pay_avg
        
        # Direct operating cost
        C_rocket_DOC = N_rocket * c_flight
        
        # Infrastructure cost
        N_pad = np.ceil(N_rocket / (T_target * L_pad))
        C_rocket_infra = N_pad * C_pad
        
        C_rocket = C_rocket_DOC + C_rocket_infra
    else:
        N_rocket = 0
        N_pad = 0
        C_rocket = 0
    
    C_total = C_elevator + C_rocket
    
    return {
        'C_elevator': C_elevator,
        'C_rocket': C_rocket,
        'C_total': C_total,
        'M_elevator': M_elevator,
        'M_rocket': M_rocket,
        'N_rocket': N_rocket,
        'N_pad': N_pad,
        'gamma': gamma
    }

# ===================== Compute Results =====================
T_range = np.arange(10, 251, 1)

results = []
for T in T_range:
    r = hybrid_cost(T)
    r['T'] = T
    results.append(r)

# Convert to arrays
T_arr = np.array([r['T'] for r in results])
C_elev_arr = np.array([r['C_elevator'] for r in results]) / 1e12
C_rocket_arr = np.array([r['C_rocket'] for r in results]) / 1e12
C_total_arr = np.array([r['C_total'] for r in results]) / 1e12
M_elev_arr = np.array([r['M_elevator'] for r in results]) / 1e6  # million tonnes
M_rocket_arr = np.array([r['M_rocket'] for r in results]) / 1e6
gamma_arr = np.array([r['gamma'] for r in results]) * 100  # percentage
N_pad_arr = np.array([r['N_pad'] for r in results])

# Scheme 1 and 2 reference costs
C_scheme1 = 2.81  # Trillion USD (from paper)
C_scheme2_arr = np.array([3.68 + 0.4 * (N_pad * C_pad / 1e12) for N_pad in 
                          [np.ceil(813273 / (T * L_pad)) for T in T_range]])
# Recalculate Scheme 2 properly
def scheme2_cost(T):
    N_total = M_total / m_pay_avg
    C_fixed = N_total * c_flight
    N_pad = np.ceil(N_total / (T * L_pad))
    C_infra = N_pad * C_pad
    return (C_fixed + C_infra) / 1e12

C_scheme2_arr = np.array([scheme2_cost(T) for T in T_range])

# ===================== Plotting =====================
fig, axes = plt.subplots(2, 3, figsize=(15, 9))
fig.suptitle('Scheme 3: Hybrid Transportation Cost-Duration Analysis', 
             fontsize=16, fontweight='bold', y=0.98)

# Plot 1: Total Cost Comparison (All 3 Schemes)
ax1 = axes[0, 0]
ax1.axhline(y=C_scheme1, color=COLORS['elevator'], linestyle='--', 
            linewidth=2, label=f'Scheme 1 (Elevator): ${C_scheme1:.2f}T', zorder=2)
ax1.plot(T_arr, C_scheme2_arr, color=COLORS['rocket'], linestyle=':', 
         linewidth=2, label='Scheme 2 (Rocket)', zorder=2)
ax1.plot(T_arr, C_total_arr, color=COLORS['hybrid'], linewidth=2.5, 
         label='Scheme 3 (Hybrid)', zorder=3)
ax1.axvline(x=T_elevator_only, color='gray', linestyle='-.', alpha=0.7, 
            label=f'$T_{{elevator}}={T_elevator_only:.0f}$ yr')
ax1.set_xlabel('Project Duration $T$ (years)')
ax1.set_ylabel('Total Cost (Trillion USD)')
ax1.set_title('(a) Cost Comparison: All Schemes', fontweight='bold')
ax1.legend(loc='upper right', framealpha=0.95, fontsize=10)
ax1.set_xlim(10, 250)
ax1.set_ylim(2, 11)

# Plot 2: Hybrid Cost Breakdown
ax2 = axes[0, 1]
ax2.stackplot(T_arr, C_elev_arr, C_rocket_arr,
              labels=['Elevator Cost', 'Rocket Cost'],
              colors=[COLORS['elevator'], COLORS['rocket']], alpha=0.75)
ax2.axvline(x=T_elevator_only, color='gray', linestyle='-.', alpha=0.7)
ax2.set_xlabel('Project Duration $T$ (years)')
ax2.set_ylabel('Cost (Trillion USD)')
ax2.set_title('(b) Hybrid Cost Structure', fontweight='bold')
ax2.legend(loc='upper right', framealpha=0.95)
ax2.set_xlim(10, 250)

# Plot 3: Transport Volume Allocation
ax3 = axes[0, 2]
ax3.stackplot(T_arr, M_elev_arr, M_rocket_arr,
              labels=['Elevator Transport', 'Rocket Transport'],
              colors=[COLORS['elevator'], COLORS['rocket']], alpha=0.75)
ax3.axhline(y=100, color='black', linestyle='-', linewidth=1, alpha=0.5)
ax3.axvline(x=T_elevator_only, color='gray', linestyle='-.', alpha=0.7)
ax3.set_xlabel('Project Duration $T$ (years)')
ax3.set_ylabel('Transport Volume (Million tonnes)')
ax3.set_title('(c) Volume Allocation', fontweight='bold')
ax3.legend(loc='right', framealpha=0.95)
ax3.set_xlim(10, 250)
ax3.set_ylim(0, 105)

# Plot 4: Elevator Utilization Ratio
ax4 = axes[1, 0]
ax4.plot(T_arr, gamma_arr, color=COLORS['elevator'], linewidth=2.5)
ax4.fill_between(T_arr, 0, gamma_arr, alpha=0.2, color=COLORS['elevator'])
ax4.axvline(x=T_elevator_only, color='gray', linestyle='-.', alpha=0.7)
ax4.axhline(y=100, color='black', linestyle=':', alpha=0.5)
ax4.set_xlabel('Project Duration $T$ (years)')
ax4.set_ylabel('Elevator Share $\\gamma$ (%)')
ax4.set_title('(d) Elevator Utilization Ratio', fontweight='bold')
ax4.set_xlim(10, 250)
ax4.set_ylim(0, 105)

# Plot 5: Required Launch Pads (Rocket component)
ax5 = axes[1, 1]
ax5.plot(T_arr, N_pad_arr, color=COLORS['rocket'], linewidth=2.5)
ax5.fill_between(T_arr, 0, N_pad_arr, alpha=0.2, color=COLORS['rocket'])
ax5.axvline(x=T_elevator_only, color='gray', linestyle='-.', alpha=0.7)
ax5.set_xlabel('Project Duration $T$ (years)')
ax5.set_ylabel('Number of Launch Pads')
ax5.set_title('(e) Required Rocket Infrastructure', fontweight='bold')
ax5.set_xlim(10, 250)
ax5.set_ylim(bottom=0)

# Plot 6: Unit Cost vs Duration
unit_cost_arr = C_total_arr * 1e12 / M_total  # USD/t
unit_cost_s1 = C_scheme1 * 1e12 / M_total
unit_cost_s2_arr = C_scheme2_arr * 1e12 / M_total

ax6 = axes[1, 2]
ax6.axhline(y=unit_cost_s1, color=COLORS['elevator'], linestyle='--', 
            linewidth=2, label='Scheme 1')
ax6.plot(T_arr, unit_cost_s2_arr, color=COLORS['rocket'], linestyle=':', 
         linewidth=2, label='Scheme 2')
ax6.plot(T_arr, unit_cost_arr, color=COLORS['hybrid'], linewidth=2.5, 
         label='Scheme 3')
ax6.axvline(x=T_elevator_only, color='gray', linestyle='-.', alpha=0.7)
ax6.set_xlabel('Project Duration $T$ (years)')
ax6.set_ylabel('Unit Cost (USD/tonne)')
ax6.set_title('(f) Per-Tonne Transport Cost', fontweight='bold')
ax6.legend(loc='upper right', framealpha=0.95)
ax6.set_xlim(10, 250)
ax6.set_ylim(25000, 100000)

plt.tight_layout(rect=[0, 0, 1, 0.96])

# Save figures
os.makedirs('scheme3_results', exist_ok=True)
plt.savefig('scheme3_results/hybrid_analysis.png', dpi=200, bbox_inches='tight',
            facecolor='white', edgecolor='none')
plt.savefig('scheme3_results/hybrid_analysis.pdf', bbox_inches='tight',
            facecolor='white', edgecolor='none')
plt.close()
print("\nFigures saved.")

# ===================== Output Summary =====================
print("\n" + "="*70)
print("SCHEME 3: HYBRID COST-DURATION RESULTS")
print("="*70)
print(f"{'Duration':<10} {'Total':<12} {'Elevator':<12} {'Rocket':<12} {'γ':<8} {'Pads':<8} {'Rocket Mass':<12}")
print(f"{'(years)':<10} {'(T USD)':<12} {'(T USD)':<12} {'(T USD)':<12} {'(%)':<8} {'(#)':<8} {'(Mt)':<12}")
print("-"*70)

key_durations = [10, 20, 30, 50, 75, 100, 150, 207, 250]
for T in key_durations:
    r = hybrid_cost(T)
    print(f"{T:<10} {r['C_total']/1e12:<12.3f} {r['C_elevator']/1e12:<12.3f} "
          f"{r['C_rocket']/1e12:<12.3f} {r['gamma']*100:<8.1f} {r['N_pad']:<8.0f} "
          f"{r['M_rocket']/1e6:<12.2f}")

# ===================== Key Insights =====================
print("\n" + "="*70)
print("KEY INSIGHTS")
print("="*70)

# Find break-even point with Scheme 2
for T in range(10, 250):
    if hybrid_cost(T)['C_total'] < scheme2_cost(T) * 1e12:
        print(f"Hybrid beats pure rocket at T >= {T} years")
        break

# Cost at T=50 years
r50 = hybrid_cost(50)
print(f"\nAt T=50 years:")
print(f"  Total cost: ${r50['C_total']/1e12:.3f}T")
print(f"  Elevator share: {r50['gamma']*100:.1f}%")
print(f"  Elevator volume: {r50['M_elevator']/1e6:.1f} Mt")
print(f"  Rocket volume: {r50['M_rocket']/1e6:.1f} Mt")
print(f"  Rocket launches: {r50['N_rocket']:,.0f}")
print(f"  Launch pads needed: {r50['N_pad']:.0f}")

# Cost at T=100 years  
r100 = hybrid_cost(100)
print(f"\nAt T=100 years:")
print(f"  Total cost: ${r100['C_total']/1e12:.3f}T")
print(f"  Elevator share: {r100['gamma']*100:.1f}%")
print(f"  Savings vs Scheme 2: ${(scheme2_cost(100)*1e12 - r100['C_total'])/1e12:.3f}T")

# At elevator-only threshold
r207 = hybrid_cost(207)
print(f"\nAt T={T_elevator_only:.0f} years (elevator-only threshold):")
print(f"  Total cost: ${r207['C_total']/1e12:.3f}T")
print(f"  This equals Scheme 1 cost: ${C_scheme1}T")

# ===================== Save Data =====================
import csv
with open('scheme3_results/hybrid_data.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['Duration(yr)', 'Total($T)', 'Elevator($T)', 'Rocket($T)', 
                     'Gamma(%)', 'Pads', 'M_elevator(Mt)', 'M_rocket(Mt)'])
    for r in results:
        writer.writerow([
            r['T'],
            r['C_total']/1e12,
            r['C_elevator']/1e12,
            r['C_rocket']/1e12,
            r['gamma']*100,
            r['N_pad'],
            r['M_elevator']/1e6,
            r['M_rocket']/1e6
        ])

print("\nData saved to scheme3_results/hybrid_data.csv")
print("Figures saved to scheme3_results/hybrid_analysis.png/pdf")
