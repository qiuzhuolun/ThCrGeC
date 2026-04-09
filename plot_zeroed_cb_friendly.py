import matplotlib
matplotlib.use('Agg')
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
import os
import sys
import subprocess

# Config
cu_csv = r'd:\OneDrive\000-Buffer\ThCrGeC\Cu_0.506mm_Extracted_Time_T_C_lt_4K_C_gt_18.536_First5000_Filtered_v2_v3_JumpCorrected.csv'
field_files = {
    '0 T': r'd:\OneDrive\000-Buffer\ThCrGeC\0T.xlsx',
    '1 T': r'd:\OneDrive\000-Buffer\ThCrGeC\1T.xlsx',
    '3 T': r'd:\OneDrive\000-Buffer\ThCrGeC\3T.xlsx',
    '5 T': r'd:\OneDrive\000-Buffer\ThCrGeC\5T.xlsx',
    '7 T': r'd:\OneDrive\000-Buffer\ThCrGeC\7T.xlsx',
    '9 T': r'd:\OneDrive\000-Buffer\ThCrGeC\9T.xlsx'
}
output_dir = r'd:\OneDrive\000-Buffer\ThCrGeC\ThCrGeC_Results\Colorblind_Friendly_Results'
os.makedirs(output_dir, exist_ok=True)

# Colorblind-friendly Palette
color_orig = '#000000' # Black
color_bg   = '#E69F00' # Orange
color_sub  = '#0072B2' # Dark Blue

def cu_model(T, c0, a, b):
    # T^2 + T^4 model
    return c0 - a * (T**2) - b * (T**4)

try:
    print("Fitting Copper background (Standard Model)...")
    df_cu = pd.read_csv(cu_csv)
    t_cu = df_cu['T(K)'].dropna().values
    c_cu = df_cu['C(pF)'].dropna().values
    p_cu, _ = curve_fit(cu_model, t_cu, c_cu, p0=[max(c_cu), 1e-6, 1e-8])

    print("Generating colorblind-friendly zeroed alignment grid...")
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman']
    fig, axes = plt.subplots(3, 2, figsize=(12, 16), dpi=300)
    axes = axes.flatten()
    sorted_labels = ['0 T', '1 T', '3 T', '5 T', '7 T', '9 T']
    
    for i, label in enumerate(sorted_labels):
        ax = axes[i]
        path = field_files[label]
        dst = path.replace('.xlsx', f'_tmp_cb_z.xlsx')
        subprocess.run(f'powershell -Command "Copy-Item -Path \'{path}\' -Destination \'{dst}\' -Force"', shell=True, capture_output=True)
        try:
            df = pd.read_excel(dst, header=None)
            t = pd.to_numeric(df[0], errors='coerce').dropna().values
            c = pd.to_numeric(df[1], errors='coerce').dropna().values
            idx = np.argsort(t)
            t, c = t[idx], c[idx]
            c_bg = cu_model(t, *p_cu)
            c_sub = c - c_bg
            
            # Origins at Delta C = 0
            ax.plot(t, c - c[0], color=color_orig, ls='--', lw=1.2, label='Original Data', alpha=0.7)
            ax.plot(t, c_bg - c_bg[0], color=color_bg, lw=2.2, label='Copper Background (Fit)')
            ax.plot(t, c_sub - c_sub[0], color=color_sub, lw=2.5, label='Processed (Subtracted)')
            
            ax.set_title(f'Field: {label}', fontsize=14, weight='bold')
            ax.set_xlabel('Temperature $T$ (K)', fontsize=11)
            ax.set_ylabel(r'Capacitance $\Delta C$ (pF)', fontsize=11)
            ax.grid(True, linestyle='--', alpha=0.3)
            ax.spines['right'].set_visible(False)
            ax.spines['top'].set_visible(False)
            if i == 0: ax.legend(loc='best', fontsize=10, frameon=True)
            print(f"Processed {label}")
        finally:
            if os.path.exists(dst): os.remove(dst)

    plt.suptitle('ThCrGeC Alignment Analysis: Aligned Origins (Tmin)\nColorblind-Friendly Visualization', fontsize=20, weight='bold', y=0.985)
    plt.tight_layout(rect=[0, 0.03, 1, 0.97])
    
    final_path = os.path.join(output_dir, 'ThCrGeC_Zeroed_Comparison_Colorblind_Friendly.png')
    plt.savefig(final_path, bbox_inches='tight')
    plt.close()

    print(f"Success! Saved to: {final_path}")

except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
