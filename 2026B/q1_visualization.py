"""
Creative Visualization for Lunar Logistics Cost Analysis
Using original parameters (rocket cost ~1.3x elevator cost)
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import rcParams
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.patches import FancyBboxPatch, ConnectionPatch
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.patches as mpatches
import os
import sys

# 导入统一配色配置
sys.path.insert(0, 'h:/Projects/MCMICM/2026B')
from plot_config import COLORS, PALETTE, setup_plot_style

# 设置绘图样式
setup_plot_style('paper')

# ===================== 论文实际参数 (来自 paper_new.md) =====================
M_total = 1e8  # t (1亿吨)

# 方案一参数 (太空电梯)
W_year = 537000  # t/yr (3部电梯)
beta = 0.9
W_elevator = beta * W_year  # 有效年运力
C_build = 300e9  # 建设成本 USD (3000亿美元)
T_return = 100  # 投资回收期 年
C_infra_0 = C_build / (T_return * W_year)  # 单位质量摊销费
alpha = 0.4  # 设施使用费比例系数
C_usage = alpha * C_infra_0

# 电力消耗费 (论文计算结果)
# ΔΦ_GEO ≈ 5.3e7 J/kg, η_sys=0.6, P_elec=0.2 USD/kWh
# C_elec = ΔΦ/(3.6e6*η_sys)*P_elec ≈ 4.9 USD/kg = 4900 USD/t
C_elec = 4900  # USD/t

# OTV转运成本 (论文: 第二阶段约18.29 USD/kg)
# C_OTV=10亿, N_life=1000, C_ops=0.5百万, m_pay≈84000kg
# C_veh = (1e9/1000 + 0.5e6)/84000 ≈ 17.86 USD/kg
# C_prop = 1.3*[exp(2700/4410)-1]*0.4 ≈ 0.44 USD/kg
C_transit = 18290  # USD/t

c_elev_var_t = C_usage + C_elec + C_transit
T_elevator_only = M_total / W_elevator  # ≈207年

# 方案二参数 (火箭运输，来自论文5.1节)
m_pay_avg = 122.96  # t (全球加权平均运力 122.96t)
P_fuel = 400  # USD/t (燃料单价)
kappa = 0.3  # 结构系数
g0 = 9.8
I_sp = 350  # 比冲 s
v_e = I_sp * g0
delta_v_eff = 7500  # 等效速度增量 m/s
lambda_fuel = (1 + kappa) * (np.exp(delta_v_eff / v_e) - 1)
C_fuel_per_launch = lambda_fuel * m_pay_avg * 1000 * P_fuel / 1000  # USD

C_rocket_build = 5e8  # 火箭建造成本 USD (5亿美元)
N_life = 80  # 复用寿命 次
C_ops = 3e6  # 单次运维费 USD (300万美元)
C_hw_per_launch = C_rocket_build / N_life + C_ops
c_flight = C_fuel_per_launch + C_hw_per_launch  # 单次发射成本

L_pad = 52  # 工位年通量 次/年
C_pad = 1e9  # 工位造价 USD (10亿美元)

# Cost functions
def elevator_cost(M_elev):
    C_var = M_elev * c_elev_var_t
    M_paid = min(M_elev, W_elevator * T_return)
    C_cap = M_paid * C_infra_0
    return (C_var + C_cap) / 1e12

def rocket_cost(M_rock, T):
    if M_rock <= 0:
        return 0
    N_rocket = M_rock / m_pay_avg
    C_DOC = N_rocket * c_flight
    N_pad = np.ceil(N_rocket / (T * L_pad))
    C_infra = N_pad * C_pad
    return (C_DOC + C_infra) / 1e12

def hybrid_cost(T):
    M_elev = min(M_total, W_elevator * T)
    M_rock = M_total - M_elev
    gamma = M_elev / M_total
    C_e = elevator_cost(M_elev)
    C_r = rocket_cost(M_rock, T)
    return C_e + C_r, C_e, C_r, gamma

def scheme2_cost(T):
    N_total = M_total / m_pay_avg
    C_fixed = N_total * c_flight
    N_pad = np.ceil(N_total / (T * L_pad))
    C_infra = N_pad * C_pad
    return (C_fixed + C_infra) / 1e12

C_scheme1 = elevator_cost(M_total)

# ===================== Output Directory =====================
os.makedirs('creative_plots', exist_ok=True)

# ===================== FIGURE 1: 3D Surface Plot =====================
def plot_3d_surface():
    fig = plt.figure(figsize=(12, 9))
    ax = fig.add_subplot(111, projection='3d')
    
    # 增加网格密度以减少边界锯齿
    T_range = np.linspace(20, 250, 120)
    gamma_range = np.linspace(0, 1, 120)
    T_grid, G_grid = np.meshgrid(T_range, gamma_range)
    
    # Cost as function of T and gamma (gamma determines how much elevator is used)
    Z = np.zeros_like(T_grid)
    for i in range(len(gamma_range)):
        for j in range(len(T_range)):
            T = T_range[j]
            g = gamma_range[i]
            M_elev = g * M_total
            M_rock = (1 - g) * M_total
            # Check if this gamma is achievable at this T
            max_gamma = min(1.0, W_elevator * T / M_total)
            if g <= max_gamma:
                Z[i, j] = elevator_cost(M_elev) + rocket_cost(M_rock, T)
            else:
                Z[i, j] = np.nan
    
    # Create custom colormap
    cmap = LinearSegmentedColormap.from_list('cost', 
        [COLORS['elevator'], COLORS['hybrid'], COLORS['rocket']])
    
    surf = ax.plot_surface(T_grid, G_grid * 100, Z, cmap=cmap, 
                           alpha=0.85, edgecolor='none', antialiased=True)
    
    # Add optimal path (hybrid strategy) - 增加点数以更好贴合曲面
    T_opt = np.linspace(20, 250, 200)
    gamma_opt = np.array([min(1.0, W_elevator * t / M_total) for t in T_opt])
    cost_opt = np.array([hybrid_cost(t)[0] for t in T_opt])
    # 添加微小偏移使路径显示在曲面上方
    ax.plot(T_opt, gamma_opt * 100, cost_opt + 0.02, 'w-', linewidth=3, 
            label='Optimal Hybrid Path', zorder=10)
    ax.plot(T_opt, gamma_opt * 100, cost_opt + 0.02, color=COLORS['accent'], 
            linewidth=2, linestyle='--', zorder=11)
    
    ax.set_xlabel('Project Duration $T$ (years)', fontsize=12, labelpad=10)
    ax.set_ylabel('Elevator Share $\\gamma$ (%)', fontsize=12, labelpad=10)
    ax.set_zlabel('Total Cost (Trillion USD)', fontsize=12, labelpad=10)
    ax.set_title('Cost Landscape: Duration × Mixing Ratio', fontsize=14, fontweight='bold', pad=20)
    
    fig.colorbar(surf, shrink=0.5, aspect=10, label='Cost (T USD)')
    ax.view_init(elev=25, azim=45)
    
    plt.tight_layout()
    plt.savefig('creative_plots/fig1_3d_surface.png', dpi=250, bbox_inches='tight',
                facecolor='white')
    plt.close()
    print("Saved: fig1_3d_surface.png")

# ===================== FIGURE 2: Pareto Frontier =====================
def plot_pareto_frontier():
    fig, ax = plt.subplots(figsize=(10, 7))
    
    T_range = np.linspace(10, 250, 200)
    
    # Calculate costs for all schemes
    costs_s1 = [C_scheme1] * len(T_range)
    costs_s2 = [scheme2_cost(T) for T in T_range]
    costs_s3 = [hybrid_cost(T)[0] for T in T_range]
    
    # Plot feasible region
    ax.fill_between(T_range, costs_s3, 12, alpha=0.1, color=COLORS['dark'],
                    label='Infeasible Region')
    
    # Plot scheme curves
    ax.plot(T_range, costs_s2, color=COLORS['rocket'], linewidth=2.5, 
            label='Scheme 2 (Rocket Only)', linestyle='-')
    ax.plot(T_range, costs_s3, color=COLORS['hybrid'], linewidth=3, 
            label='Scheme 3 (Hybrid) - Pareto Frontier')
    ax.axhline(y=C_scheme1, color=COLORS['elevator'], linewidth=2.5, 
               linestyle='--', label=f'Scheme 1 (Elevator): ${C_scheme1:.2f}T')
    
    # Mark key points
    key_points = [
        (50, hybrid_cost(50)[0], 'T=50yr'),
        (100, hybrid_cost(100)[0], 'T=100yr'),
        (T_elevator_only, C_scheme1, f'T={T_elevator_only:.0f}yr\n(Pure Elevator)')
    ]
    
    for T, C, label in key_points:
        ax.plot(T, C, 'ko', markersize=10, zorder=5)
        ax.annotate(f'{label}\n${C:.2f}T', xy=(T, C), 
                   xytext=(T+15, C+0.3), fontsize=10,
                   arrowprops=dict(arrowstyle='->', color='black', lw=1),
                   bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
    
    # Add savings annotation
    T_example = 100
    saving = scheme2_cost(T_example) - hybrid_cost(T_example)[0]
    ax.annotate('', xy=(T_example, hybrid_cost(T_example)[0]), 
               xytext=(T_example, scheme2_cost(T_example)),
               arrowprops=dict(arrowstyle='<->', color=COLORS['accent'], lw=2))
    ax.text(T_example + 5, (hybrid_cost(T_example)[0] + scheme2_cost(T_example))/2,
            f'Savings\n${saving:.2f}T', fontsize=11, color=COLORS['accent'], fontweight='bold')
    
    ax.set_xlabel('Project Duration $T$ (years)', fontsize=13)
    ax.set_ylabel('Total Cost (Trillion USD)', fontsize=13)
    ax.set_title('Cost-Duration Pareto Frontier Analysis', fontsize=15, fontweight='bold')
    ax.legend(loc='upper right', fontsize=11, framealpha=0.95)
    ax.set_xlim(10, 260)
    ax.set_ylim(2.5, 5)
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('creative_plots/fig2_pareto_frontier.png', dpi=250, bbox_inches='tight',
                facecolor='white')
    plt.close()
    print("Saved: fig2_pareto_frontier.png")

# ===================== FIGURE 3: Waterfall Chart =====================
def plot_waterfall():
    fig, ax = plt.subplots(figsize=(12, 7))
    
    T = 100  # Example duration
    total, C_e, C_r, gamma = hybrid_cost(T)
    
    # Decompose elevator cost
    M_elev = gamma * M_total
    C_usage_total = M_elev * C_usage / 1e12
    C_elec_total = M_elev * C_elec / 1e12
    C_transit_total = M_elev * C_transit / 1e12
    M_paid = min(M_elev, W_elevator * T_return)
    C_cap_total = M_paid * C_infra_0 / 1e12
    
    # Decompose rocket cost
    M_rock = (1 - gamma) * M_total
    N_rocket = M_rock / m_pay_avg
    C_fuel_total = N_rocket * C_fuel_per_launch / 1e12
    C_hw_total = N_rocket * C_hw_per_launch / 1e12
    N_pad = np.ceil(N_rocket / (T * L_pad))
    C_pad_total = N_pad * C_pad / 1e12
    
    # Waterfall data
    categories = ['Elevator\nAmortization', 'Elevator\nUsage', 'Elevator\nElectricity', 
                  'Elevator\nTransit (OTV)', 'Rocket\nFuel', 'Rocket\nHardware', 
                  'Launch\nPads', 'Total']
    values = [C_cap_total, C_usage_total, C_elec_total, C_transit_total,
              C_fuel_total, C_hw_total, C_pad_total, total]
    
    # Colors
    bar_colors = [COLORS['elevator']]*4 + [COLORS['rocket']]*3 + [COLORS['hybrid']]
    
    # Calculate positions for waterfall
    cumulative = np.zeros(len(values))
    cumulative[0] = 0
    for i in range(1, len(values)-1):
        cumulative[i] = cumulative[i-1] + values[i-1]
    cumulative[-1] = 0  # Total bar starts from 0
    
    # Draw bars
    x = np.arange(len(categories))
    width = 0.7
    
    for i in range(len(values)-1):
        ax.bar(x[i], values[i], width, bottom=cumulative[i], color=bar_colors[i],
               edgecolor='white', linewidth=1.5, alpha=0.85)
        # Value label - 放在柱子上方，使用黑色字体
        ax.text(x[i], cumulative[i] + values[i] + 0.12, f'${values[i]:.2f}T', 
               ha='center', va='bottom', fontsize=20, fontweight='bold', color='black')
    
    # Total bar (different style)
    ax.bar(x[-1], values[-1], width, color=bar_colors[-1], edgecolor='white', 
           linewidth=2, alpha=0.9)
    ax.text(x[-1], values[-1] + 0.12, f'${values[-1]:.2f}T', 
           ha='center', va='bottom', fontsize=22, fontweight='bold', color='black')
    
    # Connection lines
    for i in range(len(values)-2):
        ax.plot([x[i]+width/2, x[i+1]-width/2], 
               [cumulative[i]+values[i], cumulative[i+1]], 
               'k--', alpha=0.3, linewidth=1)
    
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=18)
    ax.set_ylabel('Cost (Trillion USD)', fontsize=22)
    ax.set_title(f'Cost Waterfall Decomposition at T={T} years ($\\gamma$={gamma*100:.1f}%)', 
                fontsize=24, fontweight='bold')
    ax.set_ylim(0, total * 1.25)
    ax.tick_params(labelsize=16)
    
    # Add legend
    legend_elements = [mpatches.Patch(facecolor=COLORS['elevator'], label='Elevator Costs'),
                       mpatches.Patch(facecolor=COLORS['rocket'], label='Rocket Costs'),
                       mpatches.Patch(facecolor=COLORS['hybrid'], label='Total')]
    ax.legend(handles=legend_elements, loc='upper left', fontsize=16)
    
    plt.tight_layout()
    plt.savefig('creative_plots/fig3_waterfall.png', dpi=250, bbox_inches='tight',
                facecolor='white')
    plt.close()
    print("Saved: fig3_waterfall.png")

# ===================== FIGURE 4: Radar Chart Comparison =====================
def plot_radar():
    fig, ax = plt.subplots(figsize=(9, 9), subplot_kw=dict(polar=True))
    
    # Metrics (normalized to 0-100 scale, higher is better)
    categories = ['Cost\nEfficiency', 'Speed\n(Short Term)', 'Scalability', 
                  'Infrastructure\nSimplicity', 'Flexibility', 'Technology\nMaturity']
    N = len(categories)
    
    # Scores for each scheme (subjective but reasonable)
    scheme1 = [95, 10, 40, 90, 20, 30]  # Elevator: cheap but slow
    scheme2 = [35, 90, 95, 30, 80, 85]  # Rocket: fast but expensive
    scheme3 = [70, 70, 80, 50, 90, 60]  # Hybrid: balanced
    
    # Angles
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += angles[:1]  # Complete the loop
    
    # Complete the data loop
    scheme1 += scheme1[:1]
    scheme2 += scheme2[:1]
    scheme3 += scheme3[:1]
    
    # Plot
    ax.plot(angles, scheme1, 'o-', linewidth=2.5, color=COLORS['elevator'], 
            label='Scheme 1 (Elevator)', markersize=8)
    ax.fill(angles, scheme1, alpha=0.15, color=COLORS['elevator'])
    
    ax.plot(angles, scheme2, 's-', linewidth=2.5, color=COLORS['rocket'], 
            label='Scheme 2 (Rocket)', markersize=8)
    ax.fill(angles, scheme2, alpha=0.15, color=COLORS['rocket'])
    
    ax.plot(angles, scheme3, '^-', linewidth=2.5, color=COLORS['hybrid'], 
            label='Scheme 3 (Hybrid)', markersize=8)
    ax.fill(angles, scheme3, alpha=0.15, color=COLORS['hybrid'])
    
    # Set labels
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=11)
    ax.set_ylim(0, 100)
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.set_yticklabels(['20', '40', '60', '80', '100'], fontsize=9)
    
    ax.set_title('Multi-Dimensional Scheme Comparison', fontsize=14, 
                fontweight='bold', pad=20)
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=11)
    
    plt.tight_layout()
    plt.savefig('creative_plots/fig4_radar.png', dpi=250, bbox_inches='tight',
                facecolor='white')
    plt.close()
    print("Saved: fig4_radar.png")

# ===================== FIGURE 5: Cost Contour Map =====================
def plot_contour():
    fig, ax = plt.subplots(figsize=(11, 8))
    
    T_range = np.linspace(20, 250, 100)
    gamma_range = np.linspace(0, 1, 100)
    T_grid, G_grid = np.meshgrid(T_range, gamma_range)
    
    Z = np.zeros_like(T_grid)
    for i in range(len(gamma_range)):
        for j in range(len(T_range)):
            T = T_range[j]
            g = gamma_range[i]
            M_elev = g * M_total
            M_rock = (1 - g) * M_total
            max_gamma = min(1.0, W_elevator * T / M_total)
            if g <= max_gamma:
                Z[i, j] = elevator_cost(M_elev) + rocket_cost(M_rock, T)
            else:
                Z[i, j] = np.nan
    
    # Contour plot
    levels = np.linspace(2.8, 5, 20)
    cs = ax.contourf(T_grid, G_grid * 100, Z, levels=levels, cmap='RdYlGn_r', alpha=0.9)
    ax.contour(T_grid, G_grid * 100, Z, levels=levels, colors='white', linewidths=0.5, alpha=0.5)
    
    # Optimal path (feasibility boundary = optimal hybrid strategy)
    T_opt = np.linspace(20, 250, 200)
    gamma_opt = np.array([min(1.0, W_elevator * t / M_total) * 100 for t in T_opt])
    ax.plot(T_opt, gamma_opt, 'k-', linewidth=3, label='Optimal Hybrid Strategy')
    ax.plot(T_opt, gamma_opt, color=COLORS['accent'], linewidth=2, linestyle='--')
    
    # Mark feasibility boundary
    ax.fill_between(T_opt, gamma_opt, 100, alpha=0.3, color='gray', 
                    hatch='///', label='Infeasible Region')
    
    # Annotations
    ax.annotate('Low Cost\nRegion', xy=(200, 90), fontsize=12, ha='center',
               color='darkgreen', fontweight='bold')
    ax.annotate('High Cost\nRegion', xy=(40, 20), fontsize=12, ha='center',
               color='darkred', fontweight='bold')
    
    cbar = fig.colorbar(cs, ax=ax, shrink=0.8)
    cbar.set_label('Total Cost (Trillion USD)', fontsize=12)
    
    ax.set_xlabel('Project Duration $T$ (years)', fontsize=13)
    ax.set_ylabel('Elevator Share $\\gamma$ (%)', fontsize=13)
    ax.set_title('Cost Iso-Contours: Optimal Mixing Strategy', fontsize=15, fontweight='bold')
    ax.legend(loc='lower right', fontsize=11)
    
    plt.tight_layout()
    plt.savefig('creative_plots/fig5_contour.png', dpi=250, bbox_inches='tight',
                facecolor='white')
    plt.close()
    print("Saved: fig5_contour.png")

# ===================== FIGURE 6: Timeline Gantt-Style =====================
def plot_timeline():
    fig, ax = plt.subplots(figsize=(14, 6))
    
    scenarios = [
        ('Aggressive\n(T=50yr)', 50),
        ('Moderate\n(T=100yr)', 100),
        ('Conservative\n(T=150yr)', 150),
        ('Elevator-Only\n(T=207yr)', 207)
    ]
    
    y_positions = np.arange(len(scenarios))
    bar_height = 0.6
    
    for i, (label, T) in enumerate(scenarios):
        _, C_e, C_r, gamma = hybrid_cost(T)
        M_elev = gamma * M_total
        M_rock = (1 - gamma) * M_total
        
        # Elevator bar (starts from 0)
        elev_width = T * gamma
        ax.barh(i, elev_width, bar_height, left=0, color=COLORS['elevator'],
               edgecolor='white', linewidth=1, label='Elevator' if i==0 else '')
        
        # Rocket bar (runs parallel, same duration but different intensity)
        if gamma < 1:
            rocket_width = T
            ax.barh(i, rocket_width, bar_height * 0.4, left=0, 
                   color=COLORS['rocket'], alpha=0.6,
                   edgecolor='white', linewidth=1, label='Rocket' if i==0 else '')
        
        # Annotations
        ax.text(T + 5, i, f'Cost: ${hybrid_cost(T)[0]:.2f}T\n$\\gamma$={gamma*100:.0f}%', 
               va='center', fontsize=10, fontweight='bold')
    
    ax.set_yticks(y_positions)
    ax.set_yticklabels([s[0] for s in scenarios], fontsize=11)
    ax.set_xlabel('Project Timeline (years)', fontsize=13)
    ax.set_title('Transportation Strategy Timeline by Scenario', fontsize=15, fontweight='bold')
    ax.set_xlim(0, 280)
    ax.axvline(x=207, color='gray', linestyle='--', alpha=0.5, label='Elevator Capacity Limit')
    ax.legend(loc='lower right', fontsize=11)
    ax.grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('creative_plots/fig6_timeline.png', dpi=250, bbox_inches='tight',
                facecolor='white')
    plt.close()
    print("Saved: fig6_timeline.png")

# ===================== FIGURE 7: Savings Heatmap =====================
def plot_savings_heatmap():
    fig, ax = plt.subplots(figsize=(10, 8))
    
    T_range = np.arange(20, 210, 10)
    
    # Calculate savings matrix: Hybrid vs Rocket-only
    savings_abs = np.zeros(len(T_range))
    savings_pct = np.zeros(len(T_range))
    
    for i, T in enumerate(T_range):
        c_hybrid = hybrid_cost(T)[0]
        c_rocket = scheme2_cost(T)
        savings_abs[i] = c_rocket - c_hybrid
        savings_pct[i] = (c_rocket - c_hybrid) / c_rocket * 100
    
    # Create bar chart with gradient colors
    colors = plt.cm.Greens(savings_pct / max(savings_pct))
    bars = ax.bar(T_range, savings_pct, width=8, color=colors, edgecolor='none', linewidth=1)
    
    # Add value labels
    for i, (T, pct, abs_val) in enumerate(zip(T_range, savings_pct, savings_abs)):
        if i % 2 == 0:  # Label every other bar
            ax.text(T, pct + 1, f'{pct:.1f}%', ha='center', va='bottom', fontsize=9)
    
    ax.set_xlabel('Project Duration $T$ (years)', fontsize=13)
    ax.set_ylabel('Cost Savings vs Pure Rocket (%)', fontsize=13)
    ax.set_title('Hybrid Strategy Savings Analysis', fontsize=15, fontweight='bold')
    ax.set_ylim(0, max(savings_pct) * 1.15)
    ax.axhline(y=0, color='black', linewidth=0.5)
    
    # Add secondary y-axis for absolute savings
    ax2 = ax.twinx()
    ax2.plot(T_range, savings_abs, 'ro-', linewidth=2, markersize=6, label='Absolute Savings')
    ax2.set_ylabel('Absolute Savings (Trillion USD)', fontsize=13, color='red')
    ax2.tick_params(axis='y', labelcolor='red')
    ax2.legend(loc='upper left', fontsize=11)
    
    plt.tight_layout()
    plt.savefig('creative_plots/fig7_savings.png', dpi=250, bbox_inches='tight',
                facecolor='white')
    plt.close()
    print("Saved: fig7_savings.png")

# ===================== Run All =====================
if __name__ == "__main__":
    print("="*60)
    print("Generating Creative Visualizations (Original Parameters)")
    print("="*60)
    print(f"Scheme 1 Cost: ${C_scheme1:.2f}T")
    print(f"Scheme 2 Cost (T=207yr): ${scheme2_cost(207):.2f}T")
    print(f"Cost Ratio: {scheme2_cost(207)/C_scheme1:.2f}x")
    print("="*60)
    
    plot_3d_surface()
    plot_pareto_frontier()
    plot_waterfall()
    plot_radar()
    plot_contour()
    plot_timeline()
    plot_savings_heatmap()
    
    print("="*60)
    print("All creative plots saved to 'creative_plots/' folder")
    print("="*60)
