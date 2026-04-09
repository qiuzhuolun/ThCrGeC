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
output_dir = r'd:\OneDrive\000-Buffer\ThCrGeC\ThCrGeC_Results\Zeroed_Comparison'
os.makedirs(output_dir, exist_ok=True)

# 1. Fit Cu background
def cu_model(T, c0, a, b):
    # Stabilized model for background
    return c0 - a * (T**2) - b * (T**4)

try:
    print("Fitting Copper background...")
    df_cu = pd.read_csv(cu_csv)
    t_cu = df_cu['T(K)'].dropna().values
    c_cu = df_cu['C(pF)'].dropna().values
    p_cu, _ = curve_fit(cu_model, t_cu, c_cu, p0=[max(c_cu), 1e-6, 1e-8])

    print("Generating zeroed comparison 3x2 grid...")
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman']
    
    fig, axes = plt.subplots(3, 2, figsize=(12, 16), dpi=300)
    axes = axes.flatten()
    sorted_labels = ['0 T', '1 T', '3 T', '5 T', '7 T', '9 T']
    
    for i, label in enumerate(sorted_labels):
        ax = axes[i]
        path = field_files[label]
        dst = path.replace('.xlsx', f'_tmp_zeroed_{i}.xlsx')
        
        # Robust copy
        subprocess.run(f'powershell -Command "Copy-Item -Path \'{path}\' -Destination \'{dst}\' -Force"', shell=True, capture_output=True)
        
        try:
            df = pd.read_excel(dst, header=None)
            t_raw = pd.to_numeric(df[0], errors='coerce').values
            c_raw = pd.to_numeric(df[1], errors='coerce').values
            mask = ~np.isnan(t_raw) & ~np.isnan(c_raw)
            t = t_raw[mask]
            c = c_raw[mask]
            
            # Sort by T
            idx = np.argsort(t)
            t = t[idx]
            c = c[idx]
            
            # Predict background
            c_bg = cu_model(t, *p_cu)
            # Calculated subtracted
            c_sub = c - c_bg
            
            # ZEROING - Offset each so start (first point) is 0
            # Delta relative to the lowest temperature point in this series
            c_orig_zeroed = c - c[0]
            c_bg_zeroed = c_bg - c_bg[0]
            c_sub_zeroed = c_sub - c_sub[0]
            
            # Plot
            ax.plot(t, c_orig_zeroed, color='#B0BEC5', linewidth=1.5, linestyle='--', label='Original Data')
            ax.plot(t, c_bg_zeroed, color='#FF8F00', linewidth=2, label='Copper Background (Fit)')
            ax.plot(t, c_sub_zeroed, color='#C62828', linewidth=2.5, label='Processed (Subtracted)')
            
            # Decorations
            ax.set_title(f'Field: {label}', fontsize=14, weight='bold')
            ax.set_xlabel('Temperature $T$ (K)', fontsize=11)
            ax.set_ylabel(r'Capacitance Change $\Delta C$ (pF)', fontsize=11)
            ax.grid(True, linestyle='--', alpha=0.3)
            ax.spines['right'].set_visible(False)
            ax.spines['top'].set_visible(False)
            
            if i == 0:
                ax.legend(fontsize=10, loc='best')

            print(f"Processed {label}")
        except Exception as e:
            print(f"Error in {label}: {e}")
        finally:
            if os.path.exists(dst): os.remove(dst)

    plt.suptitle('ThCrGeC: Zeroed Capacitance Comparison ($t_{min}$ as origin)', fontsize=20, weight='bold', y=0.99)
    plt.tight_layout(rect=[0, 0.03, 1, 0.97])
    
    grid_path = os.path.join(output_dir, 'ThCrGeC_Zeroed_Comparison_3x2_Grid.png')
    plt.savefig(grid_path, bbox_inches='tight')
    plt.close()

    print(f"Success! Final comparison saved to {grid_path}")

except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
