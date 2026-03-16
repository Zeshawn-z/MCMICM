import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
from pmdarima.arima import auto_arima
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
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nbs_results')

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# 湖泊代码与面积 (单位: km^2)
# 数据来源参考：NOAA / Standard Great Lakes dimensions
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
    except Exception as e:
        return None
    
    df_melted = df.melt(id_vars=['Year'], var_name='Month', value_name='Value')
    month_map = {'Jan':1,'Feb':2,'Mar':3,'Apr':4,'May':5,'Jun':6,'Jul':7,'Aug':8,'Sep':9,'Oct':10,'Nov':11,'Dec':12}
    df_melted['MonthNum'] = df_melted['Month'].map(month_map)
    df_melted['Date'] = pd.to_datetime(df_melted['Year'].astype(str) + '-' + df_melted['MonthNum'].astype(str) + '-01')
    df_melted['Value'] = pd.to_numeric(df_melted['Value'], errors='coerce')
    df_melted.dropna(subset=['Value'], inplace=True)
    return df_melted.sort_values('Date').set_index('Date')['Value']

def get_days_in_month(row_idx):
    # row_idx is a Timestamp
    return calendar.monthrange(row_idx.year, row_idx.month)[1]

def calculate_nbs(lake_name, info):
    code = info['code']
    area_km2 = info['area_km2']
    area_m2 = area_km2 * 1e6

    # 构建文件路径
    p_path = os.path.join(DATA_DIR, f'prc_{code}_lake.csv')
    e_path = os.path.join(DATA_DIR, f'evaporation_{code}.csv')
    r_path = os.path.join(DATA_DIR, f'runoff_{code}_arm.csv') # 注意：这里使用 runoff 

    # 加载数据
    P_mm = load_data(p_path)
    E_mm = load_data(e_path)
    R_cms = load_data(r_path)

    if P_mm is None or E_mm is None or R_cms is None:
        print(f"Missing data for {lake_name}")
        return None

    # 对齐索引 (取交集)
    common_index = P_mm.index.intersection(E_mm.index).intersection(R_cms.index)
    P_mm = P_mm.loc[common_index]
    E_mm = E_mm.loc[common_index]
    R_cms = R_cms.loc[common_index]

    # 将 Runoff (cms) 转换为 mm (Depth)
    # Depth (mm) = (Flow (m^3/s) * Seconds_in_month * 1000) / Area (m^2)
    
    # 计算每个月对应的秒数
    seconds_in_month = pd.Series(common_index, index=common_index).apply(
        lambda x: get_days_in_month(x) * 24 * 3600
    )
    
    R_mm = (R_cms * seconds_in_month * 1000) / area_m2

    # 计算 Net Basin Supply (NBS) = P + R - E
    # 注意：这里假设 Runoff 是流入湖泊的径流 (Runoff into lake), Precipitation 是湖面降水, Evaporation 是湖面蒸发
    # 这是一个简化的 NBS 计算
    NBS_mm = P_mm + R_mm - E_mm
    
    return NBS_mm

def fit_and_plot_nbs(series, lake_name):
    print(f"\nEvaluating NBS for {lake_name}...")
    
    # 切分数据集 < 2017
    split_date = pd.Timestamp('2017-01-01')
    train = series[series.index < split_date]
    test = series[series.index >= split_date]
    
    if len(train) < 60:
        print("Data too short.")
        return

    # SARIMA 拟合 (NBS 可能为负，不使用 Log 变换)
    # NBS 通常具有较强的季节性
    try:
        model = auto_arima(train, 
                           start_p=0, start_q=0,
                           max_p=2, max_q=2,
                           m=12,
                           start_P=0, seasonal=True,
                           d=None, D=1,
                           max_P=1, max_Q=1, 
                           trace=True,
                           error_action='ignore',
                           suppress_warnings=True,
                           stepwise=True)
        
        print(f"Best model: {model.order} x {model.seasonal_order}")
        
        # 预测
        n_periods = len(test) if len(test) > 0 else 24
        forecast = model.predict(n_periods=n_periods)
        
        # 绘图数据
        if len(test) > 0:
            idx = test.index
        else:
            idx = pd.date_range(start=train.index.max() + pd.DateOffset(months=1), periods=n_periods, freq='MS')
            
        forecast_df = pd.DataFrame({
            'Prediction': forecast
        }, index=idx)
        
        # 存结果
        with open(os.path.join(OUTPUT_DIR, f"{lake_name}_NBS_summary.txt"), 'w', encoding='utf-8') as f:
            f.write(str(model.summary()))

        # 绘图
        plt.figure(figsize=(12, 6))
        
        plot_start = max(0, len(train) - 180) # 显示最近15年
        plt.plot(train.index[plot_start:], train[plot_start:], label='Historical NBS', color='dodgerblue', alpha=0.8)
        
        if len(test) > 0:
            plt.plot(test.index, test, label='Actual NBS (Validation)', color='forestgreen', linewidth=2)
            
        plt.plot(forecast_df.index, forecast_df['Prediction'], label='Forecast', color='crimson', linestyle='--', linewidth=2.5)
        
        plt.title(f'Net Basin Supply (P+R-E) Forecast - {lake_name}\nModeled with SARIMA {model.order}x{model.seasonal_order}')
        plt.legend(loc='upper left')
        plt.grid(True, linestyle=':', alpha=0.6)
        plt.ylabel('Net Basin Supply (mm)')
        plt.xlabel('Date')
        
        plt.savefig(os.path.join(OUTPUT_DIR, f"{lake_name}_NBS_plot.png"))
        plt.close()
        print(f"Saved plot per {lake_name}")

    except Exception as e:
        print(f"Error fitting {lake_name}: {e}")

def main():
    print("--- NBS ANALYSIS START ---")
    print("Starting NBS Analysis (P + R - E)...")
    for lake_name, info in LAKE_AREAS.items():
        nbs_series = calculate_nbs(lake_name, info)
        if nbs_series is not None:
            fit_and_plot_nbs(nbs_series, lake_name)

if __name__ == "__main__":
    main()
