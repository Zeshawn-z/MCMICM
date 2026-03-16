import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
from pmdarima import auto_arima
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import seaborn as sns
import calendar
import warnings

# 忽略警告
warnings.filterwarnings("ignore")
try:
    plt.rcParams['font.sans-serif'] = ['SimHei'] 
    plt.rcParams['axes.unicode_minus'] = False 
except:
    pass

# 配置路径
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'processed_data')
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dynamic_pattern_results')

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

LAKE_AREAS = {
    'Superior': {'code': 'sup', 'area_km2': 82100},
    'Michigan': {'code': 'mic', 'area_km2': 57800},
    'Huron':    {'code': 'hur', 'area_km2': 59600},
    'Erie':     {'code': 'eri', 'area_km2': 25700},
    'Ontario':  {'code': 'ont', 'area_km2': 18960}
}
MONTH_MAP = {'Jan':1,'Feb':2,'Mar':3,'Apr':4,'May':5,'Jun':6,'Jul':7,'Aug':8,'Sep':9,'Oct':10,'Nov':11,'Dec':12}

def load_data(file_path):
    try:
        df = pd.read_csv(file_path)
    except:
        return None
    df_melted = df.melt(id_vars=['Year'], var_name='Month', value_name='Value')
    df_melted['MonthNum'] = df_melted['Month'].map(MONTH_MAP)
    df_melted['Date'] = pd.to_datetime(df_melted['Year'].astype(str) + '-' + df_melted['MonthNum'].astype(str) + '-01')
    df_melted['Value'] = pd.to_numeric(df_melted['Value'], errors='coerce')
    df_melted.dropna(subset=['Value'], inplace=True)
    return df_melted.sort_values('Date').set_index('Date')['Value']

def get_days_in_month(row_idx):
    return calendar.monthrange(row_idx.year, row_idx.month)[1]

def calculate_nbs(lake_name, info):
    code = info['code']
    area_km2 = info['area_km2']
    area_m2 = area_km2 * 1e6
    p_path = os.path.join(DATA_DIR, f'prc_{code}_lake.csv')
    e_path = os.path.join(DATA_DIR, f'evaporation_{code}.csv')
    r_path = os.path.join(DATA_DIR, f'runoff_{code}_arm.csv')
    
    P = load_data(p_path)
    E = load_data(e_path)
    R = load_data(r_path)
    
    if P is None or E is None or R is None: return None
    
    common = P.index.intersection(E.index).intersection(R.index)
    P, E, R = P.loc[common], E.loc[common], R.loc[common]
    
    secs = pd.Series(common, index=common).apply(lambda x: get_days_in_month(x)*86400)
    R_mm = (R * secs * 1000) / area_m2
    return P + R_mm - E

