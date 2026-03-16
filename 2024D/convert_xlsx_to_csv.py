import pandas as pd
import os

# 定义文件路径
# 假设脚本在 2024D 目录下运行
base_dir = os.path.dirname(os.path.abspath(__file__))
xlsx_file_path = os.path.join(base_dir, 'dataset', 'Problem_D_Great_Lakes.xlsx')
output_dir = os.path.join(base_dir, 'dataset')

print(f"Reading file from: {xlsx_file_path}")

if not os.path.exists(xlsx_file_path):
    print(f"Error: File not found at {xlsx_file_path}")
    exit(1)

# 读取所有 sheet
try:
    # header=6 表示第7行是表头（索引为6），前6行会被作为非数据部分跳过（也可以理解为从第7行开始读取）
    xls = pd.read_excel(xlsx_file_path, sheet_name=None, header=6)
    
    for sheet_name, df in xls.items():
        # 清理 sheet name，防止非法字符，并替换空格等
        safe_sheet_name = sheet_name.strip()
        output_file_name = f"{safe_sheet_name}.csv"
        output_path = os.path.join(output_dir, output_file_name)
        
        # 保存为 CSV
        df.to_csv(output_path, index=False)
        print(f"Saved sheet '{sheet_name}' to {output_path}")
        
except Exception as e:
    print(f"An error occurred: {e}")
