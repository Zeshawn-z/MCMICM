import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
import re
from statsmodels.tsa.statespace.sarimax import SARIMAX
import warnings

warnings.filterwarnings("ignore")

try:
    plt.rcParams['font.sans-serif'] = ['SimHei'] 
    plt.rcParams['axes.unicode_minus'] = False 
except:
    pass

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'processed_data')
RESULT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sarima_results')
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'replot_results')

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

LAKES = {
    'Superior': 'sup',
    'Michigan': 'mic',
    'Huron': 'hur',
    'Erie': 'eri',
    'Ontario': 'ont'
}
VARIABLES = ['evaporation', 'precipitation', 'runoff']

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

def get_file_path(lake_code, variable):
    if variable == 'evaporation': return os.path.join(DATA_DIR, f'evaporation_{lake_code}.csv')
    elif variable == 'precipitation': return os.path.join(DATA_DIR, f'prc_{lake_code}_lake.csv')
    elif variable == 'runoff': return os.path.join(DATA_DIR, f'runoff_{lake_code}_arm.csv')
    return None

def parse_summary_for_params(summary_path):
    """
    Parse model order from summary file. 
    Format: Model: SARIMAX(2, 0, 1)x(2, 1, [], 12) or similar
    """
    try:
        with open(summary_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Regex to find SARIMAX(p, d, q)x(P, D, Q, s)
        # Note: sometimes Q is [], which means 0.
        match = re.search(r'SARIMAX\((\d+), (\d+), (\d+)\)x\((\d+), (\d+), (.*?), (\d+)\)', content)
        
        if match:
            p, d, q = map(int, match.group(1, 2, 3))
            P, D = map(int, match.group(4, 5))
            Q_str = match.group(6)
            s = int(match.group(7))
            
            # Handle '[]' or numeric
            if '[]' in Q_str:
                Q = 0
            else:
                try:
                    Q = int(Q_str)
                except:
                    Q = 0 # Fallback
            
            return (p, d, q), (P, D, Q, s)
    except Exception as e:
        print(f"Error parsing {summary_path}: {e}")
    
    return None, None

def replot(lake_name, variable_name):
    # 1. 识别参数
    summary_file = os.path.join(RESULT_DIR, f"{lake_name}_{variable_name}_summary.txt")
    if not os.path.exists(summary_file):
        print(f"Skipping {lake_name} {variable_name}: No summary file found.")
        return

    order, seasonal_order = parse_summary_for_params(summary_file)
    if order is None:
        print(f"Skipping {lake_name} {variable_name}: Could not parse parameters.")
        return

    print(f"Re-plotting {lake_name} {variable_name} with params {order} x {seasonal_order}")

    # 2. 加载数据
    code = LAKES[lake_name]
    file_path = get_file_path(code, variable_name)
    series = load_data(file_path)
    
    # 3. 数据变换
    split_date = pd.Timestamp('2017-01-01')
    train = series[series.index < split_date]
    test = series[series.index >= split_date]
    
    use_log = variable_name in ['precipitation', 'runoff']
    if use_log:
        train_modeling = np.log1p(train)
    else:
        train_modeling = train

    # 4. 快速拟合 (已知参数)
    # 使用 statsmodels 的 SARIMAX 直接拟合，比 pmdarima 搜索快得多
    try:
        model = SARIMAX(train_modeling, 
                        order=order, 
                        seasonal_order=seasonal_order,
                        enforce_stationarity=False,
                        enforce_invertibility=False)
        results = model.fit(disp=False)
        
        # 5. 预测与模拟
        n_periods = len(test) if len(test) > 0 else 24
        forecast_result = results.get_forecast(steps=n_periods)
        forecast_mean = forecast_result.predicted_mean
        
        # 模拟 noise
        # 简单模拟：使用残差的标准差
        resid_std = results.resid.std()
        
        # 生成带噪声的路径
        # 方法1: 使用 statsmodels 的 simulate (更准确，考虑了MA项)
        # 我们模拟一段新的序列，起始点接在 train 后面
        # 但 simulate 通常生成的是全新的序列。
        # 我们这里简单做：均值 + 随机噪声 (对于展示足够了，特别是ARIMA残差接近白噪声时)
        np.random.seed(42) # 固定种子方便复现
        noise = np.random.normal(0, resid_std, n_periods)
        simulation = forecast_mean + noise
        
        # 构建 DataFrame
        if len(test) > 0:
            idx = test.index
        else:
            idx = pd.date_range(start=train.index.max() + pd.DateOffset(months=1), periods=n_periods, freq='MS')
            
        forecast_df = pd.DataFrame({
            'Prediction': forecast_mean.values,
            'Simulation': simulation.values
        }, index=idx)
        
        # 逆变换
        if use_log:
            forecast_df['Prediction'] = np.expm1(forecast_df['Prediction'])
            forecast_df['Simulation'] = np.expm1(forecast_df['Simulation'])
            
        # 6. 绘图 (新样式)
        plt.figure(figsize=(12, 6))
        
        plot_start = max(0, len(train) - 180)
        plt.plot(train.index[plot_start:], train[plot_start:], label='Training Data', color='dodgerblue', alpha=0.9)
        
        if len(test) > 0:
            plt.plot(test.index, test, label='Validation Data', color='forestgreen', linewidth=2.5)
            
        plt.plot(forecast_df.index, forecast_df['Prediction'], label='Forecast (Mean)', color='crimson', linestyle='--', linewidth=2.5)
        
        # 醒目的噪声模拟
        plt.plot(forecast_df.index, forecast_df['Simulation'], 
                 label='Simulated Scenario', 
                 color='darkorchid', # 鲜明的紫色
                 linestyle='-', 
                 linewidth=2, 
                 alpha=0.8)

        # 标题和标签
        trans_text = " (Log-Transformed)" if use_log else ""
        plt.title(f'SARIMA Forecast - {lake_name} {variable_name}{trans_text}\nFit: {order}x{seasonal_order}')
        plt.legend(loc='upper left', frameon=True, framealpha=0.9)
        plt.grid(True, linestyle=':', alpha=0.6)
        plt.xlabel('Date')
        plt.ylabel('Value')
        
        out_file = os.path.join(OUTPUT_DIR, f"{lake_name}_{variable_name}_replot.png")
        plt.savefig(out_file, dpi=120)
        plt.close()
        print(f"Saved {out_file}")

    except Exception as e:
        print(f"Error processing {lake_name} {variable_name}: {e}")

def main():
    print("Starting rapid re-plotting...")
    for lake in LAKES:
        for var in VARIABLES:
            replot(lake, var)

if __name__ == "__main__":
    main()
