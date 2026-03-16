
import numpy as np
import matplotlib.pyplot as plt
import os
import matplotlib

# Set style for academic paper
plt.style.use('default')
# Enable Chinese font support & Times New Roman for English
# Priority: Times New Roman -> SimSun (Songti) -> SimHei (Heiti) -> ...
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'SimSun', 'Microsoft YaHei', 'SimHei'] 
plt.rcParams['mathtext.fontset'] = 'stix' # Math font similar to Times
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['xtick.direction'] = 'in'
plt.rcParams['ytick.direction'] = 'in'
plt.rcParams['font.size'] = 18  # Increased base font size
plt.rcParams['axes.titlesize'] = 22
plt.rcParams['axes.labelsize'] = 20
plt.rcParams['xtick.labelsize'] = 18
plt.rcParams['ytick.labelsize'] = 18
plt.rcParams['legend.fontsize'] = 18

SAVE_DIR = r"h:\Projects\MCMICM\2026B\images"
if not os.path.exists(SAVE_DIR):
    os.makedirs(SAVE_DIR)

# --- Constants & Baseline Parameters ---
G = 6.67430e-11
M_E = 5.972e24
R_E = 6371e3
g0 = 9.80665
omega = 2 * np.pi / 86164.0905
R_GEO = (G * M_E / omega**2)**(1/3)
DELTA_PHI_GEO = G * M_E * (1/R_E - 1/R_GEO)

PARAMS = {
    'M_total': 1e11,          # 100 million tons (kg)
    'C_build': 300e9,         # 300 Billion USD (Total for 3 elevators)
    'W_year_base': 537e6,     # 537,000 tons = 5.37e8 kg (Total for 3 elevators)
    'T_return': 100,          # years
    'alpha': 0.4,
    'beta': 0.9,
    'P_elec': 0.2,            # USD/kWh
    'eta_sys': 0.6,
    'delta_v_AM': 2700,       # m/s
    'I_sp': 450,              # s
    'kappa': 0.3,
    'P_prop': 3.0,            # USD/kg
    'C_OTV': 1e9,             # 1 Billion USD
    'N_life': 1000,
    'C_ops': 0.5e6,           # 0.5 Million
    'm_pay': 1e5              # 100 tons = 1e5 kg
}

def calculate_unit_cost(p_local):
    # Phase 1
    c_infra_0 = p_local['C_build'] / (p_local['T_return'] * p_local['W_year_base'])
    c_usage = p_local['alpha'] * c_infra_0
    c_elec = (DELTA_PHI_GEO / (3.6e6 * p_local['eta_sys'])) * p_local['P_elec']
    
    # Phase 2
    exponent = p_local['delta_v_AM'] / (p_local['I_sp'] * g0)
    ratio = (1 + p_local['kappa']) * (np.exp(exponent) - 1)
    c_prop = ratio * p_local['P_prop']
    c_veh = (1 / p_local['m_pay']) * (p_local['C_OTV'] / p_local['N_life'] + p_local['C_ops'])
    c_transit = c_prop + c_veh
    
    return c_infra_0, c_usage, c_elec, c_transit, c_prop, c_veh # Split c_prop and c_veh

