import pandas as pd
import numpy as np

file_path = r'd:\OneDrive\000-Buffer\ThCrGeC\ThCrGeC_Results\Low_Temp_Data_lt_4K\Cu_0.506mm_Extracted_Time_T_C_lt_4K_C_gt_18.536_First5000_Filtered_v2_v3.csv'
df = pd.read_csv(file_path)

mask = (df['T(K)'] >= 2.5) & (df['T(K)'] <= 2.8)
diffs = df['C(pF)'].diff().abs()
jump_idx = diffs[mask].idxmax()
offset = df['C(pF)'].iloc[jump_idx] - df['C(pF)'].iloc[jump_idx-1]
t_val = df['T(K)'].iloc[jump_idx]
print(f"Jump chron: T={t_val}, offset={offset}")

df_sorted = df.sort_values(by='T(K)').reset_index(drop=True)
mask_sorted = (df_sorted['T(K)'] >= 2.5) & (df_sorted['T(K)'] <= 2.8)
diffs_sorted = df_sorted['C(pF)'].diff().abs()
jump_idx_sorted = diffs_sorted[mask_sorted].idxmax()
offset_sorted = df_sorted['C(pF)'].iloc[jump_idx_sorted] - df_sorted['C(pF)'].iloc[jump_idx_sorted-1]
t_val_sorted = df_sorted['T(K)'].iloc[jump_idx_sorted]
print(f"Jump T-sorted: T={t_val_sorted}, offset={offset_sorted}")
