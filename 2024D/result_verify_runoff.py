import pandas as pd
import os

base_dir = r"H:\Projects\MCMICM\2024D\dataset"
runoff_file = os.path.join(base_dir, "runoff_eri_arm.csv")

print(f"--- Testing {runoff_file} ---")
try:
    # 模拟 sarima_analysis.py 中的读取方式
    # check separator logic
    df = pd.read_csv(runoff_file, sep=None, engine='python')
    
    print("Columns:", df.columns.tolist())
    print("Head(2):\n", df.head(2))
    
    date_col = df.columns[0]
    val_col = df.columns[1]
    
    print(f"Date col: '{date_col}', Value col: '{val_col}'")
    
    dates = pd.to_datetime(df[date_col])
    print("Parsed dates head:", dates.head(2))
    
    vals = pd.to_numeric(df[val_col], errors='coerce')
    print("Parsed values head:", vals.head(2))

except Exception as e:
    print(e)