# === Plot 1: Mission Duration Analysis ===
def plot_duration_sensitivity():
    # User requested T vs eta curve. 
    # Here eta represents the Effective Utilization Ratio (or Allocation Ratio beta).
    # Since capacity is fixed (cannot be increased), we only show the baseline capacity curve.
    
    etas = np.linspace(0.1, 1.0, 100)
    
    # Baseline total capacity for 3 elevators
    W_total_design = PARAMS['W_year_base'] 
    
    # Calculate Duration T = M_total / (eta * W_design)
    T_years = PARAMS['M_total'] / (etas * W_total_design)
    
    plt.figure(figsize=(10, 6))
    
    plt.plot(etas, T_years, 'b-', linewidth=3, label='Mission Duration')
    
    # Mark specific points
    # Point 1: Full Capacity (eta=1.0)
    t_min = PARAMS['M_total'] / W_total_design
    plt.plot(1.0, t_min, 'ko')
    plt.annotate(f'Min Duration\n({t_min:.1f} yrs)', xy=(1.0, t_min), xytext=(0.85, t_min+40),
                 arrowprops=dict(facecolor='black', shrink=0.05), fontsize=14, fontfamily='serif')

    # Point 2: Current Setting (beta=0.9)
    t_curr = PARAMS['M_total'] / (PARAMS['beta'] * W_total_design)
    plt.plot(PARAMS['beta'], t_curr, 'ro')
    # Moved text to bottom-left to avoid occlusion with the curve
    plt.annotate(f'Current Setting\n($\eta$={PARAMS["beta"]}, {t_curr:.1f} yrs)', 
                 xy=(PARAMS['beta'], t_curr), xytext=(0.72, 110),
                 arrowprops=dict(facecolor='red', shrink=0.05), fontsize=14, fontfamily='serif', color='red')

    # Add reference lines for context
    plt.axhline(y=100, color='gray', linestyle='--', alpha=0.5)
    plt.text(0.15, 105, '100 Years', color='gray', fontsize=12, fontfamily='serif')
    
    plt.xlabel(r'Effective Utilization / Allocation Ratio ($\eta$)', fontsize=16, fontfamily='serif')
    plt.ylabel('Mission Duration $T$ (Years)', fontsize=16, fontfamily='serif')
    plt.title('Relationship between Utilization $\eta$ and Duration $T$', fontsize=18, fontfamily='serif')
    plt.grid(True, which="both", ls="-", alpha=0.3)
    
    # Ensure y-axis doesn't blow up too much for very low eta
    plt.ylim(0, 600) 
    
    plt.tight_layout()

    save_path = os.path.join(SAVE_DIR, 'fig1_mission_duration_eta.png')
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved {save_path}")
    plt.close()

# === Plot 2: Cost Breakdown (Pie Chart) ===
def plot_cost_breakdown():
    c_infra_0, c_usage, c_elec, c_transit, c_prop, c_veh = calculate_unit_cost(PARAMS)
    
    # Data preparation
    labels = ['Amortization\n(Base)', 'Usage Fee\n(Maintenance)', 'Electricity', 
              'Phase 2: Fuel', 'Phase 2: OTV\n(Depreciation)']
    sizes = [c_infra_0, c_usage, c_elec, c_prop, c_veh]
    
    # Professional color palette (Tableau-like muted colors)
    colors = ['#4e79a7', '#f28e2b', '#e15759', '#76b7b2', '#59a14f']

    fig, ax = plt.subplots(figsize=(9, 7))
    
    # Create donut chart
    wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%',
                                    startangle=140, colors=colors, pctdistance=0.85,
                                    explode=(0.05, 0.05, 0.05, 0.05, 0.05), # Consistent separation
                                    textprops={'fontsize': 14, 'family': 'serif'},
                                    wedgeprops={'width': 0.4, 'edgecolor': 'w'}) # width=0.4 makes it a donut
    
    # Center text
    total_cost = sum(sizes)
    ax.text(0, 0, f"Total Unit Cost\n${total_cost:.2f}/kg", ha='center', va='center', 
            fontsize=18, fontfamily='serif', fontweight='bold')
    
    # Improve text styling
    for t in texts:
        t.set_fontfamily('serif')
        t.set_fontsize(14)
        
    for t in autotexts:
        t.set_fontfamily('serif')
        t.set_fontsize(14)
        t.set_color('white') if sum(sizes) > 100 else t.set_color('black') # Simple logic, usually black is safer unless colors are very dark
        t.set_weight('bold')

    ax.set_title('Cost Composition Breakdown (Scheme I)', fontsize=20, fontfamily='serif', pad=20)
    
    # Add a subtle legend to the side if needed, but labels are already there.
    # Let's adjust layout to prevent clipping
    plt.tight_layout()
    
    save_path = os.path.join(SAVE_DIR, 'fig2_cost_breakdown.png')
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved {save_path}")
    plt.close()

