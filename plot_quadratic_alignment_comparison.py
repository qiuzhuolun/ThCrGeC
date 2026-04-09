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
output_dir = r'd:\OneDrive\000-Buffer\ThCrGeC\ThCrGeC_Results\Quadratic_Zeroed_Comparison'
os.makedirs(output_dir, exist_ok=True)

try:
    print("Fitting Copper with quadratic model...")
    df_cu = pd.read_csv(cu_csv)
    t_cu = df_cu['T(K)'].dropna().values
    c_cu = df_cu['C(pF)'].dropna().values
    p_quad = np.polyfit(t_cu, c_cu, 2)

    print("Generating 3x2 comparison grid (Original, Cu, Subtracted)...")
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman']
    
    fig, axes = plt.subplots(3, 2, figsize=(12, 16), dpi=300)
    axes = axes.flatten()
    sorted_labels = ['0 T', '1 T', '3 T', '5 T', '7 T', '9 T']
    
    for i, label in enumerate(sorted_labels):
        ax = axes[i]
        path = field_files[label]
        dst = path.replace('.xlsx', f'_tmp_quad_cmp_{i}.xlsx')
        subprocess.run(f'powershell -Command "Copy-Item -Path \'{path}\' -Destination \'{dst}\' -Force"', shell=True, capture_output=True)
        
        try:
            df = pd.read_excel(dst, header=None)
            t = pd.to_numeric(df[0], errors='coerce').dropna().values
            c = pd.to_numeric(df[1], errors='coerce').dropna().values
            
            # Sort by T
            idx = np.argsort(t)
            t = t[idx]
            c = c[idx]
            
            # Background
            c_bg = np.polyval(p_quad, t)
            # Subtracted
            c_sub = c - c_bg
            
            # Zeroing relative to first point (starting temperature point in that series)
            c_orig_zeroed = c - c[0]
            c_bg_zeroed = c_bg - c_bg[0]
            c_sub_zeroed = c_sub - c_sub[0]
            
            # Plot
            ax.plot(t, c_orig_zeroed, color='#90A4AE', linewidth=1.2, linestyle='--', label='Original Data')
            ax.plot(t, c_bg_zeroed, color='#FF8F00', linewidth=2, label='Quadratic Cu Background')
            ax.plot(t, c_sub_zeroed, color='#D32F2F', linewidth=2.5, label='Processed (Subtracted)')
            
            # Decorations
            ax.set_title(f'Field: {label}', fontsize=14, weight='bold')
            ax.set_xlabel('Temperature $T$ (K)', fontsize=11)
            ax.set_ylabel(r'Capacitance Change $\Delta C$ (pF)', fontsize=11)
            ax.grid(True, linestyle='--', alpha=0.3)
            ax.spines['right'].set_visible(False)
            ax.spines['top'].set_visible(False)
            
            if i == 0:
                ax.legend(fontsize=10, loc='best', frameon=True)

            print(f"Processed {label}")
        except Exception as e:
            print(f"Error processing {label}: {e}")
        finally:
            if os.path.exists(dst): os.remove(dst)

    plt.suptitle('ThCrGeC Final Analysis: Alignment with Quadratic Fit\nOrigins reset to Tmin', fontsize=20, weight='bold', y=0.98)
    plt.tight_layout(rect=[0, 0.03, 1, 0.96])
    
    grid_path = os.path.join(output_dir, 'ThCrGeC_Quadratic_Alignment_Comparison_3x2_Grid.png')
    plt.savefig(grid_path, bbox_inches='tight')
    plt.close()

    print(f"Success! Final alignment grid saved to: {grid_path}")

except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
