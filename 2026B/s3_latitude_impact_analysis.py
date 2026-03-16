"""
纬度对火箭运载能力影响的定量分析
"""
import numpy as np
import pandas as pd

# ============== 物理常数 ==============
omega_E = 7.292e-5       # 地球自转角速度 (rad/s)
R_E = 6378e3             # 地球半径 (m)
g0 = 9.80665             # 标准重力加速度 (m/s^2)
I_sp = 350               # 发动机比冲 (s)
v_e = I_sp * g0          # 有效排气速度 (m/s)

# ============== 火箭参数 ==============
m_base = 125             # 基准有效载荷 (t) @ 肯尼迪
m_dry = 100              # 箭体干质量 (t)
phi_ref = 28.5           # 基准纬度 (°) - 肯尼迪航天中心

# ============== 发射场数据 ==============
launch_sites = [
    ("阿拉斯加太空港", 57.433, "N"),
    ("范登堡空军基地", 34.4, "N"),
    ("肯尼迪航天中心", 28.5, "N"),
    ("弗吉尼亚Wallops", 37.8, "N"),
    ("拜科努尔(哈萨克)", 45.6, "N"),
    ("库鲁(法属圭亚那)", 5.2, "N"),
    ("萨蒂什·达万(印度)", 13.7, "N"),
    ("太原(中国)", 38.9, "N"),
    ("马希亚半岛(新西兰)", 39.26, "S"),
    ("SpaceX Starbase(德州)", 31.4, "N"),
]

# ============== 公式推导 ==============
def v_rot(phi_deg):
    """
    计算纬度 φ 处地球自转提供的切向速度
    公式: v_rot(φ) = ω_E · R_E · cos(φ)
    """
    phi_rad = np.radians(np.abs(phi_deg))  # 南北半球对称
    return omega_E * R_E * np.cos(phi_rad)

def delta_v_loss(phi_deg, phi_ref_deg=phi_ref):
    """
    计算相对于基准纬度的速度损失
    公式: Δv_loss = v_ref - v_rot(φ) = ω_E·R_E·(cos(φ_ref) - cos(φ))
    正值表示需要额外补偿的Δv (运力下降)
    负值表示获得额外增益 (运力提升)
    """
    return v_rot(phi_ref_deg) - v_rot(phi_deg)

def effective_payload(phi_deg, m_base=m_base, m_dry=m_dry):
    """
    计算纬度 φ 处的有效运力
    公式: m_pay(φ) = (m_base + m_dry) · exp(-Δv_loss / v_e) - m_dry
    
    推导:
    - 基准状态: m_base + m_dry = m_0 · exp(-Δv_design / v_e)
    - 纬度φ:   m_pay + m_dry  = m_0 · exp(-(Δv_design + Δv_loss) / v_e)
    - 联立消去m_0得上式
    """
    dv = delta_v_loss(phi_deg)
    return (m_base + m_dry) * np.exp(-dv / v_e) - m_dry

# ============== 计算各发射场数据 ==============
results = []
for name, lat, hemisphere in launch_sites:
    phi = lat if hemisphere == "N" else -lat
    v = v_rot(lat)
    dv = delta_v_loss(lat)
    m_eff = effective_payload(lat)
    delta_m = m_eff - m_base
    delta_pct = (m_eff - m_base) / m_base * 100
    
    results.append({
        "发射场": name,
        "纬度": f"{lat}°{hemisphere}",
        "切向速度 (m/s)": round(v, 1),
        "Δv损失 (m/s)": round(dv, 1),
        "有效运力 (t)": round(m_eff, 2),
        "运力变化 (t)": round(delta_m, 2),
        "运力变化 (%)": round(delta_pct, 2),
    })

df = pd.DataFrame(results)

# 按运力排序 (从高到低)
df_sorted = df.sort_values("有效运力 (t)", ascending=False).reset_index(drop=True)
df_sorted.index = df_sorted.index + 1  # 从1开始编号

print("=" * 80)
print("纬度对火箭运载能力影响分析")
print("=" * 80)
print(f"\n基准参数:")
print(f"  - 基准发射场: 肯尼迪航天中心 (φ_ref = {phi_ref}°N)")
print(f"  - 基准有效载荷: m_base = {m_base} t")
print(f"  - 箭体干质量: m_dry = {m_dry} t")
print(f"  - 发动机比冲: I_sp = {I_sp} s")
print(f"  - 有效排气速度: v_e = I_sp × g₀ = {v_e:.1f} m/s")
print(f"  - 基准切向速度: v_ref = ω_E·R_E·cos({phi_ref}°) = {v_rot(phi_ref):.1f} m/s")

print("\n" + "=" * 80)
print("计算结果 (按运力从高到低排序)")
print("=" * 80)
print(df_sorted.to_string())

# 输出 Markdown 格式表格
print("\n" + "=" * 80)
print("Markdown 格式表格 (可直接复制到论文)")
print("=" * 80)

# 手动生成 Markdown
print("| 序号 | 发射场 | 纬度 | 切向速度 (m/s) | Δv损失 (m/s) | 有效运力 (t) | 运力变化 (%) |")
print("|:---:|:------|:----:|:-------------:|:------------:|:-----------:|:-----------:|")
for idx, row in df_sorted.iterrows():
    print(f"| {idx} | {row['发射场']} | {row['纬度']} | {row['切向速度 (m/s)']} | {row['Δv损失 (m/s)']:+.1f} | {row['有效运力 (t)']:.2f} | {row['运力变化 (%)']:+.2f}% |")

# 统计摘要
print("\n" + "=" * 80)
print("统计摘要")
print("=" * 80)
print(f"最高运力: {df_sorted['有效运力 (t)'].max():.2f} t ({df_sorted.loc[df_sorted['有效运力 (t)'].idxmax(), '发射场']})")
print(f"最低运力: {df_sorted['有效运力 (t)'].min():.2f} t ({df_sorted.loc[df_sorted['有效运力 (t)'].idxmin(), '发射场']})")
print(f"运力极差: {df_sorted['有效运力 (t)'].max() - df_sorted['有效运力 (t)'].min():.2f} t")
print(f"平均运力: {df_sorted['有效运力 (t)'].mean():.2f} t")
