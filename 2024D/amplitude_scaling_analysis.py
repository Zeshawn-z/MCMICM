import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
from pmdarima import auto_arima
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
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'amplitude_scaling_results')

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

def fit_amplitude_scaling_model(series, lake_name):
    print(f"\nProcessing {lake_name} with Dynamic Amplitude Scaling...")
    
    # 1. Split Data
    split_date = pd.Timestamp('2017-01-01')
    train = series[series.index < split_date]
    test = series[series.index >= split_date]
    
    if len(train) == 0: return

    # 2. Extract Annual Statistics (Mean & Std)
    df_train = pd.DataFrame({'Value': train, 'Year': train.index.year, 'Month': train.index.month})
    
    # Group by Year to get annual mean (Trend) and annual std (Scale/Amplitude)
    annual_stats = df_train.groupby('Year')['Value'].agg(['mean', 'std']).dropna()
    
    # 3. Calculate "Standard Seasonal Profile" (Z-score)
    # Z = (Value - YearMean) / YearStd
    # This removes both the annual trend and the annual scale, leaving pure shape
    df_train = df_train.merge(annual_stats, on='Year', suffixes=('', '_annual'))
    df_train['Z_score'] = (df_train['Value'] - df_train['mean']) / df_train['std']
    
    # The "Standard Shape" is the average Z-score for each month
    seasonal_profile = df_train.groupby('Month')['Z_score'].mean()
    
    # 4. Predict Future Trend and Scale
    print(f"  - Modeling Annual Mean (Trend)...")
    model_mean = auto_arima(annual_stats['mean'], seasonal=False, 
                            error_action='ignore', suppress_warnings=True)
    
    print(f"  - Modeling Annual Std (Scale/Volatility)...")
    # This is the key step: predicting if the 'Scale' will be large or small
    model_std = auto_arima(annual_stats['std'], seasonal=False, 
                           error_action='ignore', suppress_warnings=True)
    
    # Generate Forecasts for Test Period
    test_years = sorted(list(set(test.index.year))) if len(test) > 0 else range(2017, 2026)
    n_years = len(test_years)
    
    pred_means = model_mean.predict(n_periods=n_years)
    pred_stds = model_std.predict(n_periods=n_years)
    
    # 5. Reconstruct Monthly Forecasts
    forecast_data = []
    
    for i, year in enumerate(test_years):
        mu = pred_means.iloc[i] if hasattr(pred_means, 'iloc') else pred_means[i]
        sigma = pred_stds.iloc[i] if hasattr(pred_stds, 'iloc') else pred_stds[i]
        
        for month in range(1, 13):
            # Key Logic: Forecast = Predicted_Mean + (Predict_Scale * Seasonal_Shape)
            shape = seasonal_profile.loc[month]
            val = mu + (sigma * shape)
            date = pd.Timestamp(f"{year}-{month}-01")
            forecast_data.append({'Date': date, 'Forecast': val, 'Year': year})
            
    forecast_df = pd.DataFrame(forecast_data).set_index('Date')
    
    # Filter to test range for plotting
    plot_start = train.index[-120] # Show last 10 years of history
    
    plt.figure(figsize=(14, 8))
    
    # Subplot 1: The Time Series Forecast
    ax1 = plt.subplot(2, 1, 1)
    ax1.plot(train.index[train.index >= plot_start], train[train.index >= plot_start], label='Historical', color='gray', alpha=0.5)
    if len(test) > 0:
        ax1.plot(test.index, test, label='Actual Data', color='black', linewidth=1.5)
        
    # Align forecast index with test if possible
    common_idx = forecast_df.index.intersection(series.index)
    if len(common_idx) > 0:
        ax1.plot(forecast_df.loc[common_idx].index, forecast_df.loc[common_idx]['Forecast'], 
                 label='Amplitude Scaled Forecast', color='red', linewidth=2, linestyle='--')
    else:
        ax1.plot(forecast_df.index, forecast_df['Forecast'], 
                 label='Amplitude Scaled Forecast', color='red', linewidth=2, linestyle='--')
        
    ax1.set_title(f'Dynamic Amplitude Scaling Forecast - {lake_name}\n(Modeling Annual Mean & Annual Std Dev separately)')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Subplot 2: The "Scale" (Std Dev) Prediction
    ax2 = plt.subplot(2, 1, 2)
    ax2.plot(annual_stats.index, annual_stats['std'], marker='o', label='Historical Annual Volatility (Std)', color='blue')
    ax2.plot(test_years, pred_stds, marker='x', label='Predicted Annual Volatility', color='red', linestyle='--', linewidth=2)
    ax2.set_title(f'Annual Volatility Model (The "Scale" Factor)')
    ax2.set_ylabel('Standard Deviation of NBS')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, f"{lake_name}_Amplitude_Scaling.png"))
    plt.close()
    
    print(f"  - Saved to {lake_name}_Amplitude_Scaling.png")

def main():
    print("--- DYNAMIC AMPLITUDE SCALING ANALYSIS ---")
    print("Strategy: Decompose NBS into (Annual Mean + Annual Scale * Seasonal Shape)")
    for lake_name, info in LAKE_AREAS.items():
        nbs = calculate_nbs(lake_name, info)
        if nbs is not None:
            fit_amplitude_scaling_model(nbs, lake_name)

if __name__ == "__main__":
    main()