def fit_dynamic_pattern_model(series, lake_name):
    print(f"\nProcessing {lake_name} with Clustering-based Dynamic Patterns...")
    
    split_date = pd.Timestamp('2017-01-01')
    train = series[series.index < split_date]
    test = series[series.index >= split_date]
    
    if len(train) == 0: return

    # 1. 准备年度数据矩阵 (Years x 12 Months)
    df_train = pd.DataFrame({'Value': train, 'Year': train.index.year, 'Month': train.index.month})
    pivot_df = df_train.pivot(index='Year', columns='Month', values='Value').dropna()
    
    # 归一化每一年的形状 (Z-score normalize each row)
    # 这样我们只聚类"形状"，不聚类"大小"
    scaler = StandardScaler()
    normalized_shapes = scaler.fit_transform(pivot_df.T).T # Transpose twice to normalize rows
    
    # 2. K-Means 聚类，寻找 K 种典型的"年度形态"
    n_clusters = 4 # 假设有4种典型的气候年份 (如: 正常, 暖冬, 晚汛, 极端干旱等)
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = kmeans.fit_predict(normalized_shapes)
    
    pivot_df['Cluster'] = labels
    
    # 计算每种 Cluster 的平均形态 (Centroids)
    cluster_profiles = {}
    for c in range(n_clusters):
        # 获取该类别下所有年份原始数据的归一化形态平均值，或者直接用 kmeans.cluster_centers_ 还原
        # 这里即使简单取 Centroid 也是归一化的形态
        cluster_profiles[c] = kmeans.cluster_centers_[c]

    # 绘制聚类结果看看 (Optional)
    plt.figure(figsize=(10, 6))
    for c in range(n_clusters):
        plt.plot(range(1, 13), cluster_profiles[c], label=f'Pattern Type {c} (n={sum(labels==c)})')
    plt.title(f'Identified {n_clusters} Distinct Seasonal Patterns - {lake_name}')
    plt.xlabel('Month')
    plt.ylabel('Normalized Amplitude (Z-score)')
    plt.legend()
    plt.grid(True, linestyle=':')
    plt.savefig(os.path.join(OUTPUT_DIR, f"{lake_name}_Patterns.png"))
    plt.close()

    # 3. 预测未来年份的统计特征 (均值 & 方差)
    # 依然需要预测这一年的"水位高低"和"波动大小"
    annual_stats = df_train.groupby('Year')['Value'].agg(['mean', 'std']).dropna()
    
    # 4. 重点：预测未来这一年属于哪种 Cluster (Pattern)？
    # 这很难，通常年份的形状是随机的。但我们可以尝试用简单的逻辑：
    # 简单起见，且为了展示非周期性，我们假设 Pattern 是随机切换的，或者遵循某种概率分布采样
    # 为了让预测更有趣且接近现实波动，我们从历史 Pattern 中进行加权随机采样 (Weighted Random Sampling)
    # 权重即为各 Pattern 出现的频率
    
    # 另外：预测均值和方差
    model_mean = auto_arima(annual_stats['mean'], seasonal=False, suppress_warnings=True)
    model_std = auto_arima(annual_stats['std'], seasonal=False, suppress_warnings=True)

    test_years = sorted(list(set(test.index.year))) if len(test) > 0 else range(2017, 2026)
    n_years = len(test_years)
    
    pred_means = model_mean.predict(n_periods=n_years)
    pred_stds = model_std.predict(n_periods=n_years)
    
    # 预测 Pattern (这里使用随机采样模拟气候的不确定性，而非简单的平均)
    cluster_counts = pd.Series(labels).value_counts(normalize=True)
    # 按照历史概率随机选择每年的 Pattern
    np.random.seed(2024) 
    pred_patterns = np.random.choice(cluster_counts.index, size=n_years, p=cluster_counts.values)

    # 5. 生成结果
    forecast_data = []
    for i, year in enumerate(test_years):
        mu = pred_means.iloc[i] if hasattr(pred_means, 'iloc') else pred_means[i]
        sigma = pred_stds.iloc[i] if hasattr(pred_stds, 'iloc') else pred_stds[i]
        pattern_idx = pred_patterns[i]
        shape = cluster_profiles[pattern_idx] # 这是一个长度12的数组
        
        for m_idx, z_val in enumerate(shape):
            month = m_idx + 1
            # 反归一化: Val = Mu + Sigma * Z
            val = mu + (sigma * z_val)
            date = pd.Timestamp(f"{year}-{month}-01")
            forecast_data.append({'Date': date, 'Forecast': val, 'Pattern': pattern_idx})
            
    forecast_df = pd.DataFrame(forecast_data).set_index('Date')
    
    # 绘图
    plt.figure(figsize=(14, 6))
    plot_start = train.index[-120]
    
    plt.plot(train.index[train.index >= plot_start], train[train.index >= plot_start], label='Historical', color='gray', alpha=0.5)
    if len(test) > 0:
        plt.plot(test.index, test, label='Actual', color='black', linewidth=1.5)
        
    plt.plot(forecast_df.index, forecast_df['Forecast'], label='Cluster-based Forecast', color='red', linewidth=2)
    
    plt.title(f'Cluster-based Dynamic Pattern Forecast - {lake_name}\n(Each year selects a different seasonal pattern type)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig(os.path.join(OUTPUT_DIR, f"{lake_name}_Dynamic_Cluster.png"))
    plt.close()
    
    print(f"  - Saved results for {lake_name}")

def main():
    print("--- DYNAMIC PATTERN (CLUSTERING) ANALYSIS ---")
    for lake_name, info in LAKE_AREAS.items():
        nbs = calculate_nbs(lake_name, info)
        if nbs is not None:
            fit_dynamic_pattern_model(nbs, lake_name)

if __name__ == "__main__":
    main()
