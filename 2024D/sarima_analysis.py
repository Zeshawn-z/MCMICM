import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
import pmdarima as pm
from pmdarima.arima import auto_arima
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
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sarima_results')

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# 湖泊代码映射
LAKES = {
    'Superior': 'sup',
    'Michigan': 'mic',
    'Huron': 'hur',
    'Erie': 'eri',
    'Ontario': 'ont'
}

# 变量列表
VARIABLES = ['evaporation', 'precipitation', 'runoff']

def load_data(file_path):
    """
    读取统一 Matrix 格式的数据 (Year, Jan, Feb... Dec)
    """
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return None
    
    # 宽表转长表
    df_melted = df.melt(id_vars=['Year'], var_name='Month', value_name='Value')
    
    month_map = {
        'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6,
        'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12
    }
    df_melted['MonthNum'] = df_melted['Month'].map(month_map)
    df_melted['Date'] = pd.to_datetime(df_melted['Year'].astype(str) + '-' + df_melted['MonthNum'].astype(str) + '-01')
    
    # 清洗无效值
    df_melted['Value'] = pd.to_numeric(df_melted['Value'], errors='coerce')
    df_melted.dropna(subset=['Value'], inplace=True)
    
    df_melted = df_melted.sort_values('Date').set_index('Date')
    return df_melted['Value']

def get_file_path(lake_code, variable):
    if variable == 'evaporation':
        return os.path.join(DATA_DIR, f'evaporation_{lake_code}.csv')
    elif variable == 'precipitation':
        return os.path.join(DATA_DIR, f'prc_{lake_code}_lake.csv')
    elif variable == 'runoff':
        return os.path.join(DATA_DIR, f'runoff_{lake_code}_arm.csv')
    return None

