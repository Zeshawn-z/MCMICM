import pandas as pd
import os

# 配置
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, 'dataset')
PROCESSED_DIR = os.path.join(BASE_DIR, 'processed_data')

if not os.path.exists(PROCESSED_DIR):
    os.makedirs(PROCESSED_DIR)

def process_matrix_file(filename):
    """
    清洗 Evaporation 和 Precipitation 数据
    """
    raw_path = os.path.join(RAW_DIR, filename)
    out_path = os.path.join(PROCESSED_DIR, filename)
    
    print(f"Processing {filename}...")
    
    try:
        # 读取数据 (包含 # 注释处理)
        df = pd.read_csv(raw_path, comment='#')
        
        # 修复列不对齐 (12列 -> 年份被当做 Index)
        if df.shape[1] == 12:
            df = df.reset_index()
            # 重命名原来的 Index 列为 Year
            df.columns.values[0] = 'Year'
        
        # 清理列名空格
        df.columns = [str(c).strip() for c in df.columns]
        
        # 兜底：如果第一列不是 Year 但看起来像年份
        if df.columns[0] != 'Year':
             # 简单的启发式检查：如果是数字且在合理年份范围内
            try:
                first_val = float(df.iloc[0,0])
                if 1800 < first_val < 2030:
                     df.rename(columns={df.columns[0]: 'Year'}, inplace=True)
            except:
                pass

        # 保存为标准 CSV
        df.to_csv(out_path, index=False)
        print(f"  -> Saved to {out_path} (Shape: {df.shape})")
        
    except Exception as e:
        print(f"  -> Error: {e}")

def process_timeseries_file(filename):
    """
    清洗 Runoff 数据并转换为 Matrix 格式 (Year x Month)
    """
    raw_path = os.path.join(RAW_DIR, filename)
    out_path = os.path.join(PROCESSED_DIR, filename)
    
    print(f"Processing {filename}...")
    
    try:
        # 自动识别分隔符
        df = pd.read_csv(raw_path, sep=None, engine='python')
        
        # 清理列名空格
        df.columns = [str(c).strip() for c in df.columns]
        
        # 确定日期列和数值列 (通常第一列是日期)
        # 原始 runoff_eri_arm.csv 列名可能是 'YYYY-MM', 'flow_cms' 等
        date_col = df.columns[0]
        val_col = next((c for c in df.columns if 'flow' in c.lower()), df.columns[1])

        # 转换为日期对象
        df['dt'] = pd.to_datetime(df[date_col])
        df['Year'] = df['dt'].dt.year
        df['MonthNum'] = df['dt'].dt.month
        
        # Pivot 转宽表: Index=Year, Columns=MonthNum, Values=Flow
        df_pivot = df.pivot(index='Year', columns='MonthNum', values=val_col)
        
        # 映射列名为 Jan, Feb...
        month_map = {
            1: 'Jan', 2: 'Feb', 3: 'Mar', 4: 'Apr', 5: 'May', 6: 'Jun',
            7: 'Jul', 8: 'Aug', 9: 'Sep', 10: 'Oct', 11: 'Nov', 12: 'Dec'
        }
        # 确保只包含1-12月 (以防数据有误), 并且按顺序排列
        valid_months = [m for m in range(1, 13) if m in df_pivot.columns]
        df_pivot = df_pivot[valid_months]
        df_pivot.rename(columns=month_map, inplace=True)
        
        # 重置索引，让 Year 变回列
        df_pivot = df_pivot.reset_index()
        
        # 保存为标准逗号分隔 CSV
        df_pivot.to_csv(out_path, index=False)
        print(f"  -> Saved to {out_path} (Shape: {df_pivot.shape})")

    except Exception as e:
        print(f"  -> Error: {e}")

def main():
    if not os.path.exists(RAW_DIR):
        print(f"Raw directory not found: {RAW_DIR}")
        return

    files = os.listdir(RAW_DIR)
    for f in files:
        if not f.endswith('.csv'):
            continue
            
        if f.startswith('evaporation') or f.startswith('prc'):
            process_matrix_file(f)
        elif f.startswith('runoff'):
            process_timeseries_file(f)

if __name__ == "__main__":
    main()