# === Plot 3: OTV Parameter Sensitivity ===
def plot_otv_sensitivity():
    # 3a: Sensitivity to N_life
    lifespans = np.arange(10, 2001, 50) # 10 to 2000 missions
    total_costs_life = []
    
    # 3b: Sensitivity to C_OTV (OTV Build Cost)
    otv_costs = np.linspace(0.1e9, 10e9, 50) # 0.1B to 10B
    total_costs_build = []

    # Calculate for Life
    for n in lifespans:
        p_temp = PARAMS.copy()
        p_temp['N_life'] = n
        c_i, c_u, c_e, c_t, _, _ = calculate_unit_cost(p_temp)
        # Total Unit Cost = Phase 1 (Infra+Usage+Elec) + Phase 2 (Transit)
        total_costs_life.append(c_i + c_u + c_e + c_t)

    # Calculate for Build Cost
    for c in otv_costs:
        p_temp = PARAMS.copy()
        p_temp['C_OTV'] = c
        c_i, c_u, c_e, c_t, _, _ = calculate_unit_cost(p_temp)
        total_costs_build.append(c_i + c_u + c_e + c_t)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Subplot 1
    ax1.plot(lifespans, total_costs_life, 'b-', linewidth=3)
    ax1.set_xlabel('OTV Reusability ($N_{life}$)', fontsize=16, fontfamily='serif')
    ax1.set_ylabel('Total Unit Cost ($/kg)', fontsize=16, fontfamily='serif')
    ax1.set_title('Impact of Reusability on Total Cost', fontsize=18, fontfamily='serif')
    ax1.grid(True)
    
    # Baseline point
    base_idx = np.searchsorted(lifespans, 1000)
    base_val = total_costs_life[base_idx]
    ax1.plot(1000, base_val, 'ro') 
    ax1.annotate(f'Baseline\n(${base_val:.1f}/kg)', (1000, base_val), 
                 textcoords="offset points", xytext=(20,20), ha='center',
                 arrowprops=dict(facecolor='red', shrink=0.05), fontsize=14, fontfamily='serif')

    # Subplot 2
    ax2.plot(otv_costs/1e9, total_costs_build, 'g-', linewidth=3)
    ax2.set_xlabel('OTV Manufacture Cost ($Billion)', fontsize=16, fontfamily='serif')
    ax2.set_ylabel('Total Unit Cost ($/kg)', fontsize=16, fontfamily='serif')
    ax2.set_title('Impact of OTV Price on Total Cost', fontsize=18, fontfamily='serif')
    ax2.grid(True)
    
    # Baseline point
    base_idx_2 = np.searchsorted(otv_costs, 1e9)
    base_val_2 = total_costs_build[base_idx_2]
    ax2.plot(1.0, base_val_2, 'ro')
    ax2.annotate(f'Baseline\n(${base_val_2:.1f}/kg)', (1.0, base_val_2), 
                 textcoords="offset points", xytext=(20,20), ha='center',
                 arrowprops=dict(facecolor='red', shrink=0.05), fontsize=14, fontfamily='serif')

    plt.tight_layout()
    save_path = os.path.join(SAVE_DIR, 'fig3_otv_sensitivity.png')
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved {save_path}")
    plt.close()

# === Plot 4: Iso-Cost Contours (Efficiency vs Electricity Price) ===
def plot_elec_sensitivity():
    etas = np.linspace(0.1, 1.0, 100)
    prices = np.linspace(0.05, 0.5, 100) # 0.05 to 0.5 USD/kWh
    X, Y = np.meshgrid(etas, prices)
    
    # Calculate C_elec matrix
    # c_elec = (DELTA_PHI_GEO / (3.6e6 * eta)) * price
    Z = (DELTA_PHI_GEO / (3.6e6 * X)) * Y

    plt.figure(figsize=(8, 6))
    cp = plt.contourf(X, Y, Z, 20, cmap='viridis')
    cbar = plt.colorbar(cp)
    cbar.set_label('Electricity Cost ($/kg)')
    
    # Add Baseline
    plt.plot(PARAMS['eta_sys'], PARAMS['P_elec'], 'r*', markersize=15, label='Baseline')
    
    plt.xlabel(r'System Efficiency ($\eta_{sys}$)')
    plt.ylabel(r'Electricity Price ($P_{elec}$) [USD/kWh]')
    plt.title('Phase 1 Electricity Cost Sensitivity')
    plt.legend()
    
    save_path = os.path.join(SAVE_DIR, 'fig4_elec_sensitivity.png')
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved {save_path}")
    plt.close()

if __name__ == "__main__":
    print("Generating plots...")
    plot_duration_sensitivity()
    plot_cost_breakdown()
    plot_otv_sensitivity()
    plot_elec_sensitivity()
    print("All plots generated.")
