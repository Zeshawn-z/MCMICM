import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
import statsmodels.api as sm
from statsmodels.tsa.statespace.structural import UnobservedComponents
import calendar
import warnings

# 忽略警告
warnings.filterwarnings("ignore")
# 设置 matplotlib 字体
try:
    plt.rcParams['font.sans-serif'] = ['SimHei'] 
    plt.rcParams['axes.unicode_minus'] = False 
except:
    pass

# 配置
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'processed_data')
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ucm_results')

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

LAKE_AREAS = {
    'Superior': {'code': 'sup', 'area_km2': 82100},
    'Michigan': {'code': 'mic', 'area_km2': 57800},
    'Huron':    {'code': 'hur', 'area_km2': 59600},
    'Erie':     {'code': 'eri', 'area_km2': 25700},
    'Ontario':  {'code': 'ont', 'area_km2': 18960}
}

def load_data(file_path):
    try:
        df = pd.read_csv(file_path)
    except:
        return None
    df_melted = df.melt(id_vars=['Year'], var_name='Month', value_name='Value')
    month_map = {'Jan':1,'Feb':2,'Mar':3,'Apr':4,'May':5,'Jun':6,'Jul':7,'Aug':8,'Sep':9,'Oct':10,'Nov':11,'Dec':12}
    df_melted['MonthNum'] = df_melted['Month'].map(month_map)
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
    
    P_mm = load_data(p_path)
    E_mm = load_data(e_path)
    R_cms = load_data(r_path)
    
    if P_mm is None or E_mm is None or R_cms is None:
        return None
        
    common_index = P_mm.index.intersection(E_mm.index).intersection(R_cms.index)
    P_mm, E_mm, R_cms = P_mm.loc[common_index], E_mm.loc[common_index], R_cms.loc[common_index]
    
    seconds_in_month = pd.Series(common_index, index=common_index).apply(lambda x: get_days_in_month(x) * 24 * 3600)
    R_mm = (R_cms * seconds_in_month * 1000) / area_m2
    NBS_mm = P_mm + R_mm - E_mm
    return NBS_mm

def fit_ucm(series, lake_name):
    print(f"\nFitting UCM (Structural Time Series) for {lake_name}...")
    
    # 切分
    split_date = pd.Timestamp('2017-01-01')
    train = series[series.index < split_date]
    test = series[series.index >= split_date]

    # 定义结构化模型
    # level='local linear trend': 允许趋势线的斜率随机变化
    # seasonal=12: 显式建模周期项
    # cycle=True: 尝试捕捉一些非季节性的长周期波动 (这个计算量可能较大，先设为False观察趋势，或者True尝试捕捉年际变化)
    # 为了捕捉"宏观气候变化"，不仅需要 Trend，还可以尝试加上 Cycle
    
    # 注意：Cycle 组件需要平稳数据，如果 Trend 很强可能混淆。
    # 这里我们主要依靠 "local linear trend" 来追踪长期变化。
    
    model = UnobservedComponents(train, 
                                 level='local linear trend', # 局部线性趋势 (捕捉变化的宏观趋势)
                                 seasonal=12,                # 季节性
                                 freq='MS')
    
    try:
        # 拟合
        res = model.fit(disp=False)
        print(f"Fit completed. AIC: {res.aic:.2f}")
        
        # 预测
        n_periods = len(test) if len(test) > 0 else 60
        # forecast_obj = res.network.predict... (Wrong attribute in previous attempt)
        
        # statsmodels 的 get_forecast
        forecast_res = res.get_forecast(steps=n_periods)
        forecast_mean = forecast_res.predicted_mean
        forecast_ci = forecast_res.conf_int(alpha=0.05)
        
        # 保存统计摘要
        with open(os.path.join(OUTPUT_DIR, f"{lake_name}_UCM_summary.txt"), 'w', encoding='utf-8') as f:
            f.write(str(res.summary()))

        # --- 绘图 1: 预测对比 ---
        plt.figure(figsize=(12, 6))
        plot_start = max(0, len(train) - 120)
        plt.plot(train.index[plot_start:], train[plot_start:], label='Historical Data', color='gray', alpha=0.6)
        if len(test) > 0:
            plt.plot(test.index, test, label='Actual (Validation)', color='green', linewidth=2)
            
        plt.plot(forecast_mean.index, forecast_mean, label='UCM Forecast', color='blue', linewidth=2, linestyle='--')
        plt.fill_between(forecast_mean.index, forecast_ci.iloc[:, 0], forecast_ci.iloc[:, 1], color='blue', alpha=0.1)
        
        plt.title(f'NBS Forecast using Structural Time Series (UCM) - {lake_name}')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.savefig(os.path.join(OUTPUT_DIR, f"{lake_name}_UCM_Forecast.png"))
        plt.close()

        # --- 绘图 2: 成分分解 (提取宏观趋势) ---
        # 提取各个成分
        # 这里的 level (trend) 就是去除季节性后的宏观走势
        trend_component = res.level['smoothed']
        seasonal_component = res.seasonal['smoothed']
        
        fig, axes = plt.subplots(3, 1, figsize=(12, 10), sharex=True)
        
        # 原始数据 vs 趋势
        axes[0].plot(train.index, train, color='lightgray', label='Original Data')
        axes[0].plot(train.index, trend_component, color='red', linewidth=2, label='Extracted Macro Trend')
        axes[0].set_title(f'Extracted Long-term Trend (Macro Climate Indicator) - {lake_name}')
        axes[0].legend()
        
        # 季节性
        axes[1].plot(train.index, seasonal_component, color='blue', label='Seasonal Component')
        axes[1].set_title('Seasonal Pattern')
        axes[1].legend()
        
        # 残差
        axes[2].plot(train.index, res.resid, color='black', alpha=0.5, label='Residuals')
        axes[2].set_title('Residuals (Unexplained)')
        axes[2].legend()
        
        plt.tight_layout()
        plt.savefig(os.path.join(OUTPUT_DIR, f"{lake_name}_UCM_Components.png"))
        plt.close()
        
        print(f"Saved results for {lake_name}")
        
    except Exception as e:
        print(f"Error fitting {lake_name}: {e}")

def main():
    print("--- STARTING STRUCTURAL TIME SERIES ANALYSIS (UCM) ---")
    for lake_name, info in LAKE_AREAS.items():
        nbs_series = calculate_nbs(lake_name, info)
        if nbs_series is not None:
            fit_ucm(nbs_series, lake_name)

if __name__ == "__main__":
    main()
