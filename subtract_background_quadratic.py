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
output_dir = r'd:\OneDrive\000-Buffer\ThCrGeC\ThCrGeC_Results\Quadratic_Subtracted'
os.makedirs(output_dir, exist_ok=True)

try:
    print("Fitting Copper with quadratic model...")
    df_cu = pd.read_csv(cu_csv)
    t_cu = df_cu['T(K)'].dropna().values
    c_cu = df_cu['C(pF)'].dropna().values
    
    # Quadratic fit: C = aT^2 + bT + c
    p_quad = np.polyfit(t_cu, c_cu, 2)
    print(f"Quadratic coefficients (a, b, c): {p_quad}")

    print("Processing background subtraction and alignment...")
    processed_series = []
    sorted_labels = ['0 T', '1 T', '3 T', '5 T', '7 T', '9 T']
    
    for label in sorted_labels:
        path = field_files[label]
        dst = path.replace('.xlsx', '_tmp_quad.xlsx')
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
            c_sub = c - c_bg
            
            # Zeroing relative to first point (starting temperature)
            c_sub_zeroed = c_sub - c_sub[0]
            
            processed_series.append({'label': label, 't': t, 'c_delta': c_sub_zeroed})
            print(f"Processed {label}")
        except Exception as e:
            print(f"Error processing {label}: {e}")
        finally:
            if os.path.exists(dst): os.remove(dst)

    print("Generating 3x2 grid plot...")
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman']
    
    fig, axes = plt.subplots(3, 2, figsize=(12, 16), dpi=300)
    axes = axes.flatten()
    
    cmap = plt.get_cmap('magma_r')
    
    for i, data in enumerate(processed_series):
        ax = axes[i]
        field_val = float(data['label'].split(' ')[0])
        color = cmap(field_val / 9.0 * 0.8 + 0.1)
        
        ax.plot(data['t'], data['c_delta'], color=color, linewidth=2.5, label=f"{data['label']} (Subtracted)")
        
        ax.set_title(f'Field: {data["label"]}', fontsize=14, weight='bold')
        ax.set_xlabel('Temperature $T$ (K)', fontsize=11)
        ax.set_ylabel(r'Subtracted $\Delta C$ (pF)', fontsize=11)
        ax.grid(True, linestyle='--', alpha=0.3)
        ax.spines['right'].set_visible(False)
        ax.spines['top'].set_visible(False)
        ax.axhline(0, color='black', linewidth=0.8, alpha=0.3)
        
    plt.suptitle('ThCrGeC: Background-Subtracted ($\Delta C$ vs $T$)\nQuadratic Cu Fit & Baseline Aligned', fontsize=20, weight='bold', y=0.98)
    plt.tight_layout(rect=[0, 0.03, 1, 0.96])
    
    grid_path = os.path.join(output_dir, 'ThCrGeC_Quadratic_Subtracted_3x2_Grid.png')
    plt.savefig(grid_path, bbox_inches='tight')
    plt.close()

    print(f"Success! Grid plot saved to: {grid_path}")

except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
