"""
Question 2: Reliability Analysis for Lunar Transportation Systems
Streamlined version with high information density

- Coriolis force effects on space elevator tether
- Markov chain reliability model for rockets and elevators
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import expm
import os
import sys

# 导入统一配色配置
sys.path.insert(0, 'h:/Projects/MCMICM/2026B')
from plot_config import COLORS, PALETTE, setup_plot_style

# 设置绘图样式
setup_plot_style('paper')

os.makedirs('question2_results', exist_ok=True)

print("="*70)
print("Question 2: Reliability Analysis")
print("="*70)

# ===================== Physical Constants =====================
G = 6.674e-11       # Gravitational constant (m³/kg/s²)
M_E = 5.972e24      # Earth mass (kg)
R_E = 6.371e6       # Earth radius (m)
omega_E = 7.2921e-5 # Earth rotation rate (rad/s) - sidereal
R_GEO = 42164e3     # GEO radius (m)
R_apex = 100000e3   # Apex anchor distance (m)

# Tether properties (CNT composite)
rho_tether = 1300   # Density (kg/m³)
A_tether = 1e-4     # Equivalent cross-section (m²)
mu_tether = rho_tether * A_tether  # Linear mass density
L_tether = R_apex - R_E  # Total length

# Climber properties
m_climber = 20000   # Mass (kg) - 20 tons
v_climber = 200     # Climbing speed (m/s)

# ===================== PART 1: Coriolis Force Analysis =====================
print("\n--- Part 1: Coriolis Force Analysis ---")

def coriolis_acceleration(v_r):
    """Calculate Coriolis acceleration for radial motion"""
    return 2 * omega_E * v_r

def gravity_at_radius(r):
    """Gravitational acceleration at radius r"""
    return G * M_E / r**2

def centripetal_at_radius(r):
    """Centripetal acceleration at radius r"""
    return omega_E**2 * r

def tether_tension(r, T_base=5e7):
    """Simplified tension profile along tether"""
    if r <= R_GEO:
        return T_base * (0.5 + 0.5 * (r - R_E) / (R_GEO - R_E))
    else:
        return T_base * (1.0 + 0.5 * (r - R_GEO) / (R_apex - R_GEO))

# Calculate profiles
r_array = np.linspace(R_E, R_apex, 500)
h_km = (r_array - R_E) / 1e3  # Height in km

a_cor = coriolis_acceleration(v_climber)  # Constant
F_cor = m_climber * a_cor

a_grav = np.array([gravity_at_radius(r) for r in r_array])
a_cent = np.array([centripetal_at_radius(r) for r in r_array])
tension = np.array([tether_tension(r) for r in r_array])

# Lateral deflection per 10km segment
L_segment = 10000  # m
deflection = F_cor * L_segment / (2 * tension)

print(f"Coriolis acceleration: {a_cor*1000:.3f} mm/s²")
print(f"Coriolis force: {F_cor/1000:.3f} kN")
print(f"Max deflection per 10km: {np.max(deflection):.3f} m")

# ===================== Figure 1: Tether Dynamics (精简为1行2列) =====================
fig1, axes = plt.subplots(1, 2, figsize=(14, 5))

# (a) 加速度对比
ax1 = axes[0]
# 填充区域增强视觉效果
ax1.fill_between(h_km/1e3, 1e-4, a_grav, alpha=0.2, color=PALETTE['lavender'])
ax1.fill_between(h_km/1e3, 1e-4, a_cent, alpha=0.2, color=PALETTE['coral_light'])

ax1.semilogy(h_km/1e3, a_grav, '-', color=PALETTE['purple_light'], 
             label='Gravitational $g(r)=GM_E/r^2$', linewidth=3)
ax1.semilogy(h_km/1e3, a_cent, '-', color=PALETTE['coral'], 
             label='Centripetal $a_c=\\omega^2 r$', linewidth=3)
ax1.axhline(y=a_cor, color=PALETTE['rose'], linestyle='--', linewidth=2.5, 
            label=f'Coriolis $a_{{Cor}}$ = {a_cor*1e3:.1f} mm/s²')

# GEO标注
geo_alt = (R_GEO-R_E)/1e6
ax1.axvline(x=geo_alt, color=COLORS['dark'], linestyle=':', alpha=0.7, linewidth=2)
ax1.annotate('GEO\n(35,786 km)', xy=(geo_alt, 0.3), xytext=(geo_alt+8, 0.15),
             fontsize=14, ha='left', color=COLORS['dark'],
             arrowprops=dict(arrowstyle='->', color=COLORS['dark'], lw=1.5))

# 标注交点（重力=离心力）
ax1.scatter([geo_alt], [a_grav[np.argmin(np.abs(h_km/1e3 - geo_alt))]], 
            s=120, color=PALETTE['rose'], zorder=5, edgecolor='white', linewidth=2)

ax1.set_xlabel('Altitude (×10³ km)')
ax1.set_ylabel('Acceleration (m/s²)')
ax1.set_title('(a) Acceleration Components Along Tether')
ax1.legend(loc='upper right', framealpha=0.95, fontsize=15)
ax1.set_xlim([0, 95])
ax1.set_ylim([1e-4, 15])
ax1.grid(True, alpha=0.3)

# (b) 张力 + 挠度（双Y轴）
ax2 = axes[1]
ax2.fill_between(h_km/1e3, 0, tension/1e6, alpha=0.35, color=PALETTE['lavender'])
ln1 = ax2.plot(h_km/1e3, tension/1e6, '-', color=PALETTE['purple_light'], linewidth=3, label='Tether Tension')
ax2.set_xlabel('Altitude (×10³ km)')
ax2.set_ylabel('Tether Tension (MN)', color=PALETTE['purple_light'], fontsize=18)
ax2.tick_params(axis='y', labelcolor=PALETTE['purple_light'])
ax2.set_xlim([0, 95])
ax2.set_ylim([0, 85])

# GEO标注
ax2.axvline(x=geo_alt, color=COLORS['dark'], linestyle=':', alpha=0.7, linewidth=2)
ax2.text(geo_alt+2, 75, 'GEO', fontsize=14, color=COLORS['dark'])

ax2b = ax2.twinx()
ax2b.fill_between(h_km/1e3, 0, deflection*100, alpha=0.35, color=PALETTE['coral_light'])
ln2 = ax2b.plot(h_km/1e3, deflection*100, '-', color=PALETTE['coral'], linewidth=3, label='Lateral Deflection')
ax2b.set_ylabel('Coriolis Deflection (cm/10km)', color=PALETTE['coral'], fontsize=18)
ax2b.tick_params(axis='y', labelcolor=PALETTE['coral'])
ax2b.set_ylim([0, 15])

# 标注最大挠度
max_defl_idx = np.argmax(deflection)
max_defl_alt = h_km[max_defl_idx]/1e3
max_defl_val = deflection[max_defl_idx]*100
ax2b.scatter([max_defl_alt], [max_defl_val], s=100, color=PALETTE['coral'], 
             zorder=5, edgecolor='white', linewidth=2)
ax2b.annotate(f'Max: {max_defl_val:.1f} cm', xy=(max_defl_alt, max_defl_val), 
              xytext=(max_defl_alt-15, max_defl_val+1.5), fontsize=14, color=PALETTE['coral'],
              arrowprops=dict(arrowstyle='->', color=PALETTE['coral'], lw=1.5))

# 合并图例
lns = ln1 + ln2
labs = [l.get_label() for l in lns]
ax2.legend(lns, labs, loc='upper left', framealpha=0.95, fontsize=15)
ax2.set_title('(b) Tension & Coriolis-Induced Deflection')
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('question2_results/fig1_coriolis_analysis.png', bbox_inches='tight', facecolor='white', dpi=200)
plt.savefig('question2_results/fig1_coriolis_analysis.pdf', bbox_inches='tight')
plt.close()
print("Saved: fig1_coriolis_analysis.png/pdf")

# ===================== Vibration Mode Analysis =====================
print("\n--- Tether Vibration Modes ---")

def natural_frequency(n, L, T, mu):
    """nth mode natural frequency of tensioned string"""
    return n / (2 * L) * np.sqrt(T / mu)

T_avg = 5e7  # Average tension (N)
modes = np.arange(1, 6)
frequencies = np.array([natural_frequency(n, L_tether, T_avg, mu_tether) for n in modes])
periods_hours = 1 / frequencies / 3600

print("Natural oscillation modes:")
for n, f, T_hr in zip(modes, frequencies, periods_hours):
    print(f"  Mode {n}: f = {f*1e3:.4f} mHz, Period = {T_hr:.2f} hours")

# ===================== PART 2: Markov Chain Reliability Model =====================
print("\n--- Part 2: Markov Chain Reliability Analysis ---")

# Elevator Markov model
# States: 0=Operational, 1=Degraded, 2=Failed
lambda_OD = 0.05   # Operational → Degraded (per year)
lambda_OF = 0.005  # Operational → Failed  
lambda_DF = 0.10   # Degraded → Failed
mu_DO = 0.50       # Degraded → Operational
mu_FO = 0.10       # Failed → Operational

Q_elev = np.array([
    [-(lambda_OD + lambda_OF), lambda_OD, lambda_OF],
    [mu_DO, -(mu_DO + lambda_DF), lambda_DF],
    [mu_FO, 0, -mu_FO]
])

def steady_state(Q):
    """Compute steady-state distribution"""
    n = Q.shape[0]
    A = np.vstack([Q.T, np.ones(n)])
    b = np.zeros(n + 1)
    b[-1] = 1
    pi = np.linalg.lstsq(A, b, rcond=None)[0]
    return pi

pi_elev = steady_state(Q_elev)
eff_capacity_elev = pi_elev[0] * 1.0 + pi_elev[1] * 0.5 + pi_elev[2] * 0.0

print(f"\nElevator Steady-State Distribution:")
print(f"  P(Operational): {pi_elev[0]:.2%}")
print(f"  P(Degraded):    {pi_elev[1]:.2%}")
print(f"  P(Failed):      {pi_elev[2]:.2%}")
print(f"  Effective Capacity: {eff_capacity_elev:.2%}")

# State evolution over time
def state_evolution(Q, p0, t_array):
    """Calculate state probabilities over time"""
    results = []
    for t in t_array:
        P_t = expm(Q * t)
        p_t = p0 @ P_t
        results.append(p_t)
    return np.array(results)

t_years = np.linspace(0, 50, 200)
p0 = np.array([1.0, 0.0, 0.0])  # Start operational
p_evol = state_evolution(Q_elev, p0, t_years)

# Rocket system parameters
P_launch_success = 0.985
fleet_availability = 0.85
eff_capacity_rocket = P_launch_success * fleet_availability

print(f"\nRocket System:")
print(f"  Launch Success Rate: {P_launch_success:.1%}")
print(f"  Fleet Availability:  {fleet_availability:.1%}")
print(f"  Effective Capacity:  {eff_capacity_rocket:.2%}")

# ===================== Monte Carlo Simulation =====================
print("\n--- Monte Carlo Mission Simulation ---")
np.random.seed(42)

def simulate_elevator_mission(M_total, W_year, Q, n_sims=500):
    """Monte Carlo simulation for elevator mission"""
    completion_times = []
    
    for _ in range(n_sims):
        M_delivered = 0
        state = 0
        year = 0
        dt = 1/12  # Monthly timestep
        
        while M_delivered < M_total and year < 500:
            # Capacity based on state
            capacity = [1.0, 0.5, 0.0][state]
            M_delivered += W_year * capacity * dt
            
            # State transition
            P_trans = expm(Q * dt)
            state = np.random.choice([0, 1, 2], p=P_trans[state])
            year += dt
        
        completion_times.append(year)
    
    return np.array(completion_times)

# Run simulations
M_total_sim = 1e11  # 100 million tons in kg
W_year_elev = 0.9 * 3 * 179000 * 1000  # kg/year (3 elevators, 90% allocation)
T_nominal_elev = M_total_sim / W_year_elev

print(f"Nominal elevator duration: {T_nominal_elev:.1f} years")

# Run simulation
elev_times = simulate_elevator_mission(M_total_sim, W_year_elev, Q_elev, n_sims=300)
print(f"Elevator mission - Mean: {np.mean(elev_times):.1f} years, Std: {np.std(elev_times):.1f} years")
print(f"Elevator mission - 95% CI: [{np.percentile(elev_times, 2.5):.1f}, {np.percentile(elev_times, 97.5):.1f}] years")

# ===================== Figure 2: Reliability & Cost Impact (综合图) =====================
fig2, axes = plt.subplots(2, 2, figsize=(12, 9))

# (a) 状态概率演化
ax1 = axes[0, 0]
ax1.fill_between(t_years, 0, p_evol[:, 0], alpha=0.3, color=PALETTE['lavender'])
ax1.fill_between(t_years, 0, p_evol[:, 1], alpha=0.3, color=PALETTE['coral_light'])
ax1.fill_between(t_years, 0, p_evol[:, 2], alpha=0.3, color=PALETTE['rose'])
ax1.plot(t_years, p_evol[:, 0], '-', color=PALETTE['purple_light'], linewidth=2.5, label=f'Operational → {pi_elev[0]:.1%}')
ax1.plot(t_years, p_evol[:, 1], '-', color=PALETTE['coral'], linewidth=2.5, label=f'Degraded → {pi_elev[1]:.1%}')
ax1.plot(t_years, p_evol[:, 2], '-', color=PALETTE['rose'], linewidth=2.5, label=f'Failed → {pi_elev[2]:.1%}')
# 稳态虚线
for pi_val, color in zip(pi_elev, [PALETTE['purple_light'], PALETTE['coral'], PALETTE['rose']]):
    ax1.axhline(y=pi_val, color=color, linestyle=':', alpha=0.6, linewidth=1.5)
ax1.set_xlabel('Time (years)')
ax1.set_ylabel('Probability')
ax1.set_title('(a) Elevator State Probability Evolution')
ax1.legend(loc='right', framealpha=0.95, fontsize=14)
ax1.set_xlim([0, 50])
ax1.set_ylim([0, 1.05])
ax1.grid(True, alpha=0.3)

# (b) 有效运力因子对比（水平条形图）
ax2 = axes[0, 1]
systems = ['Elevator\n(Markov)', 'Rocket\n(Binomial)']
capacities = [eff_capacity_elev * 100, eff_capacity_rocket * 100]
colors = [PALETTE['purple_light'], PALETTE['coral']]

bars = ax2.barh(systems, capacities, color=colors, alpha=0.7, edgecolor='white', linewidth=2, height=0.5)
# 在条形右侧标注数值
for bar, val in zip(bars, capacities):
    ax2.text(val + 1.5, bar.get_y() + bar.get_height()/2, 
             f'{val:.1f}%', ha='left', va='center', fontsize=18, fontweight='bold')
# 添加100%参考线
ax2.axvline(x=100, color=COLORS['dark'], linestyle='--', alpha=0.5, linewidth=1.5)
ax2.set_xlabel('Long-Term Effective Capacity (%)')
ax2.set_title('(b) System Effective Capacity')
ax2.set_xlim([0, 110])
ax2.grid(True, alpha=0.3, axis='x')

# (c) 蒙特卡洛结果 - 电梯工期分布
ax3 = axes[1, 0]
ax3.hist(elev_times, bins=25, density=True, alpha=0.6, color=PALETTE['lavender'], 
         edgecolor=PALETTE['purple_light'], linewidth=1.5, label='Simulated Distribution')
ax3.axvline(x=T_nominal_elev, color=PALETTE['purple_light'], linestyle='--', linewidth=2.5, 
            label=f'Nominal: {T_nominal_elev:.0f} yr')
ax3.axvline(x=np.mean(elev_times), color=PALETTE['rose'], linestyle='-', linewidth=2.5, 
            label=f'Mean: {np.mean(elev_times):.0f} yr (+{(np.mean(elev_times)/T_nominal_elev-1)*100:.1f}%)')
# 95% CI 区域
ci_low, ci_high = np.percentile(elev_times, [2.5, 97.5])
ax3.axvspan(ci_low, ci_high, alpha=0.15, color=PALETTE['coral'], label=f'95% CI: [{ci_low:.0f}, {ci_high:.0f}]')
ax3.set_xlabel('Mission Completion Time (years)')
ax3.set_ylabel('Probability Density')
ax3.set_title('(c) Elevator Mission Duration (Monte Carlo)')
ax3.legend(loc='upper right', framealpha=0.95, fontsize=13)
ax3.grid(True, alpha=0.3)

# (d) 成本修正对比（分组柱状图）
ax4 = axes[1, 1]
# 成本计算
C1_nominal = 2.81
C2_nominal = 8.09  # 固定运营成本
C3_nominal = 5.76  # 混合方案 T=100yr

k_elev = 1 / eff_capacity_elev  # 约1.168
C1_adj = C1_nominal * k_elev

# 火箭：补发失败任务
k_rocket = 1 / P_launch_success  # 约1.015
C2_adj = C2_nominal * k_rocket

# 混合方案：电梯损失由火箭补齐
C3_adj = 7.11  # 已在论文中计算

schemes = ['Scheme 1\n(Elevator)', 'Scheme 2\n(Rocket)', 'Scheme 3\n(Hybrid)']
nominal = [C1_nominal, C2_nominal, C3_nominal]
adjusted = [C1_adj, C2_adj, C3_adj]
increases = [(a/n-1)*100 for a, n in zip(adjusted, nominal)]

x = np.arange(len(schemes))
width = 0.35

bars1 = ax4.bar(x - width/2, nominal, width, label='Nominal', 
                color=PALETTE['lavender'], edgecolor='white', linewidth=2)
bars2 = ax4.bar(x + width/2, adjusted, width, label='Reliability-Adjusted', 
                color=PALETTE['coral'], edgecolor='white', linewidth=2)

# 标注数值和增幅
for bar, val in zip(bars1, nominal):
    ax4.text(bar.get_x() + bar.get_width()/2, val + 0.15, 
             f'${val:.2f}T', ha='center', va='bottom', fontsize=14)
for bar, val, inc in zip(bars2, adjusted, increases):
    ax4.text(bar.get_x() + bar.get_width()/2, val + 0.15, 
             f'${val:.2f}T\n(+{inc:.1f}%)', ha='center', va='bottom', fontsize=14, fontweight='bold')

ax4.set_ylabel('Total Mission Cost (Trillion USD)')
ax4.set_xticks(x)
ax4.set_xticklabels(schemes)
ax4.legend(loc='upper left', framealpha=0.95)
ax4.set_ylim([0, 10])
ax4.set_title('(d) Reliability Impact on Cost')
ax4.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('question2_results/fig2_reliability_cost.png', bbox_inches='tight', facecolor='white', dpi=200)
plt.savefig('question2_results/fig2_reliability_cost.pdf', bbox_inches='tight')
plt.close()
print("Saved: fig2_reliability_cost.png/pdf")

# ===================== Summary =====================
print("\n" + "="*70)
print("Summary of Question 2 Analysis")
print("="*70)
print(f"\n1. Coriolis Force Effects:")
print(f"   - Coriolis acceleration: {a_cor*1e3:.2f} mm/s² (constant)")
print(f"   - Maximum lateral deflection: {np.max(deflection)*100:.1f} cm per 10km segment")
print(f"   - Tether fundamental period: {periods_hours[0]:.2f} hours")

print(f"\n2. Space Elevator Reliability (Markov Chain):")
print(f"   - Steady-state operational: {pi_elev[0]:.1%}")
print(f"   - Steady-state degraded: {pi_elev[1]:.1%}")
print(f"   - Steady-state failed: {pi_elev[2]:.1%}")
print(f"   - Effective capacity factor: {eff_capacity_elev:.1%}")

print(f"\n3. Rocket System Reliability:")
print(f"   - Launch success rate: {P_launch_success:.1%}")
print(f"   - Fleet availability: {fleet_availability:.1%}")
print(f"   - Effective capacity factor: {eff_capacity_rocket:.1%}")

print("\n" + "="*70)
print("All figures saved to question2_results/")
print("="*70)
