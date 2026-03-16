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
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dataset')
# 仅测试 Erie Lake
LAKES = {
    'Erie': 'eri'
}
VARIABLES = ['evaporation'] # 仅测试 evaporation

def load_matrix_data(file_path):
    try:
        df = pd.read_csv(file_path, comment='#')
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return None

    if 'Year' not in df.columns:
        df.rename(columns={df.columns[0]: 'Year'}, inplace=True)
    
    df_melted = df.melt(id_vars=['Year'], var_name='Month', value_name='Value')
    
    month_map = {
        'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6,
        'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12
    }
    df_melted['MonthNum'] = df_melted['Month'].map(month_map)
    df_melted['Date'] = pd.to_datetime(df_melted['Year'].astype(str) + '-' + df_melted['MonthNum'].astype(str) + '-01')
    
    df_melted = df_melted.sort_values('Date').set_index('Date')
    return df_melted['Value']

def get_file_path(lake_code, variable):
    if variable == 'evaporation':
        return os.path.join(DATA_DIR, f'evaporation_{lake_code}.csv')
    return None

def fit_sarima(series, lake_name, variable_name):
    print(f"\nEvaluating {lake_name} - {variable_name}...")
    
    # 减少数据量用于测试 (只取最后10年)
    series = series[-120:]
    train = series[:-12]
    test = series[-12:]
    
    print("Finding best model parameters (fast mode)...")
    try:
        model = auto_arima(train, 
                           start_p=0, start_q=0,
                           max_p=2, max_q=2,
                           m=12,
                           start_P=0, seasonal=True,
                           d=None, D=1, trace=True,
                           error_action='ignore',  
                           suppress_warnings=True, 
                           stepwise=True)
        
        print(f"Best model parameters: {model.order}, {model.seasonal_order}")
        
    except Exception as e:
        print(f"Failed to fit model: {e}")

def main():
    for lake_name, code in LAKES.items():
        for variable in VARIABLES:
            file_path = get_file_path(code, variable)
            if not os.path.exists(file_path): continue
            
            series = load_matrix_data(file_path)
            if series is not None:
                fit_sarima(series, lake_name, variable)

if __name__ == "__main__":
    main()