def fit_sarima(series, lake_name, variable_name):
    print(f"\nEvaluating {lake_name} - {variable_name}...")
    print(f"Data range: {series.index.min()} to {series.index.max()} (n={len(series)})")
    
    # 按照要求：训练数据不得包含 2017 年及以后数据
    split_date = pd.Timestamp('2017-01-01')
    
    train = series[series.index < split_date]
    test = series[series.index >= split_date]
    
    if len(train) < 60:
        print("Training data too short, skipping.")
        return

    # --- 1. 对数变换策略 ---
    # 降水和径流通常是偏态分布且有异方差性，取对数能显著改善极值预测
    use_log = variable_name in ['precipitation', 'runoff']
    if use_log:
        print("Applying Log-Transformation for better peak fitting...")
        # 使用 log1p 避免 0 值报错
        train_modeling = np.log1p(train)
    else:
        train_modeling = train

    print(f"Training set: {train.index.min().date()} - {train.index.max().date()} (n={len(train)})")
    
    if len(test) > 0:
        print(f"Test set (Validation): {test.index.min().date()} - {test.index.max().date()} (n={len(test)})")
        n_periods = len(test)
    else:
        print("Warning: No validation data available (>= 2017). Forecasting 24 months forward.")
        n_periods = 24
    
    # 自动拟合 SARIMA
    try:
        model = auto_arima(train_modeling, 
                           start_p=0, start_q=0,
                           max_p=3, max_q=3,  # 扩大搜索范围以捕捉复杂模式
                           m=12,              
                           start_P=0, max_P=2, max_Q=2, seasonal=True, 
                           d=None, D=1,       
                           trace=True,        
                           error_action='ignore',  
                           suppress_warnings=True, 
                           stepwise=True)     
        
        print(f"Best model parameters: Order={model.order}, Seasonal={model.seasonal_order}")
        
        # --- 2. 预测与置信区间 ---
        # return_conf_int=True 返回置信区间
        forecast, conf_int = model.predict(n_periods=n_periods, return_conf_int=True, alpha=0.05)
        
        # --- 3. 生成含噪声的模拟路径 ---
        # 从拟合好的模型残差分布中采样，生成一条“可能的”未来路径
        # 这能展示具有代表性的波动，解决了"预测太直线"的视觉问题
        try:
            # 使用 statsmodels 底层的 simulate 方法
            # anchor='end' 表示从训练结束点开始模拟
            simulation = model.arima_res_.simulate(nsimulations=n_periods, anchor='end')
        except:
            # 降级方案：手动叠加白噪声
            resid_std = model.resid().std()
            simulation = forecast + np.random.normal(0, resid_std, n_periods)
        
        # 构建预测 DataFrame
        if len(test) > 0:
            forecast_index = test.index
        else:
            forecast_index = pd.date_range(start=train.index.max() + pd.DateOffset(months=1), periods=n_periods, freq='MS')
            
        forecast_df = pd.DataFrame({
            'Prediction': forecast,
            'Lower': conf_int[:, 0],
            'Upper': conf_int[:, 1],
            'Simulation': simulation
        }, index=forecast_index)
        
        # --- 4. 逆变换还原数据 ---
        if use_log:
            forecast_df['Prediction'] = np.expm1(forecast_df['Prediction'])
            forecast_df['Lower'] = np.expm1(forecast_df['Lower'])
            forecast_df['Upper'] = np.expm1(forecast_df['Upper'])
            forecast_df['Simulation'] = np.expm1(forecast_df['Simulation'])
            # 注意：Log变换下的置信区间还原后是非对称的，这是正确的
        
        # 保存结果文本
        result_txt = os.path.join(OUTPUT_DIR, f"{lake_name}_{variable_name}_summary.txt")
        with open(result_txt, 'w', encoding='utf-8') as f:
            f.write(str(model.summary()))
        
        # 绘图
        plt.figure(figsize=(12, 6))
        
        # 画出训练集 (显示最后 15 年)
        plot_start_index = max(0, len(train) - 180) 
        plt.plot(train.index[plot_start_index:], train[plot_start_index:], label='Training Data', color='blue', alpha=0.6)
        
        # 画出验证集
        if len(test) > 0:
            plt.plot(test.index, test, label='Actual Validation', color='green', linewidth=2)
            
        # 画出预测值 (期望均值)
        plt.plot(forecast_df.index, forecast_df['Prediction'], label='Forecast (Mean)', color='red', linestyle='--', linewidth=2)
         
        # 画出单次随机模拟 (展示波动性)
        # 从 orange 改为 darkorange 或 purple/brown 等更清楚的颜色，并增加线宽
        plt.plot(forecast_df.index, forecast_df['Simulation'], label='Simulated Scenario (with Noise)', color='purple', alpha=0.7, linestyle='-', linewidth=1.5)
        
        # 不画 95% 置信区间
        # plt.fill_between(forecast_df.index,  ...
        
        title_suffix = " (Log-Transformed)" if use_log else ""
        plt.title(f'SARIMA Forecast - {lake_name} {variable_name}{title_suffix}\nModel: {model.order} x {model.seasonal_order}')
        plt.legend(loc='upper left')
        plt.grid(True, alpha=0.3)
        plt.xlabel('Date')
        plt.ylabel('Value')
        
        img_filename = f"{lake_name}_{variable_name}_plot.png"
        plt.savefig(os.path.join(OUTPUT_DIR, img_filename))
        plt.close()
        
        print(f"Saved results for {lake_name} {variable_name}")
        
    except Exception as e:
        print(f"Failed to fit model for {lake_name} {variable_name}: {e}")
        import traceback
        traceback.print_exc()

def main():
    print("Starting SARIMA Analysis...")
    print(f"Results will be saved to: {OUTPUT_DIR}")
    
    for lake_name, code in LAKES.items():
        for variable in VARIABLES:
            file_path = get_file_path(code, variable)
            
            if not os.path.exists(file_path):
                print(f"File not found: {file_path} (Skipping)")
                continue
            
            # 由于所有数据格式统一，直接使用通用加载函数
            series = load_data(file_path)
            
            if series is None or len(series) == 0:
                print(f"No data loaded for {lake_name} {variable}")
                continue
                
            fit_sarima(series, lake_name, variable)
            
            # NOTE: 如果你想跑完所有数据，请注释掉下面的 break
            # 为了演示，我们只跑一个完整的流程
            # count += 1
            # if count >= 1:
            #     print("\n[NOTE] Stopping after 1 iteration for demonstration. Comment out the break in main() to run all.")
            #     return

if __name__ == "__main__":
    main()
